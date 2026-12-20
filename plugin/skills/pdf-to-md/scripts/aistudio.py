"""跟 AI Studio 的异步解析接口打交道：提交、轮询、取结果、取图。

这里是整个 skill 唯一发 HTTP 请求的地方。
"""
import json
import os
import threading
import time

import requests

JOB_URL = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
# 两个名字都写死带版本号；官方 MCP 的模型枚举滞后，不问服务有哪些模型。
DOC_TYPE_MODELS = {
    "financial": "PaddleOCR-VL-1.8",
    "research": "PP-StructureV3",
}
DEFAULT_MODEL = DOC_TYPE_MODELS["financial"]
TOKEN_ENV = "PADDLEOCR_MCP_AISTUDIO_ACCESS_TOKEN"
TOKEN_SEPARATOR = ","

UPLOAD_TIMEOUT = 900.0
SMALL_TIMEOUT = 60.0
RETRY_ATTEMPTS = 3
RETRY_DELAY = 2.0
POLL_INTERVAL = 3.0

# 轮询被限流时等多久再问、最多问几次。不换 KEY：任务号属于提交它的账号。
POLL_RATE_LIMIT_WAIT = 5.0
POLL_RATE_LIMIT_ATTEMPTS = 3

# 图片地址带签名会过期，重试别拖太久
IMAGE_RETRY_ATTEMPTS = 2
IMAGE_RETRY_DELAY = 1.0

# 三个开关照官方示例给 False，也不给使用者开口子——没试过打开的效果
OPTIONAL_PAYLOAD = {
    "useDocOrientationClassify": False,
    "useDocUnwarping": False,
    "useChartRecognition": False,
}


class SubmitRejected(Exception):
    """服务用非 200、或者非 0 的 code 拒了这次请求。

    提交和轮询都可能走到这里，所以消息里那个 what 是传入的——轮询失败时
    说「服务拒了这次提交」是错的，用户会以为卡在提交那一步。
    """

    def __init__(self, status, code=None, msg="", trace_id=None, what="请求"):
        self.status = status
        self.code = code
        self.msg = msg
        self.trace_id = trace_id
        bits = [f"服务拒了这次{what}：HTTP {status}"]
        if code is not None:
            bits.append(f"code={code}")
        if msg:
            bits.append(msg)
        if trace_id:
            bits.append(f"traceId={trace_id}")
        super().__init__("  ".join(bits))


REJECTION_QUOTA = "quota"
REJECTION_KEY_DEAD = "key_dead"
REJECTION_RATE_LIMITED = "rate_limited"
REJECTION_UNKNOWN_429 = "unknown_429"
REJECTION_OTHER = "other"

# 限流相关的时间参数。官方文档没有公开 12002 的触发窗口和恢复时间，
# 这几个数是待实测的可调值，不是官方数字。
RATE_LIMIT_COOLDOWN = 5.0      # 单个 KEY 被限流后冷却几秒
ALL_KEYS_LIMITED_WAIT = 30.0   # 全部 KEY 都不可用时等几秒再试
RATE_LIMIT_ROUNDS = 3          # 全池连续等几轮仍不可用就报错


def classify_rejection(exc):
    """判断一次提交被拒该不该换 KEY。

    官方两份文档对「额度用完」的状态码说法不一致：异步接口文档写 403 +
    code 12001，通用配额文档写 429。2026-11-05 实测：无效 token 返回
    401 + code 401。所以按 code 优先、状态码兜底，429 且没有 code 时
    归到 unknown_429。
    """
    if exc.code == 12001:
        return REJECTION_QUOTA
    if exc.code == 12002:
        return REJECTION_RATE_LIMITED
    if exc.status in (401, 403):
        return REJECTION_KEY_DEAD
    if exc.status == 429:
        return REJECTION_UNKNOWN_429
    return REJECTION_OTHER


class AllTokensExhausted(Exception):
    """没有可用的 KEY 了。消息里只出现序号，不出现 KEY 值。"""

    def __init__(self, reasons):
        lines = ["没有可用的 KEY："]
        for index in sorted(reasons):
            lines.append(f"  KEY {index + 1}：{reasons[index]}")
        super().__init__("\n".join(lines))


class NoTokenAvailable(Exception):
    """当前没有可用的 KEY，但冷却结束后可能恢复。

    与 AllTokensExhausted 的区别：这里还有 KEY 只是都在冷却，等一会儿
    再试可能就能用；AllTokensExhausted 是全都永久划掉了。
    """

    def __init__(self, reasons):
        self.reasons = reasons
        lines = ["所有 KEY 都暂时不可用："]
        for index in sorted(reasons):
            lines.append(f"  KEY {index + 1}：{reasons[index]}")
        super().__init__("\n".join(lines))


class TokenPool:
    """按顺序消耗的 KEY 池，线程安全。

    被限流的 KEY 进入冷却，冷却结束后可以再次被选中；额度用完或无效的
    KEY 用 retire 永久划掉。
    """

    def __init__(self, tokens):
        self._tokens = list(tokens)
        self._index = 0
        self._retired = set()
        self._reasons = {}
        self._cool_until = {}
        self._lock = threading.Lock()

    def _next_available(self, now, exclude=()):
        """从当前位置环形找第一个未划掉、不在冷却中、不在 exclude 里的位置。"""
        for step in range(len(self._tokens)):
            index = (self._index + step) % len(self._tokens)
            if index in self._retired:
                continue
            if self._cool_until.get(index, 0.0) > now:
                continue
            if self._tokens[index] in exclude:
                continue
            return index
        return None

    def _reasons_now(self, now, exclude=()):
        reasons = {}
        for index in range(len(self._tokens)):
            if index in self._retired:
                reasons[index] = self._reasons.get(index, "不可用")
            elif self._cool_until.get(index, 0.0) > now:
                reasons[index] = "被限流"
            elif self._tokens[index] in exclude:
                reasons[index] = "已试满 3 次"
        return reasons

    def _reason_word(self, reason):
        kind = (classify_rejection(reason)
                if isinstance(reason, SubmitRejected) else None)
        return {REJECTION_QUOTA: "额度不足",
                REJECTION_KEY_DEAD: "无效"}.get(kind, "不可用")

    def current(self, exclude=()):
        with self._lock:
            now = time.monotonic()
            index = self._next_available(now, exclude)
            if index is not None:
                self._index = index
                return self._tokens[index]
            reasons = self._reasons_now(now, exclude)
            if len(self._retired) < len(self._tokens):
                raise NoTokenAvailable(reasons)
            raise AllTokensExhausted(reasons)

    def live_tokens(self):
        """还没被划掉的 KEY，按池里的顺序去重。"""
        with self._lock:
            seen = []
            for index, token in enumerate(self._tokens):
                if index in self._retired:
                    continue
                if token not in seen:
                    seen.append(token)
            return tuple(seen)

    def retire(self, token, reason):
        with self._lock:
            indexes = [index for index, value in enumerate(self._tokens)
                       if value == token and index not in self._retired]
            if not indexes:
                return False
            shown = self._index if self._index in indexes else indexes[0]
            for index in indexes:
                self._retired.add(index)
                self._reasons[index] = reason
            if self._index in indexes:
                self._index = (self._index + 1) % len(self._tokens)
            word = self._reason_word(reason)
            nxt = self._next_available(time.monotonic())
            if nxt is not None:
                print(f"KEY {shown + 1} {word}，改用 KEY {nxt + 1}")
            else:
                print(f"KEY {shown + 1} {word}，没有更多 KEY 了")
            return True

    def cool(self, token, seconds):
        with self._lock:
            indexes = [index for index, value in enumerate(self._tokens)
                       if value == token and index not in self._retired]
            if not indexes:
                return False
            now = time.monotonic()
            # 同值的多个位置是同一把 KEY，服务按 KEY 限流：必须一起冷却，
            # 不然没冷却的那个位置会被一直选中、反复打同一个限流的 KEY。
            for index in indexes:
                self._cool_until[index] = now + seconds
            shown = self._index if self._index in indexes else indexes[0]
            nxt = self._next_available(now)
            if nxt is not None:
                print(f"KEY {shown + 1} 被限流，改用 KEY {nxt + 1}")
            else:
                print(f"KEY {shown + 1} 被限流，暂时没有可用 KEY")
            return True

    def label(self, token):
        with self._lock:
            try:
                return f"KEY {self._tokens.index(token) + 1}"
            except ValueError:
                return "KEY"


class JobFailed(Exception):
    """任务跑起来之后失败了。"""


class TaskFailed(JobFailed):
    """服务端判任务失败（state == 'failed'）。"""


class NetworkError(Exception):
    """连不上服务，或者连着失败太多次。"""


def get_tokens():
    """按环境变量里的书写顺序返回所有 token。

    多个账号的 token 用英文逗号隔开；每一项去掉首尾空白，空项丢掉。
    """
    raw = os.environ.get(TOKEN_ENV, "")
    tokens = [part.strip() for part in raw.split(TOKEN_SEPARATOR)]
    tokens = [part for part in tokens if part]
    if not tokens:
        raise SystemExit(
            f"环境里没有 {TOKEN_ENV}。\n"
            f"它是这个 skill 唯一认的 token 来源，在 ~/.claude/settings.json 的 "
            f"env 段里设一次即可；多个账号的 token 用英文逗号隔开：\n"
            f'  {{"env": {{"{TOKEN_ENV}": "<token1>,<token2>"}}}}'
        )
    return tokens


def get_token():
    """兼容旧调用：返回第一个 token。"""
    return get_tokens()[0]


def _retry(fn, what, attempts=None, delay=None):
    """网络类错误重试；HTTP 状态码的错误不在这里管。"""
    attempts = RETRY_ATTEMPTS if attempts is None else attempts
    delay = RETRY_DELAY if delay is None else delay
    last = None
    for i in range(attempts):
        try:
            return fn()
        except requests.RequestException as exc:
            last = exc
            if i + 1 < attempts:
                time.sleep(delay * (i + 1))
    raise NetworkError(f"{what}连不上服务，试了 {attempts} 次：{last}") from last


def _body_of(resp):
    """取响应体。网关返回 HTML 错误页时 resp.json() 会抛，一律退回空字典。"""
    try:
        body = resp.json()
    except (ValueError, requests.RequestException):
        body = None
    return body if isinstance(body, dict) else {}


def _text_of(resp):
    """取响应正文。压缩体坏掉时 resp.text 也会抛（ContentDecodingError）。"""
    try:
        return resp.text
    except requests.RequestException:
        return ""


def _data_of(body):
    """取信封里的 data。不是对象就退回空字典（`data` 是列表时 .get 会炸）。"""
    data = body.get("data")
    return data if isinstance(data, dict) else {}


def _rejected_from(resp, what="请求"):
    """把失败的响应变成异常。响应体不是 JSON 时也不能崩在解码上。"""
    body = _body_of(resp)
    msg = body.get("msg") or _text_of(resp)[:300]
    if resp.status_code == 401:
        # 1.29.4 及以前不拆逗号：多个 KEY 写成 "a,b" 时整串被当成一个 token
        # 发出去，服务只回 401。把最可能的原因直接写在报错里。
        msg = (msg + "  " if msg else "") + (
            "如果环境变量里写了多个 KEY（英文逗号分隔），"
            "请确认脚本版本支持多 KEY（1.29.5 起）；否则请检查 KEY 是否正确。")
    return SubmitRejected(
        status=resp.status_code,
        code=body.get("code"),
        msg=msg,
        trace_id=body.get("traceId"),
        what=what,
    )


def submit(target, model, token):
    """提交一份 PDF（本地路径或公网网址），返回 jobId。

    服务与网络这两条路上，它只往外抛 SubmitRejected 和 NetworkError，调用方
    （并发那层）接得住这两种。所以「服务说成功却没给任务号」也按提交被拒办——
    拿不到任务号走不下去，而 _rejected_from 会把原始响应体带进 msg，用户看得
    见服务到底回了什么。

    本地文件读不出来（不存在、没权限）时抛的是 OSError，**不包成
    SubmitRejected**：那是本机的问题，说成「服务拒了这次提交」是编瞎话；也不
    包成 NetworkError——那会把本机的毛病说成网络问题。Task 12 的捕获表里
    带着 OSError，一样只让这一份失败。

    只发一次请求，网络异常不在这里重试：换 KEY 重试由调用方决定。
    """
    payload = OPTIONAL_PAYLOAD
    headers = {"Authorization": f"bearer {token}"}

    def once():
        if target.startswith("http"):
            h = dict(headers, **{"Content-Type": "application/json"})
            return requests.post(JOB_URL, headers=h, timeout=SMALL_TIMEOUT, json={
                "fileUrl": target,
                "model": model,
                "optionalPayload": payload,
            })
        with open(os.path.abspath(target), "rb") as f:
            return requests.post(
                JOB_URL, headers=headers, timeout=UPLOAD_TIMEOUT,
                data={"model": model,
                      "optionalPayload": json.dumps(payload)},
                files={"file": f})

    try:
        resp = once()
    except requests.RequestException as exc:
        raise NetworkError(f"提交连不上服务：{exc}") from exc
    body = _body_of(resp)
    job_id = _data_of(body).get("jobId")
    if resp.status_code != 200 or body.get("code") or not job_id:
        raise _rejected_from(resp, "提交")
    return job_id


_KNOWN_STATES = ("pending", "running", "done", "failed")


def poll(job_id, token, on_progress=None):
    """反复问任务状态，直到完成或失败。返回结果 JSONL 的地址。

    **没有总超时**——这是不用 paddleocr-mcp 库的主要理由之一：那个库把
    轮询超时写死 600 秒，超了就扔异常，而任务在服务端还在跑。

    往外抛三种异常，Task 12 的捕获表接得住这三种：服务拒了这次询问时抛
    SubmitRejected（同 submit，HTTP 200 但 code 非 0 也算拒了——那时候服务
    写的原因比「没见过的任务状态：None」有用得多）；任务本身失败抛
    JobFailed——其中状态 failed 抛的是它的子类 TaskFailed，说完成了却没给
    地址、报了没见过的状态抛的是 JobFailed 本身（调用方只重试 TaskFailed，
    其余 JobFailed 不重试）；连不上服务抛 NetworkError。
    """
    headers = {"Authorization": f"bearer {token}"}
    limited = 0
    while True:
        resp = _retry(
            lambda: requests.get(f"{JOB_URL}/{job_id}", headers=headers,
                                 timeout=SMALL_TIMEOUT),
            "轮询")
        body = _body_of(resp)
        if resp.status_code != 200 or not body or body.get("code"):
            exc = _rejected_from(resp, "轮询")
            kind = classify_rejection(exc)
            if (kind in (REJECTION_RATE_LIMITED, REJECTION_UNKNOWN_429)
                    and limited < POLL_RATE_LIMIT_ATTEMPTS):
                limited += 1
                time.sleep(POLL_RATE_LIMIT_WAIT)
                continue
            raise exc
        data = _data_of(body)
        # 能正常拿到一次任务状态，说明 KEY 现在是可用的；之前的限流
        # 不该继续占用重试次数，否则长任务会被零星限流提前判死。
        limited = 0
        state = data.get("state")

        if state == "failed":
            raise TaskFailed(f"任务失败：{data.get('errorMsg') or '服务没说原因'}")
        if state == "done":
            url = (data.get("resultUrl") or {}).get("jsonUrl")
            if not url:
                raise JobFailed("任务说完成了，但没给结果地址")
            return url
        if state not in _KNOWN_STATES:
            raise JobFailed(f"没见过的任务状态：{state!r}")
        if state == "running" and on_progress:
            prog = data.get("extractProgress")
            if prog:
                on_progress(prog.get("extractedPages"), prog.get("totalPages"))
        time.sleep(POLL_INTERVAL)


def fetch_jsonl(url):
    """下载结果 JSONL。

    自己按 UTF-8 解，不用 resp.text——那是让 requests 去猜编码：它碰上没有
    charset 的 text/* 一律按 ISO-8859-1 解，而对象存储常把 JSONL 当 text/plain
    发，中文就会静默变成乱码。JSON 按规范就是 UTF-8；utf-8-sig 顺带吃掉 BOM。
    """
    resp = _retry(lambda: requests.get(url, timeout=UPLOAD_TIMEOUT), "取结果")
    if resp.status_code != 200:
        raise JobFailed(f"取结果失败：HTTP {resp.status_code}")
    return resp.content.decode("utf-8-sig")


def fetch_image(url):
    """按网址把一张图取回来。

    返回的 Content-Type 一律是 application/octet-stream，别拿它判断类型；
    文件头和扩展名都按网址路径里的文件名来。
    """
    resp = _retry(lambda: requests.get(url, timeout=SMALL_TIMEOUT), "取图",
                  attempts=IMAGE_RETRY_ATTEMPTS, delay=IMAGE_RETRY_DELAY)
    if resp.status_code != 200:
        raise NetworkError(f"图床返回 HTTP {resp.status_code}")
    return resp.content
