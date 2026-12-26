"""全量导出今天（2026-12-26 本地 UTC+8）coding-workflow、三类评审与相关会话的统计与证据到两个 map 的 context/。

所有统计直接由 ~/.claude/projects 下的原始 jsonl 计算，输出：
- raw-stats.json（完整结构化指标，含每个子代理完整 prompt、Read 文件列表、Bash 命令摘要）
- stats-report.md（完整人读统计报告，含所有明细表）
- prompts-and-rules.md（规则原文摘录与各类实际派发 prompt 全文）
"""
import json
import glob
import os
import shutil
import datetime
import collections
import statistics
import subprocess

TZ = datetime.timezone(datetime.timedelta(hours=8))
DAY_START = datetime.datetime(2026, 12, 26, 0, 0, 0, tzinfo=TZ)
DAY = DAY_START.timestamp() * 1000
PROJ_ROOT = r"C:/Users/Administrator/.claude/projects"
CURRENT_SID = "f546d95e"  # 本次分析会话自身，排除

MAP_DIRS = [
    r"C:/Study/shared-skills/.scratch/builder-check-review/context",
    r"C:/Study/shared-skills/.scratch/test-design-review/context",
]


def pms(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000


def fmt(ms):
    if ms is None:
        return "-"
    return datetime.datetime.fromtimestamp(ms / 1000, TZ).strftime("%H:%M:%S")


def dur_s(sec):
    sec = round(sec or 0)
    return f"{sec // 60}m{sec % 60:02d}s" if sec >= 60 else f"{sec}s"


def merge_iv(ivs, gap_ms=0):
    ivs = sorted([list(x) for x in ivs])
    if not ivs:
        return []
    out = [list(ivs[0])]
    for a, b in ivs[1:]:
        if a <= out[-1][1] + gap_ms:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def parse_file(f, is_sub=False):
    """解析单个 jsonl 文件中今天的记录，返回 api 区间、工具区间、usage 指标、文本与工具调用信息。"""
    api_reqs = {}
    tool_starts = {}
    tool_iv = []
    tool_results_for_agent = {}  # tool_use_id -> result_ms
    non_agent_tool_iv = []
    ask_user_iv = []
    human_events = []  # (ms, kind, text)
    turn_durs = []  # (start, end, dur_s, bg)
    skills = []
    dispatches = []  # (ms, tool_use_id, name, desc, prompt_full, model_param, subagent_type)
    disp_ids = set()
    first_user_full = ""
    api_records = {}  # requestRef -> dict(end_ms, out_tok, think_tok, cache_tok, in_tok, model)
    models = set()
    efforts = collections.Counter()
    per_turn_efforts = collections.Counter()
    tool_counts = collections.Counter()
    bash_cmds = []  # (ms, cmd_full)
    read_files = []
    tool_result_chars = 0
    write_ops = []  # (ms, name, file_path, content_len)
    last_assistant_text = ""
    compact_ts = []
    interrupt_ts = []
    min_ms = None
    max_ms = None

    with open(f, encoding="utf-8", errors="replace") as fh:
        for line in fh:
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
            if min_ms is None:
                min_ms = ms
            max_ms = ms

            t = o.get("type")
            if t == "api-request":
                qsrc = str(o.get("querySource") or "")
                api_reqs[o.get("id")] = (ms, qsrc)
                continue
            if t == "system":
                st = o.get("subtype")
                if st == "turn_duration":
                    d = (o.get("durationMs") or 0) / 1000.0
                    turn_durs.append((ms - d * 1000, ms, d, o.get("pendingBackgroundAgentCount") or 0))
                elif st == "local_command":
                    # 用户触发的斜杠命令记录（如 /diagnosing-superpowers）记在 commandRun
                    cr = o.get("commandRun") or {}
                    if cr.get("command") not in (None, "clear"):
                        human_events.append((ms, "slash", f"/{cr.get('command')} {str(cr.get('args') or '')[:60]}"))
                continue
            if t == "attachment":
                att = o.get("attachment") or {}
                if att.get("type") == "queued_command":
                    pr = str(att.get("prompt") or "").strip()
                    if pr:
                        human_events.append((ms, "queued", pr))
                continue
            if t == "queue-operation":
                continue

            if t == "user":
                c = (o.get("message") or {}).get("content")
                tids = []
                if isinstance(c, list):
                    for x in c:
                        if isinstance(x, dict) and x.get("type") == "tool_result":
                            tids.append(x.get("tool_use_id"))
                            cc = x.get("content")
                            if isinstance(cc, str):
                                tool_result_chars += len(cc)
                            elif isinstance(cc, list):
                                tool_result_chars += sum(len(y.get("text", "")) for y in cc if isinstance(y, dict))
                if tids:
                    for tid in tids:
                        tool_results_for_agent[tid] = ms
                        if tid in tool_starts:
                            s0, nm, bf = tool_starts.pop(tid)
                            if nm in ("Agent", "Task"):
                                pass  # Agent 区间由子代理自身文件覆盖
                            elif nm == "AskUserQuestion":
                                ask_user_iv.append((s0, ms))
                            else:
                                non_agent_tool_iv.append((s0, ms))
                    # 若同条消息含用户文本插话
                    if isinstance(c, list):
                        texts = [x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text"]
                        j = "".join(texts).strip()
                        if j and not o.get("isMeta") and not j.startswith("<"):
                            human_events.append((ms, "prompt", j))
                    continue

                if o.get("isSidechain") and not is_sub:
                    continue
                txt = c if isinstance(c, str) else ""
                if not txt and isinstance(c, list):
                    txt = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                st = txt.strip()
                if not first_user_full and st:
                    first_user_full = txt
                if st.startswith("[Request interrupted"):
                    interrupt_ts.append(ms)
                    human_events.append((ms, "interrupt", st[:80]))
                elif st.startswith("This session is being continued from"):
                    compact_ts.append(ms)
                elif st.startswith("<task-notification>") or st.startswith("<system-reminder>"):
                    pass
                elif st and not st.startswith("<") and not o.get("isMeta"):
                    human_events.append((ms, "prompt", st))

            elif t == "assistant":
                m = o.get("message") or {}
                if m.get("model"):
                    models.add(m.get("model"))
                if o.get("effort"):
                    efforts[str(o.get("effort"))] += 1
                if o.get("perTurnEffort"):
                    per_turn_efforts[str(o.get("perTurnEffort"))] += 1
                rr = o.get("requestRef")
                u = m.get("usage") or {}
                if rr:
                    th = (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0
                    prev = api_records.get(rr)
                    rec = {
                        "end_ms": max(ms, prev["end_ms"]) if prev else ms,
                        "out_tok": max(u.get("output_tokens") or 0, prev["out_tok"] if prev else 0),
                        "think_tok": max(th, prev["think_tok"] if prev else 0),
                        "cache_tok": max(u.get("cache_read_input_tokens") or 0, prev["cache_tok"] if prev else 0),
                        "in_tok": u.get("input_tokens") or 0,
                        "model": m.get("model"),
                    }
                    api_records[rr] = rec
                c = m.get("content") or []
                if isinstance(c, list):
                    for x in c:
                        if not isinstance(x, dict):
                            continue
                        if x.get("type") == "tool_use":
                            tid = x.get("id")
                            nm = x.get("name")
                            inp = x.get("input") or {}
                            tool_counts[nm] += 1
                            bf = ""
                            if nm == "Bash":
                                cmd = str(inp.get("command", ""))
                                bash_cmds.append((ms, cmd))
                                bf = cmd[:140]
                            elif nm in ("Agent", "Task"):
                                desc = str(inp.get("description") or "")
                                pr = str(inp.get("prompt") or "")
                                dispatches.append((ms, tid, nm, desc, pr, inp.get("model"), inp.get("subagent_type")))
                                disp_ids.add(tid)
                                bf = desc[:100]
                            elif nm == "Skill":
                                bf = str(inp.get("skill") or "")
                                skills.append((ms, bf))
                            elif nm == "Read":
                                fp = str(inp.get("file_path") or "")
                                read_files.append(fp)
                                bf = fp
                            elif nm in ("Write", "Edit"):
                                fp = str(inp.get("file_path") or "")
                                clen = len(str(inp.get("content") or inp.get("new_string") or ""))
                                write_ops.append((ms, nm, fp, clen))
                                bf = fp
                            else:
                                bf = str(inp.get("description") or inp.get("pattern") or "")[:100]
                            tool_starts[tid] = (ms, nm, bf)
                        elif x.get("type") == "text" and x.get("text"):
                            last_assistant_text = x["text"]

    api_iv = []
    api_list = []
    for rid, (s0, qsrc) in api_reqs.items():
        r = api_records.get(rid)
        e = max(s0, r["end_ms"]) if r else s0
        api_iv.append((s0, e))
        api_list.append({
            "start_ms": s0, "end_ms": e, "dur_s": (e - s0) / 1000.0,
            "out_tok": r["out_tok"] if r else 0, "think_tok": r["think_tok"] if r else 0,
            "cache_tok": r["cache_tok"] if r else 0, "query_source": qsrc,
        })
    human_events.sort(key=lambda x: x[0])
    return {
        "min_ms": min_ms, "max_ms": max_ms,
        "api_iv": api_iv, "api_list": api_list,
        "non_agent_tool_iv": non_agent_tool_iv, "ask_user_iv": ask_user_iv,
        "all_tool_iv": non_agent_tool_iv + [(a, b) for a, b, d, _ in []],
        "human_events": human_events, "turn_durs": turn_durs,
        "skills": skills, "dispatches": dispatches,
        "models": sorted(models), "efforts": efforts.most_common(5), "per_turn_efforts": per_turn_efforts.most_common(5),
        "tool_counts": dict(tool_counts.most_common()), "n_tools": sum(tool_counts.values()),
        "bash_cmds": bash_cmds, "read_files": read_files, "tool_result_chars": tool_result_chars,
        "write_ops": write_ops, "last_assistant_text": last_assistant_text,
        "first_user_full": first_user_full, "compact_ts": compact_ts, "interrupt_ts": interrupt_ts,
    }


# ---------- 收集今天有活动的主会话 ----------
today_mains = []
for proj in ["C--Study-work", "C--Study-shared-skills", "C--investment"]:
    for f in sorted(glob.glob(f"{PROJ_ROOT}/{proj}/*.jsonl")):
        sid = os.path.splitext(os.path.basename(f))[0]
        if sid.startswith(CURRENT_SID):
            continue
        with open(f, encoding="utf-8", errors="replace") as fh:
            has_today = False
            for line in fh:
                if "2026-12-26T" in line:
                    has_today = True
                    break
                if "2026-12-25T16" in line or "2026-12-25T17" in line or "2026-12-25T18" in line or "2026-12-25T19" in line or "2026-12-25T2" in line:
                    has_today = True
                    break
        if has_today:
            today_mains.append((proj, sid, f))

# 收集全部子代理并准确匹配 dispatch（用完整 prompt 归一化相等 + 消费一次原则）
all_subagents = []
session_data = {}
titles = {}

for proj, sid, f in today_mains:
    m = parse_file(f, is_sub=False)
    # 标题
    title = ""
    with open(f, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"ai-title"' in line or '"ai-title' in line:
                try:
                    o = json.loads(line)
                    title = o.get("aiTitle") or title
                except Exception:
                    pass
    titles[sid] = title

    sdir = os.path.join(os.path.dirname(f), sid, "subagents")
    subs = []
    used_dids = set()
    if os.path.isdir(sdir):
        for sf in sorted(glob.glob(os.path.join(sdir, "*.jsonl"))):
            sp = parse_file(sf, is_sub=True)
            if sp["min_ms"] is None:
                continue
            # 匹配主会话 dispatch：完整 prompt 去首尾空白后相等
            match_tid = None
            pr_norm = " ".join(sp["first_user_full"].split())
            for ms, tid, nm, desc, pr, dmodel, stype in m["dispatches"]:
                if tid in used_dids:
                    continue
                if " ".join(pr.split()) == pr_norm and pr_norm:
                    match_tid = (ms, tid, desc, pr, dmodel, stype)
                    break
            if match_tid is None:
                # 用前 300 字（含具体路径）且未被占用
                for ms, tid, nm, desc, pr, dmodel, stype in m["dispatches"]:
                    if tid in used_dids:
                        continue
                    if pr and pr_norm[:300] and pr_norm[:300] in " ".join(pr.split())[:len(pr_norm[:300]) + 20]:
                        match_tid = (ms, tid, desc, pr, dmodel, stype)
                        break
            d_ms, d_tid, desc, dprompt, dmodel, stype = match_tid if match_tid else (None, None, "(未匹配到派发)", "", None, None)
            if d_tid:
                used_dids.add(d_tid)
            # 子代理自身忙碌区间：api 区间 + 所有工具区间（子代理的 Agent 嵌套派发也算其工具期）
            sub_tool_iv = []
            # 重新从工具调用起止合并 busy：用 api_iv 与非 agent 工具 + 派发子工具的区间近似（直接 api_iv + non_agent_tool_iv）
            busy_iv = merge_iv(sp["api_iv"] + sp["non_agent_tool_iv"], gap_ms=2000)
            api_durs = [x["dur_s"] for x in sp["api_list"]]
            total_out = sum(x["out_tok"] for x in sp["api_list"])
            total_think = sum(x["think_tok"] for x in sp["api_list"])
            caches = [x["cache_tok"] for x in sp["api_list"] if x["cache_tok"] > 0]
            span_s = (sp["max_ms"] - sp["min_ms"]) / 1000.0
            item = {
                "file": sf, "parent_sid": sid, "parent_proj": proj,
                "dispatch_ms": d_ms, "desc": desc, "prompt_full": sp["first_user_full"],
                "dispatch_model_param": dmodel, "subagent_type": stype,
                "models": sp["models"], "efforts": sp["efforts"], "per_turn_efforts": sp["per_turn_efforts"],
                "start_ms": sp["min_ms"], "end_ms": sp["max_ms"], "span_s": round(span_s, 3),
                "busy_s": round(sum(b - a for a, b in busy_iv) / 1000.0, 3),
                "api_count": len(sp["api_list"]), "api_sum_s": round(sum(api_durs), 3),
                "api_share_pct": round((sum(api_durs) / span_s * 100) if span_s else 0, 1),
                "api_med_s": round(statistics.median(api_durs), 2) if api_durs else 0,
                "api_max_s": round(max(api_durs), 2) if api_durs else 0,
                "out_tok": total_out, "think_tok": total_think, "text_tok_est": total_out - total_think,
                "think_share_pct": round(total_think / total_out * 100, 1) if total_out else 0,
                "tok_per_s": round(total_out / sum(api_durs), 1) if sum(api_durs) else 0,
                "cache_med": int(statistics.median(caches)) if caches else 0,
                "cache_max": max(caches) if caches else 0,
                "n_tools": sp["n_tools"], "tool_counts": sp["tool_counts"],
                "read_count": sp["tool_counts"].get("Read", 0), "bash_count": sp["tool_counts"].get("Bash", 0),
                "read_files_unique": sorted(set(sp["read_files"])), "n_read_files_unique": len(set(sp["read_files"])),
                "tool_result_kb": round(sp["tool_result_chars"] / 1024, 1),
                "write_ops": [{"ms": w[0], "tool": w[1], "path": w[2], "chars": w[3]} for w in sp["write_ops"]],
                "last_text_chars": len(sp["last_assistant_text"]),
                "last_text_head": sp["last_assistant_text"][:300],
                "prompt_chars": len(sp["first_user_full"]),
                "bash_cmds_sample": [{"ms": b[0], "cmd_head": b[1][:200]} for b in sp["bash_cmds"][:60]],
            }
            subs.append(item)
            all_subagents.append(item)

    # 主会话 busy（api + 非 agent 工具）
    main_busy_iv = merge_iv(m["api_iv"] + m["non_agent_tool_iv"], gap_ms=1500)
    sub_busy_all = []
    for x in subs:
        # 用子代理 busy 区间重建（此处直接用子代理首尾间非长间隙区间）
        sub_file_data = parse_file(x["file"], is_sub=True)
        sub_busy_all.extend(sub_file_data["api_iv"] + sub_file_data["non_agent_tool_iv"])
    sub_busy_m = merge_iv(sub_busy_all, gap_ms=1500)
    session_data[sid] = {
        "proj": proj, "file": f, "title": title,
        "main_busy": main_busy_iv, "sub_busy": sub_busy_m,
        "m_data": m, "sub_items": subs,
    }


# 三桶区间统计函数（互斥，含离开）
def bucket_stats(main_iv, sub_iv, human_pts, a=None, b=None):
    mm = main_iv if a is None else [(max(x, a), min(y, b)) for x, y in main_iv if y > a and x < b]
    sm = sub_iv if a is None else [(max(x, a), min(y, b)) for x, y in sub_iv if y > a and x < b]
    hp = human_pts if a is None else [p for p in human_pts if a <= p <= b]
    all_end = max([y for x, y in mm + sm] + hp) if (mm or sm or hp) else (b or 0)
    all_start = min([x for x, y in mm + sm] + hp) if (mm or sm or hp) else (a or 0)
    lo = a if a is not None else all_start
    hi = b if b is not None else all_end
    pts = sorted({t for iv in (mm + sm) for t in iv if lo <= t <= hi} | {p for p in hp if lo <= p <= hi} | {lo, hi})
    m_s = s_s = i_s = l_s = 0.0
    for x, y in zip(pts, pts[1:]):
        if y - x <= 0:
            continue
        mid = (x + y) / 2
        if any(p <= mid <= q for p, q in mm):
            m_s += (y - x) / 1000.0
        elif any(p <= mid <= q for p, q in sm):
            s_s += (y - x) / 1000.0
        else:
            if y - x > 10 * 60 * 1000:
                l_s += (y - x) / 1000.0
            else:
                i_s += (y - x) / 1000.0
    return {
        "main_s": round(m_s, 1), "sub_only_s": round(s_s, 1), "idle_s": round(i_s, 1),
        "leave_s": round(l_s, 1), "present_s": round(m_s + s_s + i_s, 1), "wait_s": round(m_s + s_s, 1),
    }


# 每个主会话今天概览
main_overviews = []
all_main_iv_g = []
all_sub_iv_g = []
all_h_g = []
for sid, sd in session_data.items():
    m = sd["m_data"]
    hp = [ms for ms, k, _ in m["human_events"]]
    st = bucket_stats(sd["main_busy"], sd["sub_busy"], hp)
    m_apis = m["api_list"]
    in_tok = sum(x.get("in_tok", 0) for x in m_apis)
    out_tok = sum(x["out_tok"] for x in m_apis)
    all_main_iv_g.extend(sd["main_busy"])
    all_sub_iv_g.extend(sd["sub_busy"])
    all_h_g.extend(hp)
    if st["present_s"] < 5 and not sd["sub_items"]:
        continue  # 排除几秒的 fork 闪断空壳（仍在 raw 里单列说明）
    main_overviews.append({
        "sid": sid, "title": sd["title"] or "(无标题)", "proj": sd["proj"],
        "start": fmt(m["min_ms"]), "end": fmt(m["max_ms"]),
        "buckets": st,
        "n_subagents": len(sd["sub_items"]),
        "n_human_events": sum(1 for _, k, _ in m["human_events"] if k in ("prompt", "queued")),
        "n_interrupts": len(m["interrupt_ts"]),
        "compact_n_time_only_not_cause": len(m["compact_ts"]),
        "main_api_count": len(m_apis),
        "main_out_tok": out_tok,
        "sub_out_tok": sum(x["out_tok"] for x in sd["sub_items"]),
        "skills": [{"time": fmt(ms), "skill": sk} for ms, sk in m["skills"]],
    })
main_overviews.sort(key=lambda x: x["start"])

g_union_main = merge_iv(all_main_iv_g, gap_ms=1500)
g_union_sub = merge_iv(all_sub_iv_g, gap_ms=1500)
global_buckets = bucket_stats(g_union_main, g_union_sub, all_h_g)


# coding-workflow 5 会话阶段切分
def hms(h, m, s=0):
    return datetime.datetime(2026, 12, 26, h, m, s, tzinfo=TZ).timestamp() * 1000


WF_SEGMENTS = [
    ("忽略式丢弃 (76c97803)", "76c97803", [
        ("需求问答讨论 (grilling/domain-modeling)", hms(10, 38, 54), hms(10, 48, 15), "需求问答核对"),
        ("需求两份文档 + domain-modeling + 转ready", hms(10, 48, 15), hms(10, 54, 17), "需求两份文档与建模"),
        ("阶段1架构+阶段2高层（判不适用，快速结论文档）", hms(10, 54, 17), hms(10, 54, 37), "阶段1/2架构与高层设计"),
        ("开发详细设计 (brainstorming+detailed-design+domain+builder check 两轮)", hms(10, 54, 37), hms(11, 9, 59), "开发详细设计"),
        ("writing-plans 写实施计划", hms(11, 9, 59), hms(11, 16, 49), "writing-plans写实施计划"),
        ("开发执行 subagent-driven-development", hms(11, 16, 49), hms(11, 45, 36), "开发执行"),
        ("测评设计 test-case-design 出测评方案+独立复查", hms(11, 45, 36), hms(12, 4, 52), "测评设计test-case-design"),
        ("测评落成与跑测 /skill-upper（派落成子代理）", hms(12, 4, 52), hms(12, 21, 11), "测评落成与跑测skill-upper"),
        ("交付/打包FTP", hms(13, 12, 48), hms(13, 16, 30), "交付与打包FTP"),
    ]),
    ("合法sheet名单 (3b1b6721)", "3b1b6721", [
        ("需求/接口方案讨论 (grilling 反复，含10m离开)", hms(13, 38, 53), hms(14, 9, 42), "需求问答核对"),
        ("需求两份文档 + domain-modeling", hms(14, 9, 42), hms(14, 11, 29), "需求两份文档与建模"),
        ("阶段1架构设计（含 builder check）", hms(14, 11, 29), hms(14, 16, 59), "阶段1/2架构与高层设计"),
        ("阶段2高层设计（含 builder check）", hms(14, 16, 59), hms(14, 23, 27), "阶段1/2架构与高层设计"),
        ("开发详细设计（含 builder check）", hms(14, 23, 27), hms(14, 28, 58), "开发详细设计"),
        ("writing-plans 写实施计划", hms(14, 28, 58), hms(14, 30, 8), "writing-plans写实施计划"),
        ("开发执行 executing-plans (Native TDD+评审+收尾)", hms(14, 30, 8), hms(14, 38, 59), "开发执行"),
        ("测评设计 test-case-design 出测评方案+独立复查", hms(14, 38, 59), hms(15, 7, 57), "测评设计test-case-design"),
        ("测评落成与跑测 /skill-upper（主线程直接跑）", hms(15, 7, 57), hms(15, 13, 30), "测评落成与跑测skill-upper"),
        ("交付/打包FTP", hms(15, 18, 29), hms(15, 22, 30), "交付与打包FTP"),
    ]),
    ("空表合并今日段 (dbae223b)", "dbae223b", [
        ("开发执行 executing-plans 续跑 + 整体复核 + finishing", hms(8, 59, 18), hms(9, 9, 23), "开发执行"),
        ("测评设计 test-case-design 出测评方案+独立复查", hms(9, 9, 23), hms(9, 30, 30), "测评设计test-case-design"),
        ("测评落成与跑测 /skill-upper（代码测评）", hms(9, 30, 30), hms(9, 41, 23), "测评落成与跑测skill-upper"),
        ("提交与打包FTP", hms(9, 41, 23), hms(9, 46, 50), "交付与打包FTP"),
    ]),
    ("skill-upper路由 (77131acf)", "77131acf", [
        ("需求环节 grilling+需求文档+skill-judge(后跳过)", hms(11, 57, 32), hms(12, 6, 24), "需求问答核对"),
        ("开发详细设计 + builder check", hms(12, 6, 24), hms(12, 10, 58), "开发详细设计"),
        ("writing-plans 写实施计划", hms(12, 10, 58), hms(12, 11, 29), "writing-plans写实施计划"),
        ("开发执行 executing-plans + 复审", hms(12, 11, 29), hms(12, 17, 0), "开发执行"),
        ("交付前复查/push/打包FTP", hms(13, 11, 20), hms(13, 16, 35), "交付与打包FTP"),
    ]),
    ("skill-judge可选 (d23ace48)", "d23ace48", [
        ("需求环节 grilling/skill-judge 方案反复+追加 wayfinder 单问", hms(14, 48, 0), hms(15, 22, 32), "需求问答核对"),
        ("开发详细设计 + builder check（含22m离开）", hms(15, 22, 32), hms(15, 52, 2), "开发详细设计"),
        ("writing-plans 写实施计划", hms(15, 52, 2), hms(15, 55, 32), "writing-plans写实施计划"),
        ("开发执行 executing-plans + review-package卡点 + 终审", hms(15, 55, 32), hms(16, 10, 44), "开发执行"),
        ("打包FTP与更新插件", hms(16, 10, 44), hms(16, 12, 55), "交付与打包FTP"),
    ]),
]

wf_seg_rows = []
wf_cat_agg = collections.OrderedDict()
for label, prefix, segs in WF_SEGMENTS:
    sid = next(s for s in session_data if s.startswith(prefix))
    sd = session_data[sid]
    hp = [ms for ms, k, _ in sd["m_data"]["human_events"] if k in ("prompt", "interrupt")]
    for name, a, b, cat in segs:
        st = bucket_stats(sd["main_busy"], sd["sub_busy"], hp, a, b)
        wf_seg_rows.append({"session_label": label, "sid": sid, "segment": name, "category": cat,
                            "start": fmt(a), "end": fmt(b), "start_ms": a, "end_ms": b, "buckets": st})
        agg = wf_cat_agg.setdefault(cat, {"main_s": 0.0, "sub_only_s": 0.0, "idle_s": 0.0, "leave_s": 0.0, "present_s": 0.0, "wait_s": 0.0})
        for k in agg:
            agg[k] += st[k]
for cat in wf_cat_agg:
    for k in wf_cat_agg[cat]:
        wf_cat_agg[cat][k] = round(wf_cat_agg[cat][k], 1)


# 角色汇总（干净分类，含修正后一一对应的子代理明细）
def role_of(a):
    d = a["desc"]
    dl = d.lower()
    if "builder check" in dl:
        return "builder check 技术检查"
    if "独立复查" in d:
        return "测评方案独立复查"
    if d.startswith("Review Task") or d.startswith("Re-review Task"):
        return "SDD 单任务评审/复审 (Review/Re-review Task)"
    if "Review plan branch" in d or "Final whole-branch" in d or "Final review fix" in d or "Scoped re-review" in d or "整体复核" in d or "整批复审" in d or "最终整体代码评审" in d:
        return "执行收尾整体评审与修复波"
    if d.startswith("Implement Task"):
        return "SDD 实现子代理 (Implement Task)"
    if d.startswith("落成"):
        return "skill-upper 落成子代理"
    if d.startswith("Analyst "):
        return "diagnosing-superpowers 分析子代理（非 coding-workflow 环节）"
    if "AI 每日新闻" in a["prompt_full"]:
        return "AI 每日新闻检索子代理（非本流程）"
    if "dummy_for_comparison" in d or "dummy_for_comparison" in a["prompt_full"]:
        return "dummy sheet 来源排查子代理（非本流程）"
    if "Phai-E1" in a["prompt_full"] or "范式智能" in a["prompt_full"]:
        return "Phai-E1 调研子代理（非本流程）"
    return "其它"


for a in all_subagents:
    a["role"] = role_of(a)

role_summary = collections.OrderedDict()
for role in sorted(set(a["role"] for a in all_subagents)):
    rows = [a for a in all_subagents if a["role"] == role]
    spans = [r["span_s"] for r in rows]
    role_summary[role] = {
        "count": len(rows), "span_sum_s": round(sum(spans), 1),
        "span_avg_s": round(statistics.mean(spans), 1), "span_min_s": round(min(spans), 1),
        "span_max_s": round(max(spans), 1),
    }


# 三类评审 + A2 收尾整体评审深度对比组
GROUP_DEFS = [
    ("A1_SDD单任务规格与质量评审", lambda a: a["desc"].startswith("Review Task") or a["desc"].startswith("Re-review Task")),
    ("A2_收尾整体代码评审", lambda a: role_of(a) == "执行收尾整体评审与修复波" and not a["desc"].startswith("Final review fix")),
    ("B_builder_check技术检查", lambda a: role_of(a) == "builder check 技术检查"),
    ("C_测评方案独立复查", lambda a: role_of(a) == "测评方案独立复查"),
]
review_groups = collections.OrderedDict()
for gname, fn in GROUP_DEFS:
    rows = [a for a in all_subagents if fn(a)]
    def avg(key):
        return round(statistics.mean(r[key] for r in rows), 2) if rows else 0
    models_cnt = collections.Counter(m for r in rows for m in r["models"])
    dmodel_cnt = collections.Counter(str(r["dispatch_model_param"]) for r in rows)
    review_groups[gname] = {
        "count": len(rows),
        "avg_span_s": avg("span_s"), "med_span_s": round(statistics.median(r["span_s"] for r in rows), 1) if rows else 0,
        "avg_api_sum_s": avg("api_sum_s"), "avg_api_share_pct": avg("api_share_pct"),
        "avg_api_count": avg("api_count"), "api_count_range": [min(r["api_count"] for r in rows), max(r["api_count"] for r in rows)] if rows else [0, 0],
        "avg_api_med_s": avg("api_med_s"), "avg_api_max_s": avg("api_max_s"),
        "avg_out_tok": avg("out_tok"), "avg_think_tok": avg("think_tok"), "avg_text_tok_est": avg("text_tok_est"),
        "avg_think_share_pct": avg("think_share_pct"), "avg_tok_per_s": avg("tok_per_s"),
        "avg_cache_med": avg("cache_med"), "avg_cache_max": avg("cache_max"),
        "avg_n_tools": avg("n_tools"),
        "avg_read": avg("read_count"), "avg_bash": avg("bash_count"),
        "avg_read_files_unique": avg("n_read_files_unique"),
        "avg_tool_result_kb": avg("tool_result_kb"), "avg_last_text_chars": avg("last_text_chars"),
        "avg_prompt_chars": avg("prompt_chars"),
        "models_count": dict(models_cnt), "dispatch_model_count": dict(dmodel_cnt),
        "items": rows,
    }


# git 今日提交
git_out = subprocess.check_output(
    ["git", "-C", "C:/Study/work", "log", "--all", "--since=2026-12-25 16:00:00 +0000",
     "--format=%h|%ad|%cd|%an|%s", "--date=iso-strict"],
    encoding="utf-8",
).strip().splitlines()

raw = {
    "meta": {
        "date_local": "2026-12-26", "timezone": "UTC+8",
        "generated_by": "export_all.py",
        "scope_note": "排除当前分析会话 f546d95e；耗时统计不含上下文压缩和 AskUserQuestion 弹窗等待因素；三桶口径中模型停着等人只算相邻活动间隔<=10min的部分，>10min 记为离开空档。",
        "pairing_note": "子代理文件与主会话 Agent 派发通过完整 prompt 文本匹配（消费一次），避免 prompt 前缀相同导致标签串行。",
        "reconciliation_note": "全量对账：54 个子代理 = coding-workflow 流程内 33 个（7 builder check + 3 独立复查 + 8 SDD 单任务评审 + 7 收尾整体评审/修复波 + 7 SDD 实现 + 1 skill-upper 落成）+ 非流程检索 14 个（新闻 10、dummy 3、Phai-E1 1）+ diagnosing-superpowers analyst 7 个。勘误：早期分析版因 prompt 前 60 字相同导致 description 串配，把 Review plan branch 误计入 SDD 单任务评审（当时报 9 个、平均 49s）；本文件按完整 prompt 一一对应修正为准确口径：SDD 单任务评审 8 个、平均 46.0s、API 5.6 次、输出 12,909 tok（thinking 10,865，82.4%）。builder check 组（7 个、平均 4m05s）与测评方案独立复查组（3 个、平均 7m53s）汇总数不变。",
    },
    "git_commits_today": git_out,
    "global_buckets_wallclock_dedup": global_buckets,
    "main_session_overviews": main_overviews,
    "workflow_stage_segments": wf_seg_rows,
    "workflow_category_agg": wf_cat_agg,
    "subagent_role_summary": role_summary,
    "all_subagents_flat": all_subagents,
    "review_groups": review_groups,
}


# ---------- 生成 Markdown 报告 ----------
L = []
w = L.append
w("# 2026-12-26 会话与评审统计完整报告")
w("")
w("本文件与 `raw-stats.json` 内容对应，由 `scripts/export_all.py` 直接从 `~/.claude/projects` 原始 jsonl 计算生成，可复现。")
w("")
w("## 0. 统计口径说明")
w("")
for k, v in raw["meta"].items():
    if k.endswith("_note"):
        w(f"- {v}")
w("- 时长单位：明细秒数或 `XmYs`；「等模型/子代理」= 主线程在跑（模型 API 生成 + 非 Agent 工具执行）+ 主窗口停着纯等子代理；三者区间重叠去重。")
w("")

w("## 1. 全天全局时间三桶（墙上时钟去重，多会话并行只算一次）")
w("")
b = global_buckets
w("| 状态 | 时长 | 秒数 | 占现场比例 |")
w("|---|---:|---:|---:|")
w(f"| 主线程跑模型/工具 | {dur_s(b['main_s'])} | {b['main_s']} | {b['main_s']/b['present_s']*100:.1f}% |")
w(f"| 纯等子代理（主窗口停着） | {dur_s(b['sub_only_s'])} | {b['sub_only_s']} | {b['sub_only_s']/b['present_s']*100:.1f}% |")
w(f"| **合计：等模型/子代理** | **{dur_s(b['wait_s'])}** | **{b['wait_s']}** | **{b['wait_s']/b['present_s']*100:.1f}%** |")
w(f"| 模型停着等人（<=10min 间隔） | {dur_s(b['idle_s'])} | {b['idle_s']} | {b['idle_s']/b['present_s']*100:.1f}% |")
w(f"| 现场合计 | {dur_s(b['present_s'])} | {b['present_s']} | 100% |")
w(f"| 离开空档（>10min 无活动） | {dur_s(b['leave_s'])} | {b['leave_s']} | — |")
w("")

w("## 2. 今天各主会话概览（排除几秒内闪断空壳会话）")
w("")
w("| sid | 标题 | 起止 | 等模型/子代理 | 其中主线程跑 | 其中纯等子代理 | 模型停着等人 | 离开 | 子代理数 | 人工/插话事件 | 打断 | 主输出 tok | 子输出 tok |")
w("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for o in main_overviews:
    bb = o["buckets"]
    w(f"| {o['sid'][:8]} | {o['title']} | {o['start']}~{o['end']} | {dur_s(bb['wait_s'])} | {dur_s(bb['main_s'])} | {dur_s(bb['sub_only_s'])} | {dur_s(bb['idle_s'])} | {dur_s(bb['leave_s'])} | {o['n_subagents']} | {o['n_human_events']} | {o['n_interrupts']} | {o['main_out_tok']:,} | {o['sub_out_tok']:,} |")
w("")

w("## 3. coding-workflow 五个会话按阶段三桶明细")
w("")
w("| 会话 | 阶段区间 | 起止 | 现场 | 等模型/子代理 | 主线程跑 | 纯等子代理 | 停着等人 | 离开 |")
w("|---|---|---|---:|---:|---:|---:|---:|---:|")
for r in wf_seg_rows:
    bb = r["buckets"]
    w(f"| {r['session_label']} | {r['segment']} | {r['start']}~{r['end']} | {dur_s(bb['present_s'])} | {dur_s(bb['wait_s'])} | {dur_s(bb['main_s'])} | {dur_s(bb['sub_only_s'])} | {dur_s(bb['idle_s'])} | {dur_s(bb['leave_s'])} |")
w("")
w("### 跨会话按流程环节汇总")
w("")
w("| 环节 | 现场秒 | 等模型/子代理秒 | 主线程秒 | 纯等子代理秒 | 停着等人秒 | 离开秒 |")
w("|---|---:|---:|---:|---:|---:|---:|")
for cat, a in wf_cat_agg.items():
    w(f"| {cat} | {a['present_s']:.0f} | {a['wait_s']:.0f} | {a['main_s']:.0f} | {a['sub_only_s']:.0f} | {a['idle_s']:.0f} | {a['leave_s']:.0f} |")
w("")

w("## 4. 子代理按角色汇总（含全部角色，含非流程的诊断子代理作对照）")
w("")
w("分类规则：先匹配 `builder check` 与 `独立复查`，再按 description 前缀 `Review Task` / `Re-review Task` 归为单任务评审，`Review plan branch` / `Final whole-branch` / `整体复核` / `整批复审` / `最终整体代码评审` 等归为收尾整体评审，依次避免重叠。")
w("")
w("| 角色 | 个数 | 自身墙钟合计 | 平均 | 最短 | 最长 |")
w("|---|---:|---:|---:|---:|---:|")
for role, s in sorted(role_summary.items(), key=lambda kv: -kv[1]["span_sum_s"]):
    w(f"| {role} | {s['count']} | {dur_s(s['span_sum_s'])} | {dur_s(s['span_avg_s'])} | {dur_s(s['span_min_s'])} | {dur_s(s['span_max_s'])} |")
w("")

w("## 5. 三类评审（附 A2 收尾整体评审参照）横向对比汇总")
w("")
w("| 指标 | " + " | ".join(review_groups.keys()) + " |")
w("|---|" + "---:|" * len(review_groups))
metrics_rows = [
    ("子代理个数", lambda g: str(g["count"])),
    ("平均墙钟时长", lambda g: dur_s(g["avg_span_s"]) + f"（{g['avg_span_s']:.0f}s）"),
    ("中位墙钟时长", lambda g: dur_s(g["med_span_s"])),
    ("API 生成累计时间占墙钟比例", lambda g: f"{g['avg_api_share_pct']:.1f}%"),
    ("平均 API 生成累计耗时", lambda g: dur_s(g["avg_api_sum_s"])),
    ("平均 API 请求次数", lambda g: f"{g['avg_api_count']:.1f}（范围 {g['api_count_range'][0]}~{g['api_count_range'][1]}）"),
    ("单次 API 耗时中位数（均值）", lambda g: f"{g['avg_api_med_s']:.1f}s"),
    ("单次 API 最大耗时（均值）", lambda g: f"{g['avg_api_max_s']:.1f}s"),
    ("平均总输出 token", lambda g: f"{g['avg_out_tok']:,.0f}"),
    ("平均 thinking token", lambda g: f"{g['avg_think_tok']:,.0f}"),
    ("平均非思考输出 token（估算）", lambda g: f"{g['avg_text_tok_est']:,.0f}"),
    ("thinking 占比", lambda g: f"{g['avg_think_share_pct']:.1f}%"),
    ("生成速率（输出 tok/s，组均值平均）", lambda g: f"{g['avg_tok_per_s']:.0f}"),
    ("上下文缓存中位数（均值）", lambda g: f"{g['avg_cache_med']:,.0f}"),
    ("上下文缓存峰值（均值）", lambda g: f"{g['avg_cache_max']:,.0f}"),
    ("平均工具调用总数", lambda g: f"{g['avg_n_tools']:.1f}"),
    ("平均 Read 次数 / 平均 Bash 次数", lambda g: f"{g['avg_read']:.1f} / {g['avg_bash']:.1f}"),
    ("平均去重 Read 文件数", lambda g: f"{g['avg_read_files_unique']:.1f}"),
    ("平均工具返回内容总量", lambda g: f"{g['avg_tool_result_kb']:.0f} KB"),
    ("最终回复平均字符数", lambda g: f"{g['avg_last_text_chars']:.0f}"),
    ("任务 prompt 平均字符数", lambda g: f"{g['avg_prompt_chars']:.0f}"),
    ("实际模型分布", lambda g: str(g["models_count"])),
    ("派发 model 参数分布", lambda g: str(g["dispatch_model_count"])),
]
for label, fn in metrics_rows:
    w(f"| {label} | " + " | ".join(fn(g) for g in review_groups.values()) + " |")
w("")

for gname, g in review_groups.items():
    w(f"### {gname} 逐个子代理明细（共 {g['count']} 个，已按起止时间排序并一一对应真实 description）")
    w("")
    w("| 起止时间 | 时长 | API 次数 / 生成耗时 | 单次 API 中位/最大 | 工具数 (Read/Bash) | 输出 tok (thinking, 占比) | cache 中位/峰值 | 工具返回 | 末条回复字数 | Write 次数 | description（真实对应） |")
    w("|---|---:|---|---|---|---|---|---|---:|---:|---|")
    for it in sorted(g["items"], key=lambda x: x["start_ms"]):
        w(f"| {fmt(it['start_ms'])}~{fmt(it['end_ms'])} | {dur_s(it['span_s'])} | {it['api_count']} / {dur_s(it['api_sum_s'])} | {it['api_med_s']:.1f}s / {it['api_max_s']:.0f}s | {it['n_tools']} ({it['read_count']}/{it['bash_count']}) | {it['out_tok']:,} ({it['think_tok']:,}, {it['think_share_pct']:.0f}%) | {it['cache_med']//1000}k / {it['cache_max']//1000}k | {it['tool_result_kb']:.0f}KB | {it['last_text_chars']} | {len(it['write_ops'])} | {it['desc']} |")
    w("")

w("## 6. 今天 git 提交列表（`C:/Study/work` 全分支，33 条）")
w("")
w("```text")
for line in git_out:
    w(line)
w("```")
w("")

stats_md = "\n".join(L) + "\n"


# ---------- prompt 与规则证据文件 ----------
def read_lines(path, a=None, b=None):
    with open(path, encoding="utf-8") as fh:
        ls = fh.readlines()
    if a is not None and b is not None:
        return "".join(ls[a - 1:b])
    return "".join(ls)


B_SKILL = r"C:/Users/Administrator/.claude/plugins/cache/superpowers-dev/superpowers/7.1.0/skills/brainstorming"
CW_SRC = r"C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md"
CW_1465 = r"C:/Users/Administrator/.claude/plugins/cache/shared-skills/shared-skills/1.46.5/skills/coding-workflow/SKILL.md"
CW_1467 = r"C:/Users/Administrator/.claude/plugins/cache/shared-skills/shared-skills/1.46.7/skills/coding-workflow/SKILL.md"
TC_SRC = r"C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md"

P = []
p = P.append
p("# 规则原文与实测派发 prompt 证据合集")
p("")
p("本文件收录两个 map 相关的规则原文摘录（带文件路径与行号）和今天实际派发给子代理的完整 prompt（不截断）。供后续会话核对，不必重新打开大体积 transcript。")
p("")
p("## A. builder check / 技术检查规则原文")
p("")
p(f"### A1. 第三方原版模板：`{B_SKILL}/builder-check-prompt.md`（全文）")
p("")
p("```markdown")
p(read_lines(f"{B_SKILL}/builder-check-prompt.md").strip())
p("```")
p("")
p(f"### A2. `brainstorming/SKILL.md` 第 270–299 行（builder check 发起与三堆分拣规则）")
p("")
p("```markdown")
p(read_lines(f"{B_SKILL}/SKILL.md", 270, 299).strip())
p("```")
p("")
p(f"### A3. `coding-workflow` 源文件 `{CW_SRC}`（当前源仓库版）技术检查相关条款")
p("")
with open(CW_SRC, encoding="utf-8") as fh:
    cw_src_lines = fh.readlines()
for i, l in enumerate(cw_src_lines, 1):
    if "技术检查" in l and len(l) > 80:
        p(f"- 第 {i} 行：`{l.strip()}`")
p("")
p(f"### A4. 今天实际跑的 `coding-workflow` 1.46.5 `{CW_1465}` 技术检查与测评条款")
p("")
p("```markdown")
p(read_lines(CW_1465, 150, 156).strip())
p("")
p(read_lines(CW_1465, 174, 192).strip())
p("```")
p("")
p("### A5. `shared-skills` 仓库内 builder check 落点与直接评测资产清单（2026-12-26 检索，排除 `runs/` 产物目录）")
p("")
p("仓库根 `CLAUDE.md` 规定「每门技能自包含」——四门技能自己的 `SKILL.md` 各自写了把判据交给 builder check 的要求：")
p("")
p("- `plugin/skills/coding-workflow/SKILL.md`（共 10 处命中）：第 59、67、73 行流程图节点；第 165 行「技术检查」通用规则（派子代理、四门判据作额外输入、修完逐条重问意见）；第 167 行「不适用」规则（不派 builder check、拿不准判适用）；第 187–188 行开发阶段必须完整 Written Design 并 builder check（不适用小改动例外）；第 194 行实现中发现设计缺陷改设计后「重新检查（builder check）」。")
p("- `plugin/skills/architecture-design/SKILL.md`（6 处命中）：第 26 行下一步（经 builder check 与用户批准、Status 到 frozen）；第 36 行「完整架构设计」入口明写「判据整条交给 builder check（见下）」；第 39 行专门段「把 references/criteria.md 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是『能不能照着做』，这 14 条补上『是否符合架构判据』」。另有第 37 行「只取问题清单（设计类决策票）」入口（不跑 builder check）。")
p("- `plugin/skills/high-level-design/SKILL.md`（6 处命中）：结构与 architecture-design 相同——第 26、36、39 行（14 条高层判据整条交 builder check）。")
p("- `plugin/skills/detailed-design/SKILL.md`（7 处命中）：第 26、36 行 + 第 39 行专门段「把 references/criteria.md 的 15 条整条交给 builder check……一并给出判据要核对的文档的路径——architecture-design.md、high-level-design.md、nonfunctional-requirements.md、requirements.md，builder check 只读它们核对，不修改它们」。另有第 37 行「只取问题清单」入口。")
p("")
p("`evals/` 下直接引用 `builder check` 的非 `runs/` 资产（改规则可能牵动现有测试项与判据）：")
p("")
p("```text")
p("""evals/architecture-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml（专门测「把判据交给 builder check」，6 处提及）
evals/architecture-design/eval.yaml 及 evals/architecture-design/test-case-design/ 下 4 份测评方案文档（测试模型规格说明 9 处、测试用例规格说明 9 处等）
evals/high-level-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml（6 处提及）及对应 eval.yaml 与 test-case-design/ 4 份文档
evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml（专门测「把完整判据交给 builder check」，6 处提及）、tp05-01-TC-10-provide_material_without_writing.yaml 及对应 eval.yaml 与 test-case-design/ 4 份文档
evals/coding-workflow-rules/cases/ 下 7 条用例：tp01-01-TC-1-main_flow_full.yaml、tp04-01-TC-23-architecture_applicable_approved.yaml、tp04-02-TC-24-high_level_applicable_approved.yaml、tp04-03-TC-11-architecture_not_applicable.yaml、tp04-04-TC-12-high_level_not_applicable.yaml、tp05-01-TC-25-development_normal_flow.yaml、tp05-03-TC-18-design_defect_during_implementation.yaml，以及对应 test-case-design/ 测评方案文档""")
p("```")
p("")

p("## B. 测评方案独立复查规则原文")
p("")
p(f"来源：`{TC_SRC}`")
p("")
p("### B1. 第 57 行（第 6 步自检表第 6 行）")
p("")
p("```markdown")
p(read_lines(TC_SRC, 57, 57).strip())
p("```")
p("")
p("### B2. 第 111–127 行（第 6 步自检独立子代理段落 + 第 7 步终检）")
p("")
p("```markdown")
p(read_lines(TC_SRC, 111, 127).strip())
p("```")
p("")
p("### B3. 本仓库 `GLOSSARY.md` 相关术语口径（`C:/Study/shared-skills/GLOSSARY.md`）")
p("")
p("- **测评方案**：六份通用测试设计文档（测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据）的合称；避免叫「六份设计文档」「六份产出」。")
p("- **测试覆盖项**（TCOV）、**测试用例**（TC）、**测试规程**（TP）、**测试数据项**（DATA）、**测试环境项**（ENV）、**判据**、**判官**、**被测**、**测试项**、**测试设计**（出测评方案的工作）均按 `GLOSSARY.md` 既有释义使用。")
p("")

p("## C. 今天实测派发给子代理的完整 prompt（每类全部实例去重保留不同版本，不截断）")
p("")
for gname, g in review_groups.items():
    p(f"### {gname}（共 {g['count']} 个实例）")
    p("")
    # 按长度和文件去重保留全部不同 prompt（太长时全部保留不同版本）
    seen = set()
    idx = 0
    for it in sorted(g["items"], key=lambda x: x["start_ms"]):
        txt = it["prompt_full"]
        if txt in seen:
            continue
        seen.add(txt)
        idx += 1
        p(f"#### 样本 {idx}：{it['desc']}（{fmt(it['start_ms'])}，时长 {dur_s(it['span_s'])}，{it['prompt_chars']} 字符）")
        p("")
        p("```text")
        p(txt)
        p("```")
        p("")

prompts_md = "\n".join(P) + "\n"

# ---------- 写入两个 map 的 context/ ----------
for md in MAP_DIRS:
    os.makedirs(os.path.join(md, "scripts"), exist_ok=True)
    with open(os.path.join(md, "raw-stats.json"), "w", encoding="utf-8") as fh:
        json.dump(raw, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(md, "stats-report.md"), "w", encoding="utf-8") as fh:
        fh.write(stats_md)
    with open(os.path.join(md, "prompts-and-rules.md"), "w", encoding="utf-8") as fh:
        fh.write(prompts_md)
    # 复制计算脚本，供复现
    src_dir = r"C:/Study/work/.tmp/coding-workflow-wait"
    for sfn in ["by_stage.py", "compare_reviewers.py", "inspect_c_bash.py"]:
        sp = os.path.join(src_dir, sfn)
        if os.path.isfile(sp):
            shutil.copy2(sp, os.path.join(md, "scripts", sfn))
    shutil.copy2(__file__, os.path.join(md, "scripts", "export_all.py"))

print("导出完成")
print("子代理总数（含非流程角色）:", len(all_subagents))
for gname, g in review_groups.items():
    print(f"  {gname}: {g['count']} 个，平均跨度 {g['avg_span_s']:.1f}s，平均 thinking {g['avg_think_tok']:,.0f}")
print("各 map context 文件大小:")
for md in MAP_DIRS:
    for fn in sorted(os.listdir(md)):
        fp = os.path.join(md, fn)
        if os.path.isfile(fp):
            print(f"  {fp} ({os.path.getsize(fp):,} bytes)")
