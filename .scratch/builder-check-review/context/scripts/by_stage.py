"""按 coding-workflow 流程阶段切分今天的会话，统计每段主线程忙碌、纯等子代理、模型停着等人的时间。"""
import json
import glob
import os
import datetime
import collections

TZ = datetime.timezone(datetime.timedelta(hours=8))
DAY = datetime.datetime(2026, 12, 26, tzinfo=TZ).timestamp() * 1000
BASE = r"C:/Users/Administrator/.claude/projects"


def pms(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000


def hms(h, m, s=0):
    return datetime.datetime(2026, 12, 26, h, m, s, tzinfo=TZ).timestamp() * 1000


def fmt(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, TZ).strftime("%H:%M:%S")


def dur_s(sec):
    sec = int(round(sec))
    if sec < 60:
        return f"{sec}s"
    return f"{sec // 60}m{sec % 60:02d}s"


def merge_iv(ivs, gap_ms=0):
    ivs = sorted([list(x) for x in ivs])
    if not ivs:
        return []
    out = [ivs[0]]
    for a, b in ivs[1:]:
        if a <= out[-1][1] + gap_ms:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def parse_main(f):
    api_reqs = {}
    api_iv = []
    tool_starts = {}
    tool_iv = []
    human_pts = []
    with open(f, encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    for line in lines:
        if '"timestamp"' not in line:
            continue
        if "2026-12-26" not in line and "2026-12-25T1" not in line and "2026-12-25T2" not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        ts = o.get("timestamp")
        if not ts:
            continue
        ms = pms(ts)
        if ms < DAY:
            continue
        t = o.get("type")
        if t == "api-request":
            api_reqs[o.get("id")] = ms
        elif t == "assistant" and not o.get("isSidechain"):
            c = (o.get("message") or {}).get("content") or []
            if isinstance(c, list):
                for x in c:
                    if isinstance(x, dict) and x.get("type") == "tool_use":
                        nm = x.get("name")
                        if nm not in ("Agent", "Task"):
                            tool_starts[x.get("id")] = (ms, nm)
        elif t == "user":
            if o.get("isSidechain"):
                continue
            c = (o.get("message") or {}).get("content")
            tids = []
            if isinstance(c, list):
                for x in c:
                    if isinstance(x, dict) and x.get("type") == "tool_result":
                        tids.append(x.get("tool_use_id"))
                if tids:
                    for tid in tids:
                        if tid in tool_starts:
                            s0, nm = tool_starts.pop(tid)
                            if nm != "AskUserQuestion":
                                tool_iv.append((s0, ms))
                    texts = [x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text"]
                    joined = "".join(texts).strip()
                    if joined and not o.get("isMeta") and not joined.startswith("<") and not joined.startswith("This session"):
                        human_pts.append(ms)
                    continue
            if isinstance(c, str):
                st = c.strip()
                if st.startswith("[Request interrupted"):
                    human_pts.append(ms)
                elif st and not st.startswith("<") and not st.startswith("This session") and not o.get("isMeta"):
                    human_pts.append(ms)
        elif t == "attachment":
            att = o.get("attachment") or {}
            if att.get("type") == "queued_command":
                human_pts.append(ms)

    req_end = {}
    for line in lines:
        if "assistant" not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        rr = o.get("requestRef")
        ts = o.get("timestamp")
        if rr in api_reqs and ts:
            ms = pms(ts)
            if ms >= DAY:
                req_end[rr] = max(req_end.get(rr, 0), ms)
    for rr, s0 in api_reqs.items():
        if rr in req_end and req_end[rr] >= s0:
            api_iv.append((s0, req_end[rr]))
    return api_iv, tool_iv, sorted(human_pts)


def parse_sub_busy(sf):
    api_reqs = {}
    api_iv = []
    t_starts = {}
    t_iv = []
    with open(sf, encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    for line in lines:
        if '"timestamp"' not in line or ("2026-12-26" not in line and "2026-12-25T1" not in line and "2026-12-25T2" not in line):
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        ts = o.get("timestamp")
        if not ts:
            continue
        ms = pms(ts)
        if ms < DAY:
            continue
        t = o.get("type")
        if t == "api-request":
            api_reqs[o.get("id")] = ms
        elif t == "assistant":
            for x in (o.get("message") or {}).get("content") or []:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    t_starts[x.get("id")] = ms
        elif t == "user":
            for x in (o.get("message") or {}).get("content") or []:
                if isinstance(x, dict) and x.get("type") == "tool_result" and x.get("tool_use_id") in t_starts:
                    s0 = t_starts.pop(x.get("tool_use_id"))
                    t_iv.append((s0, ms))
    req_end = {}
    for line in lines:
        if '"assistant"' not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        rr = o.get("requestRef")
        if rr in api_reqs and o.get("timestamp"):
            ms = pms(o["timestamp"])
            if ms >= DAY:
                req_end[rr] = max(req_end.get(rr, 0), ms)
    for rr, s0 in api_reqs.items():
        if rr in req_end and req_end[rr] >= s0:
            api_iv.append((s0, req_end[rr]))
    return api_iv + t_iv


def load_session(proj, sid):
    f = f"{BASE}/{proj}/{sid}.jsonl"
    api_iv, tool_iv, human_pts = parse_main(f)
    main_m = merge_iv(api_iv + tool_iv, gap_ms=1500)
    sub_iv = []
    sub_dir = f"{BASE}/{proj}/{sid}/subagents"
    for sf in glob.glob(os.path.join(sub_dir, "*.jsonl")):
        sub_iv.extend(parse_sub_busy(sf))
    sub_m = merge_iv(sub_iv, gap_ms=1500)
    # 子代理任务区间（含派发前一小段）：用于算 builder check 等特定类别的墙钟
    return {"main": main_m, "sub": sub_m, "human_pts": human_pts}


def seg_stat(sess, a, b):
    """统计 [a,b] 内：主线程忙碌、纯等子代理、机器全停(<=10min间隔)的时间。互斥。"""
    # 裁剪 main / sub 到 [a, b]
    mm = [(max(x, a), min(y, b)) for x, y in sess["main"] if y > a and x < b]
    sm = [(max(x, a), min(y, b)) for x, y in sess["sub"] if y > a and x < b]
    u = merge_iv(mm + sm, gap_ms=0)
    pts = sorted({t for iv in (mm + sm) for t in iv} | {p for p in sess["human_pts"] if a <= p <= b} | {a, b})
    main_s = sub_s = idle_s = leave_s = 0.0
    for x, y in zip(pts, pts[1:]):
        if y - x <= 0:
            continue
        mid = (x + y) / 2
        if any(p <= mid <= q for p, q in mm):
            main_s += (y - x) / 1000.0
        elif any(p <= mid <= q for p, q in sm):
            sub_s += (y - x) / 1000.0
        else:
            if y - x > 10 * 60 * 1000:
                leave_s += (y - x) / 1000.0
            else:
                idle_s += (y - x) / 1000.0
    return main_s, sub_s, idle_s, leave_s


# 每个会话按流程阶段划分的区间（含起止注释）
SESSIONS = {
    "忽略式丢弃 (76c97803)": (
        "C--Study-work", "76c97803-b7a6-4373-863c-37e736c109ee",
        [
            ("需求问答讨论 (grilling/domain-modeling 反复确认)", hms(10, 38, 54), hms(10, 48, 15)),
            ("需求两份文档整理 + domain-modeling + 转ready (10:48-10:54)", hms(10, 48, 15), hms(10, 54, 17)),
            ("阶段1架构+阶段2高层（判为不适用，快速结论文档）", hms(10, 54, 17), hms(10, 54, 37)),
            ("开发详细设计 (brainstorming+detailed-design+domain+builder check 两轮)", hms(10, 54, 37), hms(11, 9, 59)),
            ("writing-plans 写实施计划", hms(11, 9, 59), hms(11, 16, 49)),
            ("开发执行 subagent-driven-development (7个Task+评审+终审+修复)", hms(11, 16, 49), hms(11, 45, 36)),
            ("测评设计 test-case-design 六份文档+独立复查", hms(11, 45, 36), hms(12, 4, 52)),
            ("测评落成跑测 /skill-upper (含落成子代理)", hms(12, 4, 52), hms(12, 21, 11)),
            ("交付/打包FTP (13:12-13:16)", hms(13, 12, 48), hms(13, 16, 30)),
        ],
    ),
    "合法sheet名单 (3b1b6721)": (
        "C--Study-work", "3b1b6721-6989-4deb-bf56-12367aaaaf6f",
        [
            ("需求/接口方案讨论 (grilling 反复，含13:46-13:56离开10m)", hms(13, 38, 53), hms(14, 9, 42)),
            ("需求两份文档+domain-modeling (requirements/nfr/ready)", hms(14, 9, 42), hms(14, 11, 29)),
            ("阶段1架构设计 (写文档+domain-modeling+builder check+批准)", hms(14, 11, 29), hms(14, 16, 59)),
            ("阶段2高层设计 (写文档+domain-modeling+builder check+批准)", hms(14, 16, 59), hms(14, 23, 27)),
            ("开发详细设计 (brainstorming+detailed-design+domain+builder check+批准)", hms(14, 23, 27), hms(14, 28, 58)),
            ("writing-plans 写实施计划", hms(14, 28, 58), hms(14, 30, 8)),
            ("开发执行 executing-plans (Native TDD+分支评审+收尾)", hms(14, 30, 8), hms(14, 38, 59)),
            ("测评设计 test-case-design 六份文档+独立复查", hms(14, 38, 59), hms(15, 7, 57)),
            ("测评落成跑测 /skill-upper (主线程直接跑pytest提交)", hms(15, 7, 57), hms(15, 13, 30)),
            ("交付/打包FTP (15:18-15:22)", hms(15, 18, 29), hms(15, 22, 30)),
        ],
    ),
    "空表合并今日段 (dbae223b)": (
        "C--Study-work", "dbae223b-5835-469f-b820-5867421a5fef",
        [
            ("开发执行 executing-plans 续跑 + 整体代码复核 + finishing-branch", hms(8, 59, 18), hms(9, 9, 23)),
            ("测评设计 test-case-design 六份文档+独立复查", hms(9, 9, 23), hms(9, 30, 30)),
            ("测评落成跑测 /skill-upper (代码测评)", hms(9, 30, 30), hms(9, 41, 23)),
            ("提交与打包FTP", hms(9, 41, 23), hms(9, 46, 50)),
        ],
    ),
    "skill-upper路由 (77131acf)": (
        "C--Study-shared-skills", "77131acf-2b04-4141-ba94-a812ceaa9a06",
        [
            ("需求环节 grilling + 需求两份文档 + skill-judge(后手动跳过)", hms(11, 57, 32), hms(12, 6, 24)),
            ("开发详细设计 + builder check", hms(12, 6, 24), hms(12, 10, 58)),
            ("writing-plans 写实施计划", hms(12, 10, 58), hms(12, 11, 29)),
            ("开发执行 executing-plans + 复审", hms(12, 11, 29), hms(12, 17, 0)),
            ("交付前复查/push/打包FTP (13:11-13:16)", hms(13, 11, 20), hms(13, 16, 35)),
        ],
    ),
    "skill-judge可选 (d23ace48)": (
        "C--Study-shared-skills", "d23ace48-3874-464b-b8c9-9630bb7131fd",
        [
            ("需求环节 grilling/skill-judge 方案反复 + 追加 wayfinder 单问需求", hms(14, 48, 0), hms(15, 22, 32)),
            ("开发详细设计 + builder check (含15:30-15:52离开22m)", hms(15, 22, 32), hms(15, 52, 2)),
            ("writing-plans 写实施计划", hms(15, 52, 2), hms(15, 55, 32)),
            ("开发执行 executing-plans + review-package卡点 + 终审", hms(15, 55, 32), hms(16, 10, 44)),
            ("打包FTP与更新插件", hms(16, 10, 44), hms(16, 12, 55)),
        ],
    ),
}

# 加载所有会话
loaded = {}
for label, (proj, sid, segs) in SESSIONS.items():
    loaded[label] = (load_session(proj, sid), segs)

# 按流程大类归并（跨5个会话求和）
CATEGORY_MAP = [
    ("入口/需求讨论问答 (wayfinder/grilling 等, 只问缺项、两轮状态核对)", ["需求环节", "需求/接口方案讨论"]),
    ("需求两份文档整理 + 需求阶段 domain-modeling / skill-judge", ["需求两份文档", "需求两份需求文档"]),
]
# 更直接按精细名称归类
BUCKETS = collections.OrderedDict([
    ("1. 需求环节-问答核对 (grilling/非功能缺项/反复确认方案)", []),
    ("2. 需求环节-写 requirements/nfr 两份文档 + 需求 domain-modeling / skill-judge", []),
    ("3. 阶段1/2 架构与高层设计（含不适用秒批与适用全流程）", []),
    ("4. 开发详细设计 (brainstorming+detailed-design+domain-modeling+builder check)", []),
    ("5. writing-plans 写实施计划与计划确认", []),
    ("6. 开发执行 (subagent-driven / executing-plans + 代码评审 + finishing-branch)", []),
    ("7. 测评设计 test-case-design（六份文档写改 + 独立复查子代理）", []),
    ("8. 测评落成与跑测 /skill-upper", []),
    ("9. 交付/打包FTP", []),
])


def classify(name):
    if name.startswith("需求环节") and "问答" not in name and "写" not in name:
        # 忽略式丢弃 10:38:54-10:54:17 里包含需求讨论+两份文档；拆不开统一归问答+需求环节合并？先按规则细分
        pass
    if "测评设计" in name:
        return BUCKETS["7. 测评设计 test-case-design（六份文档写改 + 独立复查子代理）"]
    if "测评落成" in name:
        return BUCKETS["8. 测评落成与跑测 /skill-upper"]
    if "writing-plans" in name:
        return BUCKETS["5. writing-plans 写实施计划与计划确认"]
    if "开发执行" in name:
        return BUCKETS["6. 开发执行 (subagent-driven / executing-plans + 代码评审 + finishing-branch)"]
    if "阶段1架构+阶段2高层" in name or name.startswith("阶段1架构设计") or name.startswith("阶段2高层设计"):
        return BUCKETS["3. 阶段1/2 架构与高层设计（含不适用秒批与适用全流程）"]
    if "开发详细设计" in name:
        return BUCKETS["4. 开发详细设计 (brainstorming+detailed-design+domain-modeling+builder check)"]
    if "打包" in name or name.startswith("提交与打包"):
        return BUCKETS["9. 交付/打包FTP"]
    if "两份文档" in name and "需求环节" not in name:
        return BUCKETS["2. 需求环节-写 requirements/nfr 两份文档 + 需求 domain-modeling / skill-judge"]
    # 其余需求环节（含 76c97803 的 10:38:54-10:54:17）归第1类，但 76c97803 那段也含写文档，单独标注
    return BUCKETS["1. 需求环节-问答核对 (grilling/非功能缺项/反复确认方案)"]


for label, (sess, segs) in loaded.items():
    print("=" * 110)
    print(label)
    for name, a, b in segs:
        m, s, idl, lv = seg_stat(sess, a, b)
        tot = m + s + idl
        cat = classify(name)
        cat.append((label, name, m, s, idl, lv))
        wait = m + s
        print(f"  [{fmt(a)}~{fmt(b)}] {name[:40]:40s} | 现场 {dur_s(tot):>7} | 等模型/子代理 {dur_s(wait):>7} (主{m/60:.1f}m+子{s/60:.1f}m) | 停着等人 {dur_s(idl):>6} | 离开 {dur_s(lv)}")

print("\n" + "=" * 110)
print("按流程环节跨会话汇总（5 个会话，单位：分钟；离开>10min 不计入现场）")
print("=" * 110)
tot_w = tot_m = tot_s = tot_i = 0.0
for cat, items in BUCKETS.items():
    m = sum(x[2] for x in items)
    s = sum(x[3] for x in items)
    i = sum(x[4] for x in items)
    lv = sum(x[5] for x in items)
    tot_m += m; tot_s += s; tot_i += i; tot_w += m + s
    print(f"{cat:58s} | 现场 {((m+s+i)/60):6.1f}m | 等模型合计 {((m+s)/60):6.1f}m (主 {m/60:5.1f}m + 等子 {s/60:5.1f}m) | 停着等人 {i/60:5.1f}m | 离开 {lv/60:.1f}m")
print(f"{'合计':58s} | 现场 {(tot_m+tot_s+tot_i)/60:6.1f}m | 等模型合计 {tot_w/60:6.1f}m (主 {tot_m/60:5.1f}m + 等子 {tot_s/60:5.1f}m) | 停着等人 {tot_i/60:5.1f}m")

# 单独统计各类子代理的「自身运行时长」与出现次数（跨 5 个会话）
print("\n" + "=" * 110)
print("流程内子代理角色统计（跨 5 个会话，按 description 归类）")
print("=" * 110)
role_groups = collections.defaultdict(list)


def classify_agent(desc, prompt):
    d = desc
    if "builder check" in d.lower():
        return "builder check 技术检查子代理"
    if d.startswith("Implement Task") or "实现 Task" in d:
        return "SDD 实现子代理 (Implement Task)"
    if d.startswith("Review Task") or "Re-review" in d or "Review plan branch" in d:
        return "SDD 单任务评审/复审子代理 (Review/Re-review)"
    if "Final whole-branch" in d or "Final review fix" in d or "Scoped re-review" in d or "整体复核" in d or "整批复审" in d or "最终整体代码评审" in d:
        return "执行收尾整体评审与修复波子代理"
    if "独立复查" in d:
        return "测评设计文档独立复查子代理"
    if d.startswith("落成") or "测评用例并跑测" in d:
        return "skill-upper 测评落成子代理"
    return "其它"


for label, (sess, segs) in loaded.items():
    proj = SESSIONS[label][0]
    sid = SESSIONS[label][1]
    # 找主会话 description 与子代理文件起止
    f = f"{BASE}/{proj}/{sid}.jsonl"
    descs = []  # (ms, tool_use_id, desc)
    with open(f, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"Agent"' not in line and '"Task"' not in line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get("type") != "assistant" or o.get("isSidechain") or not o.get("timestamp"):
                continue
            ms = pms(o["timestamp"])
            if ms < DAY:
                continue
            for x in (o.get("message") or {}).get("content") or []:
                if isinstance(x, dict) and x.get("type") == "tool_use" and x.get("name") in ("Agent", "Task"):
                    inp = x.get("input") or {}
                    descs.append((ms, x.get("id"), str(inp.get("description") or ""), str(inp.get("prompt") or "")[:300]))

    # 子代理文件的任务 prompt 匹配或按时间配对
    sub_files = sorted(glob.glob(os.path.join(f"{BASE}/{proj}/{sid}/subagents", "*.jsonl")))
    # 用每个子代理文件首行任务文本与主代理 Agent input prompt 匹配（前 40 字）
    file_info = []
    for sf in sub_files:
        t0 = t1 = None
        ptxt = ""
        with open(sf, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"timestamp"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                if not o.get("timestamp"):
                    continue
                ms = pms(o["timestamp"])
                if ms < DAY:
                    continue
                if t0 is None:
                    t0 = ms
                    if o.get("type") == "user":
                        c = (o.get("message") or {}).get("content")
                        ptxt = c if isinstance(c, str) else "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                t1 = ms
        if t0 and t1:
            file_info.append((t0, t1, " ".join(ptxt.split())[:80], sf))

    for ms, tid, desc, pr in descs:
        # 找最贴近且在 15s 内启动的子代理文件
        key = " ".join(pr.split())[:40]
        cand = [x for x in file_info if abs(x[0] - ms) < 15000]
        span_s = 0
        if cand:
            best = min(cand, key=lambda x: abs(x[0] - ms))
            span_s = (best[1] - best[0]) / 1000.0
        else:
            # 后台子代理的 Agent 调用本身很快返回，用文件区间；已在 cand 里，一般都能找到
            span_s = 0
        role = classify_agent(desc, pr)
        role_groups[role].append((label, fmt(ms), desc[:35], span_s))

for role, items in sorted(role_groups.items(), key=lambda kv: -sum(x[3] for x in kv[1])):
    tot = sum(x[3] for x in items)
    print(f"{role:36s} | 次数 {len(items):2d} | 子代理自身墙钟合计 {dur_s(tot):>8} (约 {tot/60:.1f}m) | 单次平均 {dur_s(tot/max(1,len(items))):>6} | 单次最长 {dur_s(max(x[3] for x in items)) if items else '-'}")
