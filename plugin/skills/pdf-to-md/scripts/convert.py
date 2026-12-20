"""pdf-to-md 的命令行入口：参数、任务池、进度条、跳过判断、落盘。"""
import argparse
import importlib.util
import json
import os
import sys
import threading
import time
import traceback
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import aistudio
import aistudio_web
import markdown as md_utils

REQUIRED = ("requests", "lxml", "tabulate")
# 官网方式要开浏览器；playwright 只在走官网时才查。
WEB_REQUIRED = REQUIRED + ("playwright",)
_INSTALL_HINT = "uv run --with requests --with lxml --with tabulate"
_WEB_INSTALL_HINT = ("uv run --with requests --with lxml --with tabulate "
                     "--with playwright")

# 429 没带 code 时，官方文档分不清是配额还是限流：先等一次再换 KEY。
# 等的时间够短的限流恢复，又不会在配额用完时白拖太久。
UNKNOWN_429_WAIT = 5.0

# 提交相关失败（提交 5xx、提交网络异常、轮询到任务失败）时，同一个 KEY
# 连续试几次（含第一次），每次失败后等多久；试满就换下一个 KEY。
# 改 KEY_RETRY_ATTEMPTS 时要同步 aistudio.py _reasons_now 的「已试满 3 次」文案。
KEY_RETRY_ATTEMPTS = 3
KEY_RETRY_DELAY = 5.0


def missing_dependencies(names=REQUIRED):
    """哪些依赖没装。"""
    return [name for name in names if importlib.util.find_spec(name) is None]


def check_dependencies(names=REQUIRED, hint=_INSTALL_HINT):
    """缺依赖就报错退出，报清楚缺哪个、怎么补。

    这个检查非做不可：缺 lxml/tabulate 时导入会直接炸（这是好事），
    但炸出来的是裸的 ModuleNotFoundError，看不出该拿哪条命令去跑。
    """
    missing = missing_dependencies(names)
    if missing:
        raise SystemExit(
            f"缺依赖：{'、'.join(missing)}。\n"
            f"不用改环境，这条命令会把它们临时装好再跑：\n"
            f"  {hint} python <本脚本> …")


@dataclass
class Task:
    target: str     # 本地路径或网址，原样交给 aistudio.submit
    name: str       # 输出目录名
    origin: str     # 给人看的来源写法


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="convert.py",
        description="把 PDF 转成 Markdown，正文引用的图片一并落到本地")
    parser.add_argument("inputs", nargs="+",
                        help="PDF 文件、装着 PDF 的目录，或 PDF 的公网网址")
    parser.add_argument("--output", required=True,
                        help="输出根目录（必填）")
    parser.add_argument("--model", default=None,
                        help="接口认的模型名，不给时按 --doc-type 决定；"
                             "给了就用它，不看 --doc-type")
    parser.add_argument("--doc-type", choices=("research", "financial"),
                        default="financial",
                        help="文档类型，决定默认模型：financial 用 "
                             f"{aistudio.DOC_TYPE_MODELS['financial']}，"
                             f"research 用 "
                             f"{aistudio.DOC_TYPE_MODELS['research']}。"
                             "默认 financial")
    parser.add_argument("--force", action="store_true",
                        help="已转过的也重转")
    parser.add_argument("--jobs", type=int, default=4,
                        help="同时最多几个文件在转，默认 4")
    parser.add_argument("--debug", action="store_true",
                        help="保留完整过程：服务原始结果、解析后的页表、"
                             "图片对照和失败原因。放在输出目录的 debug/ 下，"
                             "每次运行一个带时间戳的子目录")
    args = parser.parse_args(argv)

    if args.jobs < 1:
        parser.error(f"--jobs 至少是 1，给的是 {args.jobs}")

    if args.model is None:
        args.model = aistudio.DOC_TYPE_MODELS[args.doc_type]

    if os.path.isfile(args.output):
        parser.error(f"--output 得是个目录，但 {args.output} 已经是个文件了")

    return args


def _is_url(raw):
    """网址只有这两种写法。

    别写成 `startswith("http")`——那会把一个真名叫 `http_notes.pdf` 的本地
    文件也认成网址，`isfile` 那一步根本轮不到，那个相对路径会被当成网址
    丢给服务端。
    """
    return raw.startswith(("http://", "https://"))


def output_dir_name(target):
    """从输入推一个输出目录名。"""
    if _is_url(target):
        path = urlparse(target).path
        last = path.rstrip("/").rsplit("/", 1)[-1]
        if not last:
            last = urlparse(target).netloc or "document"
        stem = last.rsplit(".", 1)[0] if "." in last else last
        return stem or "document"
    return os.path.splitext(os.path.basename(target))[0]


def collect_inputs(raw_inputs):
    """把命令行给的东西摊成任务表：去重、去同名撞车。"""
    targets = []
    for raw in raw_inputs:
        if _is_url(raw):
            targets.append(raw)
            continue
        path = os.path.abspath(raw)
        if os.path.isdir(path):
            found = sorted(str(p) for p in Path(path).rglob("*.pdf")
                           if p.is_file())
            targets.extend(found)
        elif os.path.isfile(path):
            targets.append(path)
        else:
            raise SystemExit(f"找不到：{raw}")

    # 同一份输入给了两次，只算一次
    seen = set()
    unique = []
    for t in targets:
        key = t if _is_url(t) else os.path.normcase(os.path.abspath(t))
        if key in seen:
            continue
        seen.add(key)
        unique.append(t)

    if not unique:
        raise SystemExit("没找到任何 PDF。给目录时会递归找 *.pdf，"
                         "目录里没有就什么都不会转。")

    # 两份不同路径的同名 PDF 会抢同一个输出目录，错开
    tasks = []
    taken = set()
    for t in unique:
        name = output_dir_name(t)
        if name in taken:
            n = 2
            while f"{name}-{n}" in taken:
                n += 1
            print(f"提示：{t} 与前面某份同名，输出目录改成 {name}-{n}/",
                  file=sys.stderr)
            name = f"{name}-{n}"
        taken.add(name)
        tasks.append(Task(target=t, name=name, origin=t))
    return tasks


class EmptyDocument(Exception):
    """这份 PDF 清理完一页能用的正文都没有。"""


@dataclass
class Result:
    name: str
    pages: int
    seconds: float
    missing_images: list


def already_done(out_root, name):
    """输出目录里有那份 md 就算转过了。

    只看 md 在不在，**不看源文件的修改时间**——省掉记账。代价是源 PDF
    更新过之后要自己加 --force，这条记在方案的「已知局限」里。
    """
    return os.path.isfile(os.path.join(out_root, name, f"{name}.md"))


def _write_text_file(path, text):
    """按 UTF-8、LF 写文件；缺的目录一并建出来。"""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _new_debug_dir(task, out_root, started):
    """给这一次转换建一个带时间戳的调试目录。

    同一份 PDF 重跑几次就留几份，后一次不覆盖前一次——排查时最需要的
    往往正是失败那一趟的过程。
    """
    root = os.path.join(out_root, task.name, "debug")
    base = time.strftime("%Y%m%d-%H%M%S", time.localtime(started))
    path = os.path.join(root, base)
    n = 1
    while os.path.exists(path):
        n += 1
        path = os.path.join(root, f"{base}-{n}")
    os.makedirs(os.path.join(path, "raw"), exist_ok=True)
    return path


def _debug_write(debug_dir, name, text):
    """往调试目录写一份文本；没开调试时什么都不做。"""
    if not debug_dir:
        return
    _write_text_file(os.path.join(debug_dir, name), text)


def _debug_json(debug_dir, name, data):
    """往调试目录写一份 JSON；没开调试时什么都不做。"""
    if not debug_dir:
        return
    _debug_write(debug_dir, name,
                 json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def _debug_pages(debug_dir, stage, pages):
    """把解析后的页表写成 JSONL：页码、正文、图片网址都在里面。"""
    if not debug_dir:
        return
    lines = [json.dumps({
        "index": page.index,
        "text": page.text,
        "images": page.images,
    }, ensure_ascii=False) for page in pages]
    _debug_write(debug_dir, os.path.join("parsed", f"{stage}.jsonl"),
                 "\n".join(lines) + ("\n" if lines else ""))


def _debug_error(debug_dir):
    """把当前异常连同栈写进 error.txt；已经失败时它不能再挡路。"""
    if not debug_dir:
        return
    try:
        _write_text_file(os.path.join(debug_dir, "error.txt"),
                         traceback.format_exc())
    except OSError:
        pass


def _submit_and_poll(target, model, pool, on_progress=None):
    """提交并轮询，返回 `(job_id, jsonl_url)`。

    提交 5xx、提交网络异常、轮询到任务失败时换 KEY 重试：同一个 KEY 连续
    试 KEY_RETRY_ATTEMPTS 次（含第一次），每次失败后等 KEY_RETRY_DELAY，
    试满再换下一个 KEY；所有未划掉的 KEY 都试满，抛最后一次失败的异常本身。
    额度用完、KEY 失效、限流走原有规则：划掉或冷却后换下一个 KEY，不占这
    3 次。轮询时抛出的其它错误原样抛出，不换 KEY、不重试。
    """
    token = None
    failures = {}
    waits = 0
    last = None

    def all_tried():
        """未划掉的 KEY 都试满 KEY_RETRY_ATTEMPTS 次了吗。"""
        live = pool.live_tokens()
        return bool(live) and all(
            failures.get(key, 0) >= KEY_RETRY_ATTEMPTS for key in live)

    while True:
        # 第 1 步：手上没有 KEY 时从池里取一个
        if token is None:
            if all_tried():
                raise last
            excluded = {key for key, n in failures.items()
                        if n >= KEY_RETRY_ATTEMPTS}
            try:
                token = pool.current(exclude=excluded)
            except aistudio.NoTokenAvailable as exc:
                waits += 1
                if waits > aistudio.RATE_LIMIT_ROUNDS:
                    raise aistudio.AllTokensExhausted(exc.reasons)
                time.sleep(aistudio.ALL_KEYS_LIMITED_WAIT)
                continue

        retry_exc = None

        # 第 2 步：提交并分类
        try:
            job_id = aistudio.submit(target, model, token)
        except aistudio.SubmitRejected as exc:
            kind = aistudio.classify_rejection(exc)
            if kind == aistudio.REJECTION_RATE_LIMITED:
                pool.cool(token, aistudio.RATE_LIMIT_COOLDOWN)
                token = None
                continue
            if kind in (aistudio.REJECTION_QUOTA, aistudio.REJECTION_KEY_DEAD):
                pool.retire(token, exc)
                token = None
                continue
            if kind == aistudio.REJECTION_UNKNOWN_429:
                time.sleep(UNKNOWN_429_WAIT)
                try:
                    job_id = aistudio.submit(target, model, token)
                except aistudio.SubmitRejected as again:
                    again_kind = aistudio.classify_rejection(again)
                    if again_kind == aistudio.REJECTION_RATE_LIMITED:
                        pool.cool(token, aistudio.RATE_LIMIT_COOLDOWN)
                        token = None
                        continue
                    # 第二次已经明确是额度用完或 KEY 失效，照样换下一个：
                    # 「限流层先回 429、稍后配额层回 12001」是一条现实序列，
                    # 这时候把 KEY 留在池子里，这一趟永远换不到下一个。
                    if again_kind in (aistudio.REJECTION_UNKNOWN_429,
                                      aistudio.REJECTION_QUOTA,
                                      aistudio.REJECTION_KEY_DEAD):
                        pool.retire(token, again)
                        token = None
                        continue
                    if (again_kind == aistudio.REJECTION_OTHER
                            and 500 <= again.status < 600):
                        retry_exc = again
                    else:
                        raise
                except aistudio.NetworkError as again:
                    retry_exc = again
            elif kind == aistudio.REJECTION_OTHER and 500 <= exc.status < 600:
                retry_exc = exc
            else:
                raise
        except aistudio.NetworkError as exc:
            retry_exc = exc

        if retry_exc is None:
            # 第 3 步：轮询。只有任务失败进第 4 步；其它异常原样抛出
            try:
                jsonl_url = aistudio.poll(job_id, token,
                                          on_progress=on_progress)
            except aistudio.TaskFailed as exc:
                retry_exc = exc
            if retry_exc is None:
                return job_id, jsonl_url

        # 第 4 步：可重试的失败记在当前 KEY 上
        failures[token] = failures.get(token, 0) + 1
        last = retry_exc
        if all_tried():
            raise last
        if failures[token] >= KEY_RETRY_ATTEMPTS:
            print(f"{pool.label(token)} 已失败 {failures[token]}/"
                  f"{KEY_RETRY_ATTEMPTS} 次，{KEY_RETRY_DELAY:g} "
                  f"秒后换下一个 KEY")
        else:
            print(f"{pool.label(token)} 第 {failures[token]}/"
                  f"{KEY_RETRY_ATTEMPTS} 次失败，{KEY_RETRY_DELAY:g} "
                  f"秒后用同一个 KEY 重试")
        time.sleep(KEY_RETRY_DELAY)
        if failures[token] >= KEY_RETRY_ATTEMPTS:
            token = None


def _finish_document(task, out_root, pages, t0, debug_dir=None):
    """把页表清理、拼装、取图、落盘。"""
    names = md_utils.allocate_names(pages)
    downloads = list(md_utils.image_downloads(pages, names))
    document = md_utils.assemble(pages, names)

    # 守门看的是**清理之后**要落盘的那份东西，不是解析出来的原文：清理前每页都空
    # 的，清理后必然也空，所以这一道覆盖了旧的「一页都没有」和「一页正文都没有」
    # ——整项空、markdown 空、每页只剩页码标记，落下来都是一个只有换行的 md。
    # 报失败比静默交一个空文件好；整份都是空白页的 PDF 也就跟着判失败了。
    if not document.strip():
        raise EmptyDocument(
            f"{task.origin} 清理完什么都不剩。服务收下了这份文件，"
            f"但结果里没有一页能用的正文——可能是空文档、整份都读不出内容，"
            f"也可能是取回来的每页只剩页码这类清理时要删掉的东西。")

    out_dir = os.path.join(out_root, task.name)
    img_dir = os.path.join(out_dir, "images")
    os.makedirs(img_dir, exist_ok=True)

    # 取图要紧跟解析：网址带签名有有效期，不能先存着回头再取。
    missing = []
    for local, url in downloads:
        try:
            blob = aistudio.fetch_image(url)
        except (aistudio.NetworkError, aistudio.JobFailed):
            missing.append(local)
            continue
        with open(os.path.join(img_dir, local), "wb") as f:
            f.write(blob)

    if debug_dir:
        missing_set = set(missing)
        _debug_json(debug_dir, "images.json", [
            {"local": local, "url": url,
             "status": "missing" if local in missing_set else "ok"}
            for local, url in downloads])

    with open(os.path.join(out_dir, f"{task.name}.md"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(document + "\n")

    return Result(name=task.name, pages=len(pages),
                  seconds=time.time() - t0, missing_images=missing)


def convert_one(task, out_root, model, token, on_pages=None, debug=False,
                backend="api", web_session=None):
    """一份 PDF 走完全程：提交 → 轮询 → 取结果 → 取图 → 落盘。

    开了 debug 时，沿途的原始结果、解析后的页表和最终结果都写进
    `<输出根>/<任务名>/debug/<时间戳>/`，成功失败都留。

    `backend="api"` 是默认值，直接调这个函数的老代码不受影响；命令行
    只走这条路径，`official-web` 只有调用方直接传 `web_session` 时才可达。
    """
    t0 = time.time()

    pool = token if isinstance(token, aistudio.TokenPool) else aistudio.TokenPool(
        [token] if token else [])

    debug_dir = None
    if debug:
        debug_dir = _new_debug_dir(task, out_root, t0)
        task_meta = {
            "origin": task.origin,
            "target": task.target,
            "name": task.name,
            "model": model,
            "backend": backend,
            "started_at": time.strftime("%Y-%m-%d %H:%M:%S",
                                        time.localtime(t0)),
        }
        _debug_json(debug_dir, "task.json", task_meta)

    try:
        if backend == "official-web":
            if web_session is None:
                raise aistudio_web.BrowserError(
                    "官网方式没有浏览器会话——这是调用方接错了，不是环境问题。")
            outcome = web_session.parse(
                task.target, name=task.name, on_progress=on_pages,
                debug_dir=debug_dir)
            _debug_write(debug_dir, os.path.join("raw", "official.json"),
                         outcome.json_text)
            _debug_json(debug_dir, os.path.join("raw", "task-detail.json"),
                        outcome.detail)
            _debug_json(debug_dir, os.path.join("web", "task.json"), {
                "task_id": outcome.task_id,
                "task_url": outcome.task_url,
                "backend": backend,
                "profile": getattr(web_session, "profile_dir", ""),
            })
            pages = md_utils.parse_official_json(outcome.json_text)
            _debug_pages(debug_dir, "pages", pages)
            result = _finish_document(task, out_root, pages, t0,
                                      debug_dir=debug_dir)
        else:
            job_id, jsonl_url = _submit_and_poll(
                task.target, model, pool, on_progress=on_pages)
            raw = aistudio.fetch_jsonl(jsonl_url)
            _debug_write(debug_dir, os.path.join("raw", "result.jsonl"), raw)
            _debug_json(debug_dir, os.path.join("raw", "job.json"),
                        {"job_id": job_id, "jsonl_url": jsonl_url})
            pages = md_utils.parse_jsonl(raw)
            _debug_pages(debug_dir, "pages", pages)
            result = _finish_document(task, out_root, pages, t0,
                                      debug_dir=debug_dir)
    except Exception:
        if backend == "official-web" and web_session is not None:
            web_session.snapshot(debug_dir)
        _debug_error(debug_dir)
        raise

    _debug_json(debug_dir, "result.json", {
        "pages": result.pages,
        "seconds": round(result.seconds, 3),
        "missing_images": result.missing_images,
    })
    return result


def format_duration(seconds):
    total = int(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def _display_width(text):
    """终端里的显示宽度：中日韩字符占两格。"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1
               for ch in text)


class Progress:
    """一行动态进度 + 每个文件一行永久记录。

    好几个任务会同时想改那一行动态行，所以每次重画都加锁——不加会串字符。
    """

    def __init__(self, total, stream=None):
        self.total = total
        self.done = 0
        self.failed = 0
        self.skipped = 0
        self.inflight = {}          # 名字 → (已解析页数, 总页数)，总页数可能还不知道
        self.lock = threading.Lock()
        self.t0 = time.time()
        self.stream = stream if stream is not None else sys.stderr
        self._width = 0

    def _render_locked(self):
        elapsed = time.time() - self.t0
        bits = [f"{self.done}/{self.total} 完成"]
        if self.skipped:
            bits.append(f"跳过 {self.skipped}")
        if self.failed:
            bits.append(f"失败 {self.failed}")
        if self.inflight:
            running = "、".join(
                f"{name} {d}/{t} 页" if t else f"{name} …"
                for name, (d, t) in self.inflight.items())
            bits.append(f"进行中 {running}")
        bits.append(f"已用 {format_duration(elapsed)}")
        left = self.total - self.done - self.failed - self.skipped
        if self.done and left > 0:
            eta = elapsed / self.done * left
            bits.append(f"预计剩余 {format_duration(eta)}")
        line = "  ".join(bits)
        # 盖掉上一行的是 _clear_locked——它按记下来的宽度打一串空格。这里
        # 不用再补：三个调用点（add / pages / note）都先调了它，进来时
        # self._width 一定是 0，补出来永远是空串。
        self._width = _display_width(line)
        self.stream.write("\r" + line)
        self.stream.flush()

    def _clear_locked(self):
        if self._width:
            self.stream.write("\r" + " " * self._width + "\r")
            self._width = 0

    def add(self, name):
        with self.lock:
            self.inflight[name] = (None, None)
            self._clear_locked()
            self._render_locked()

    def pages(self, name, done, total):
        with self.lock:
            if name in self.inflight:
                self.inflight[name] = (done, total)
                self._clear_locked()
                self._render_locked()

    def note(self, text):
        """在动态行上方留一行永久的记录。"""
        with self.lock:
            self._clear_locked()
            self.stream.write(text + "\n")
            self._render_locked()

    def done_line(self, result):
        bits = [f"{result.name}  {result.pages} 页  "
                f"{format_duration(result.seconds)}"]
        if result.missing_images:
            bits.append(f"缺 {len(result.missing_images)} 张图："
                        + "、".join(result.missing_images))
        self.note("  ".join(bits))

    def close(self):
        with self.lock:
            self._clear_locked()
            self.stream.flush()


def run(tasks, args):
    """并发跑一批，返回退出码。一份失败不影响别的。"""
    progress = Progress(len(tasks))
    todo = []
    for task in tasks:
        if not args.force and already_done(args.output, task.name):
            progress.skipped += 1
            progress.note(f"跳过 {task.origin}（已经转过，要重转加 --force）")
            continue
        todo.append(task)

    failures = []
    missing = []

    backend = getattr(args, "backend", "api")
    model = getattr(args, "model", aistudio.DEFAULT_MODEL)

    # token 在这里拿，不在工作线程里拿：拿不到时抛的 SystemExit 得冒到 main，
    # 才能变成退出码和一句提示，而不是烂在某个线程里。
    # 全部文件都已转过时不必拿——那一趟根本不用 token。
    # 官网方式不用 API token，也不该因为没配 token 就报错。
    # 写成 aistudio.get_tokens() 而不是 from aistudio import get_tokens：本模块
    # 通篇用的是 aistudio.xxx，而且测试是把 aistudio.get_tokens 换掉的，
    # 提前绑进来的名字换不掉。
    tokens = aistudio.get_tokens() if todo and backend == "api" else None
    pool = aistudio.TokenPool(tokens) if tokens else None

    def work(task):
        progress.add(task.name)
        return convert_one(
            task, args.output, model, pool,
            on_pages=lambda d, t, n=task.name: progress.pages(n, d, t),
            debug=getattr(args, "debug", False), backend=backend)

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures = {executor.submit(work, t): t for t in todo}
        for future in as_completed(futures):
            task = futures[future]
            try:
                result = future.result()
            except (aistudio.SubmitRejected, aistudio.JobFailed,
                    aistudio.NetworkError, aistudio.AllTokensExhausted,
                    EmptyDocument, md_utils.JsonlLineError,
                    OSError) as exc:
                # OSError 是本机的问题（文件读不出来、目录建不了、盘写满了），
                # 不是服务那边的事。它照样只该让这一份失败——`submit` 读本地
                # 文件时 open() 抛的就是它，漏出去就是整批跟着崩。
                failures.append((task.origin, exc))
                with progress.lock:
                    progress.inflight.pop(task.name, None)
                    progress.failed += 1
                progress.note(f"失败 {task.origin}：{exc}")
                continue
            with progress.lock:
                progress.inflight.pop(task.name, None)
                progress.done += 1
            progress.done_line(result)
            if result.missing_images:
                missing.append(result)

    progress.close()

    if missing:
        print("\n有图没取回来（正文照常，只是那几张是坏图）：")
        for result in missing:
            print(f"  {result.name}：{'、'.join(result.missing_images)}")
    if failures:
        print(f"\n{len(failures)} 份失败：")
        for origin, exc in failures:
            print(f"  {origin}：{exc}")
        return 1
    return 0


def run_web(tasks, args):
    """官网方式：整个批次共用一个浏览器，按顺序一份一份跑。

    Playwright 的同步 API 不是线程安全的，所以这里不用 ThreadPoolExecutor。
    解析在服务端，本机只是上传和等结果；顺序跑不会多占多少时间。
    """
    progress = Progress(len(tasks))
    todo = []
    for task in tasks:
        if not args.force and already_done(args.output, task.name):
            progress.skipped += 1
            progress.note(f"跳过 {task.origin}（已经转过，要重转加 --force）")
            continue
        todo.append(task)

    if not todo:
        progress.close()
        return 0

    if getattr(args, "jobs", 1) > 1:
        progress.note("官网方式一次处理一份文件，--jobs 不生效")

    failures = []
    missing = []
    session_kwargs = dict(
        profile_dir=getattr(args, "browser_profile", None),
        channel=getattr(args, "browser_channel", None),
        login_timeout=getattr(args, "login_timeout",
                              aistudio_web.DEFAULT_LOGIN_TIMEOUT),
        web_timeout=getattr(args, "web_timeout",
                            aistudio_web.DEFAULT_WEB_TIMEOUT),
        allow_manual_login=not getattr(args, "no_wait_login", False),
    )
    try:
        with aistudio_web.WebSession(**session_kwargs) as session:
            session.ensure_login()
            for task in todo:
                progress.add(task.name)
                try:
                    result = convert_one(
                        task, args.output, args.model, None,
                        on_pages=lambda d, t, n=task.name:
                            progress.pages(n, d, t),
                        debug=getattr(args, "debug", False),
                        backend="official-web", web_session=session)
                except (aistudio_web.OfficialWebError, EmptyDocument,
                        md_utils.OfficialJsonError, OSError) as exc:
                    # 浏览器起不来、登录等不到、下载失败、JSON 形状不对，
                    # 都只让这一份失败；下一份照跑。
                    failures.append((task.origin, exc))
                    with progress.lock:
                        progress.inflight.pop(task.name, None)
                        progress.failed += 1
                    progress.note(f"失败 {task.origin}：{exc}")
                    continue
                with progress.lock:
                    progress.inflight.pop(task.name, None)
                    progress.done += 1
                progress.done_line(result)
                if result.missing_images:
                    missing.append(result)
    except aistudio_web.OfficialWebError as exc:
        # 浏览器本身起不来、或者登录等不到：整批都跑不了，一次说清。
        failures.append(("浏览器/登录", exc))
    finally:
        progress.close()

    if missing:
        print("\n有图没取回来（正文照常，只是那几张是坏图）：")
        for result in missing:
            print(f"  {result.name}：{'、'.join(result.missing_images)}")
    if failures:
        print(f"\n{len(failures)} 份失败：")
        for origin, exc in failures:
            print(f"  {origin}：{exc}")
        return 1
    return 0


def prefer_utf8(stream):
    """这一路输出被重定向走时，改成按 UTF-8 吐字节；真控制台不动。

    Windows 中文版上标准流接的是管道时，Python 取的是区域编码
    cp936：中文进度落成 GBK 字节，而接住它的一方（Claude Code 的任务窗口、
    编辑器里的输出面板）一律按 UTF-8 解，屏幕上就是「���」。
    UTF-8 是重定向场合的通行默认（Python 自己的 UTF-8 模式也是这个取向），
    所以判断只看「是不是被重定向」，不看对方是谁。

    真控制台不切：那里的编码是 Python 按终端挑好的——Windows 上走
    WriteConsoleW，本来就是 UTF-8；别的平台是 locale 编码，都对得上终端，
    换掉反而会花屏。

    流不认得 reconfigure（比如测试里的 StringIO）就放过，不是报错。
    """
    if stream.isatty():
        return
    if (getattr(stream, "encoding", "") or "").lower().replace("-", "") == "utf8":
        return
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")


def main(argv=None):
    # 在 parse_args 之前：参数写错时 argparse 那句提示也是中文
    prefer_utf8(sys.stdout)
    prefer_utf8(sys.stderr)
    args = parse_args(argv)
    try:
        check_dependencies(REQUIRED)
        tasks = collect_inputs(args.inputs)
        return run(tasks, args)
    except SystemExit as exc:      # 缺依赖、目录里没有 PDF、缺 token
        if exc.code and not isinstance(exc.code, int):
            print(exc.code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
