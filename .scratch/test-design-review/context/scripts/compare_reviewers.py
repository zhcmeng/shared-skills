"""对比三类评审子代理：SDD 复审、builder check、测评设计独立复查，定位耗时差异原因。"""
import json
import glob
import os
import datetime
import collections
import statistics

TZ = datetime.timezone(datetime.timedelta(hours=8))
DAY = datetime.datetime(2026, 12, 26, tzinfo=TZ).timestamp() * 1000
BASE = r"C:/Users/Administrator/.claude/projects"


def pms(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000


def dur_s(sec):
    sec = round(sec)
    return f"{sec // 60}m{sec % 60:02d}s" if sec >= 60 else f"{sec}s"


SESSIONS = [
    ("C--Study-work", "dbae223b-5835-469f-b820-5867421a5fef"),
    ("C--Study-work", "76c97803-b7a6-4373-863c-37e736c109ee"),
    ("C--Study-work", "3b1b6721-6989-4deb-bf56-12367aaaaf6f"),
    ("C--Study-shared-skills", "77131acf-2b04-4141-ba94-a812ceaa9a06"),
    ("C--Study-shared-skills", "d23ace48-3874-464b-b8c9-9630bb7131fd"),
]


def classify(desc):
    d = desc
    if d.startswith("Review Task") or d.startswith("Re-review"):
        return "A1_SDD单任务规格与质量评审"
    if "整体复核" in d or "Review plan branch" in d or "整批复审" in d or "最终整体代码评审" in d or "Final whole-branch" in d:
        return "A2_收尾整体评审"
    if "builder check" in d.lower():
        return "B_builder_check技术检查"
    if "独立复查" in d:
        return "C_测评设计文档独立复查"
    return "Z_其它"


agents = []
for proj, sid in SESSIONS:
    f = f"{BASE}/{proj}/{sid}.jsonl"
    dispatches = {}  # tool_use_id -> (ms, desc, prompt)
    with open(f, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"tool_use"' not in line:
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
                    dispatches[x.get("id")] = (ms, str(inp.get("description") or ""), str(inp.get("prompt") or ""), inp.get("model"), inp.get("subagent_type"))

    # 子代理文件
    for sf in sorted(glob.glob(os.path.join(f"{BASE}/{proj}/{sid}/subagents", "*.jsonl"))):
        t0 = t1 = None
        first_user = ""
        api_reqs = {}
        req_end = {}
        api_out = {}
        api_think = {}
        api_cache = {}
        models = set()
        efforts = collections.Counter()
        speeds = set()
        tool_cnt = collections.Counter()
        bash_cmds = []
        read_files = []
        read_chars = 0
        result_chars = 0
        last_text_len = 0
        agent_tool_id = None
        parent_tool_use_id = None
        with open(sf, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"timestamp"' not in line:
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
                if t0 is None:
                    t0 = ms
                    # 找父会话里哪个 Agent 调用包含此首条 prompt
                    c = (o.get("message") or {}).get("content")
                    ptxt = c if isinstance(c, str) else "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                    first_user = ptxt
                t1 = ms
                ty = o.get("type")
                if ty == "api-request":
                    api_reqs[o.get("id")] = ms
                elif ty == "assistant":
                    m = o.get("message") or {}
                    models.add(m.get("model"))
                    if o.get("effort"):
                        efforts[str(o.get("effort"))] += 1
                    if m.get("speed"):
                        speeds.add(str(m.get("speed")))
                    rr = o.get("requestRef")
                    if rr:
                        req_end[rr] = max(req_end.get(rr, 0), ms)
                        u = m.get("usage") or {}
                        api_out[rr] = max(api_out.get(rr, 0), u.get("output_tokens") or 0)
                        th = (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0
                        api_think[rr] = max(api_think.get(rr, 0), th)
                        api_cache[rr] = max(api_cache.get(rr, 0), u.get("cache_read_input_tokens") or 0)
                    c = m.get("content") or []
                    if isinstance(c, list):
                        for x in c:
                            if not isinstance(x, dict):
                                continue
                            if x.get("type") == "tool_use":
                                nm = x.get("name")
                                tool_cnt[nm] += 1
                                inp = x.get("input") or {}
                                if nm == "Bash":
                                    bash_cmds.append((ms, str(inp.get("command", ""))[:140]))
                                elif nm == "Read":
                                    read_files.append(str(inp.get("file_path", "")))
                            elif x.get("type") == "text" and x.get("text"):
                                last_text_len = len(x["text"])
                elif ty == "user":
                    for x in (o.get("message") or {}).get("content") or []:
                        if isinstance(x, dict) and x.get("type") == "tool_result":
                            cc = x.get("content")
                            if isinstance(cc, str):
                                result_chars += len(cc)
                            elif isinstance(cc, list):
                                result_chars += sum(len(y.get("text", "")) for y in cc if isinstance(y, dict))
        # 匹配父 Agent 派发（用 prompt 前 60 字或时间最近）
        pr_clean = " ".join(first_user.split())[:60]
        match = None
        for tid, (dms, desc, dprompt, dmodel, stype) in dispatches.items():
            if " ".join(dprompt.split())[:60] == pr_clean:
                match = (dms, desc, dprompt, dmodel, stype, tid)
                break
        if not match:
            # fallback：找首条 prompt 包含 dprompt 前 40 字
            for tid, (dms, desc, dprompt, dmodel, stype) in dispatches.items():
                if dprompt and " ".join(dprompt.split())[:40] in " ".join(first_user.split()):
                    match = (dms, desc, dprompt, dmodel, stype, tid)
                    break
        desc = match[1] if match else "(未匹配)"
        cat = classify(desc)
        api_durs = []
        for rid, s0 in api_reqs.items():
            if rid in req_end:
                api_durs.append((req_end[rid] - s0) / 1000.0)
        api_sum_s = sum(api_durs)
        span_s = (t1 - t0) / 1000.0 if t0 and t1 else 0
        agents.append({
            "cat": cat, "sid": sid[:8], "desc": desc,
            "d_model_param": match[3] if match else None,
            "subagent_type": match[4] if match else None,
            "models": models, "speeds": speeds, "efforts": efforts.most_common(3),
            "span_s": span_s, "api_sum_s": api_sum_s, "n_api": len(api_durs),
            "api_med_s": statistics.median(api_durs) if api_durs else 0,
            "api_max_s": max(api_durs) if api_durs else 0,
            "out_tok": sum(api_out.values()), "think_tok": sum(api_think.values()),
            "cache_max": max(api_cache.values()) if api_cache else 0,
            "cache_med": statistics.median(api_cache.values()) if api_cache else 0,
            "n_tools": sum(tool_cnt.values()), "tools": dict(tool_cnt.most_common(6)),
            "read_files": read_files, "result_kb": result_chars / 1024,
            "last_text_len": last_text_len, "prompt_len": len(first_user),
            "first_user": first_user, "bash_cmds": bash_cmds,
            "file": sf,
        })

# 分组汇总
cats = ["A1_SDD单任务规格与质量评审", "A2_收尾整体评审", "B_builder_check技术检查", "C_测评设计文档独立复查"]
for cat in cats:
    rows = [a for a in agents if a["cat"] == cat]
    if not rows:
        continue
    print("=" * 110)
    print(f"{cat}  共 {len(rows)} 个")
    def avg(key): return statistics.mean(r[key] for r in rows)
    def med(key): return statistics.median(r[key] for r in rows)
    print(f"  平均墙钟跨度: {dur_s(avg('span_s'))} | 中位跨度: {dur_s(med('span_s'))} | 平均 API 生成累计耗时: {dur_s(avg('api_sum_s'))} ({avg('api_sum_s')/avg('span_s')*100:.0f}% 墙钟)")
    print(f"  平均 API 请求次数: {avg('n_api'):.1f} (范围 {min(r['n_api'] for r in rows)}~{max(r['n_api'] for r in rows)}) | 单次 API 耗时中位数: 平均 {avg('api_med_s'):.1f}s | 最大单次均值: {avg('api_max_s'):.1f}s")
    print(f"  平均总输出 token: {avg('out_tok'):,.0f} (其中 thinking {avg('think_tok'):,.0f}, 占 {avg('think_tok')/max(1,avg('out_tok'))*100:.0f}%) | 非思考正文约 {avg('out_tok')-avg('think_tok'):,.0f} tok")
    print(f"  平均工具调用次数: {avg('n_tools'):.1f} (范围 {min(r['n_tools'] for r in rows)}~{max(r['n_tools'] for r in rows)}) | 工具明细均值: { {k: round(statistics.mean(r['tools'].get(k,0) for r in rows),1) for k in ['Read','Grep','Glob','Bash','Write','Edit']} }")
    print(f"  平均 Read 次数: {statistics.mean(len(r['read_files']) for r in rows):.1f} 次 | 工具返回总字节均值: {avg('result_kb'):.0f} KB | 最终报告文本均值: {avg('last_text_len'):.0f} 字符")
    print(f"  平均任务 prompt 长度: {avg('prompt_len'):,.0f} 字符 | 末轮平均上下文缓存 token 中位数(单代理内中位数的均值): {avg('cache_med'):,.0f} (峰值均值 {avg('cache_max'):,.0f})")
    print("  模型 / 速度 / effort / 子代理类型 / 指定模型:")
    combos = collections.Counter((tuple(sorted(a["models"])), tuple(sorted(a["speeds"])), tuple(a["efforts"]), a["subagent_type"], a["d_model_param"]) for a in rows)
    for k, c in combos.items():
        print(f"    {c} 个: model={k[0]} speed={k[1]} effort={k[2]} type={k[3]} dispatch_model={k[4]}")

print("\n" + "=" * 110)
print("逐个子代理明细")
print("=" * 110)
for a in sorted(agents, key=lambda x: (x["cat"], x["span_s"])):
    if a["cat"] == "Z_其它":
        continue
    print(f"{a['cat'][:2]} sid={a['sid']} span={dur_s(a['span_s']):>7} api={a['n_api']:2d}次/{dur_s(a['api_sum_s']):>6}(中位{a['api_med_s']:.1f}s,最大{a['api_max_s']:.0f}s) tools={a['n_tools']:3d} Read={len(a['read_files']):2d} 输出={a['out_tok']:,}(思{a['think_tok']:,}) cache中位={a['cache_med']/1000:.0f}k 返回={a['result_kb']:.0f}KB 末文={a['last_text_len']}字 | {a['desc']}")

# 打印各类典型 prompt（第一代表，前 2500 字）以对比任务要求
print("\n" + "=" * 110)
print("代表性任务 prompt 原文摘录")
print("=" * 110)
for cat in cats:
    rows = [a for a in agents if a["cat"] == cat]
    if not rows:
        continue
    # 取 prompt_len 中位的一个
    rows_s = sorted(rows, key=lambda r: r["prompt_len"])
    mid = rows_s[len(rows_s) // 2]
    print(f"\n--- {cat} 代表: {mid['desc']} (prompt 长 {mid['prompt_len']} 字符) ---")
    txt = mid["first_user"]
    print(txt[:2600])
