"""把 builder check 子代理的「首轮」与「SendMessage 复检轮」拆开统计并保存每轮完整回复。

背景：2026-12-26 的 builder check 子代理中，部分被主模型在首轮完成后通过 SendMessage 唤醒复检 1~2 次。
早期 export_all.py 按子代理整个 jsonl 汇总 api/out/think，导致 token 与 API 轮数是各轮之和，
而 last_text_chars 只取了最后一次复检的短回复，二者口径错位。
本脚本把「首轮」与「以 The coordinator sent a message 开头的 SendMessage 轮」分开计算；
子代理内部 Skill 工具注入的 user 消息（Base directory for this skill: ...）不另算一轮。

用法：python split_builder_rounds.py
输入：从本目录 ../raw-stats.json 读取 file 路径列表。
输出：本目录 ../builder-check-rounds.json
"""
import datetime
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_JSON = HERE.parent / "raw-stats.json"
OUT_JSON = HERE.parent / "builder-check-rounds.json"


def parse_ms(ts):
    if not isinstance(ts, str) or "T" not in ts:
        return None
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() * 1000


def split_rounds(fpath):
    rounds = []
    cur = None
    for line in open(fpath, encoding="utf-8"):
        try:
            o = json.loads(line)
        except Exception:
            continue
        typ = o.get("type")
        ts = o.get("timestamp")
        ms = parse_ms(ts)
        if typ == "user":
            cont = (o.get("message") or {}).get("content")
            is_toolres = isinstance(cont, list) and any(
                isinstance(x, dict) and x.get("type") == "tool_result" for x in cont
            )
            if isinstance(cont, str):
                txt = cont
            elif isinstance(cont, list):
                txt = "\n".join(
                    x.get("text", "") for x in cont
                    if isinstance(x, dict) and x.get("type") == "text"
                )
            else:
                txt = ""
            is_coord = txt.startswith("The coordinator sent a message")
            is_first = cur is None and not is_toolres and bool(txt.strip())
            if is_first or is_coord:
                if cur:
                    rounds.append(cur)
                cur = {"start": ms, "end": ms, "prompt": txt, "reqs": {}, "tools": 0, "texts": []}
            continue
        if cur is None:
            continue
        if ms is not None:
            cur["end"] = ms
        if typ == "assistant":
            msg = o.get("message") or {}
            u = msg.get("usage") or {}
            rref = o.get("requestRef") or msg.get("id") or str(ms)
            if rref not in cur["reqs"]:
                cur["reqs"][rref] = (
                    u.get("output_tokens") or 0,
                    (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0,
                )
            cont = msg.get("content")
            if isinstance(cont, list):
                txts = [
                    c.get("text", "") for c in cont
                    if isinstance(c, dict) and c.get("type") == "text" and c.get("text")
                ]
                if txts:
                    cur["texts"].append(("\n".join(txts), ms))
                cur["tools"] += sum(
                    1 for c in cont if isinstance(c, dict) and c.get("type") == "tool_use"
                )
    if cur:
        rounds.append(cur)

    out = []
    for r in rounds:
        r["api"] = len(r["reqs"])
        r["out"] = sum(v[0] for v in r["reqs"].values())
        r["think"] = sum(v[1] for v in r["reqs"].values())
        r["last_text"] = r["texts"][-1][0] if r["texts"] else ""
        r["last_chars"] = len(r["last_text"])
        r["last_ms"] = max([r["end"]] + [m for _, m in r["texts"] if m])
        r["dur_s"] = round((r["last_ms"] - r["start"]) / 1000, 1)
        for k in ("reqs", "texts"):
            r.pop(k, None)
        out.append(r)
    return out


def avg(xs):
    return round(sum(xs) / len(xs), 1) if xs else 0


def main():
    d = json.loads(RAW_JSON.read_text(encoding="utf-8"))
    bs = [s for s in d["all_subagents_flat"] if s.get("role") == "builder check 技术检查"]
    bs.sort(key=lambda x: x["start_ms"])
    agents = []
    for s in bs:
        rounds = split_rounds(s["file"])
        first = rounds[0]
        agents.append({
            "desc": s["desc"],
            "file": s["file"],
            "start_ms": s["start_ms"],
            "models": s.get("models"),
            "dispatch_model_param": s.get("dispatch_model_param"),
            "agent_file_span_s_all_rounds_combined": s["span_s"],
            "n_rounds": len(rounds),
            "rounds": rounds,
            "first_round": first,
            "followup_rounds": rounds[1:],
        })

    r1 = [a["first_round"] for a in agents]
    follows = [r for a in agents for r in a["followup_rounds"]]
    summary = {
        "builder_agent_count": len(agents),
        "agents_with_sendmessage_rerun": sum(1 for a in agents if a["n_rounds"] > 1),
        "round1_avg_dur_s": avg([r["dur_s"] for r in r1]),
        "round1_dur_list_s": [r["dur_s"] for r in r1],
        "round1_avg_api": avg([r["api"] for r in r1]),
        "round1_avg_tools": avg([r["tools"] for r in r1]),
        "round1_avg_out_tok": avg([r["out"] for r in r1]),
        "round1_avg_think_tok": avg([r["think"] for r in r1]),
        "round1_avg_last_chars": avg([r["last_chars"] for r in r1]),
        "round1_last_chars_list": [r["last_chars"] for r in r1],
        "followup_round_count": len(follows),
        "followup_avg_dur_s": avg([r["dur_s"] for r in follows]),
        "followup_dur_list_s": [r["dur_s"] for r in follows],
        "followup_avg_out_tok": avg([r["out"] for r in follows]),
        "followup_avg_last_chars": avg([r["last_chars"] for r in follows]),
    }
    notes = [
        "口径说明（2026-12-26 补充分轮核对）：",
        "1. 早期 stats-report.md 与 raw-stats.json 中 B 组（builder check）汇总的 out_tok/think_tok/api_count/n_tools 是整个子代理 jsonl 全部轮次（首轮 + 后续 SendMessage 复检轮）的累加；span_s 是子代理文件首末时间戳跨度（含轮间主模型改文档时间）；而 last_text_chars 只是最后一轮复检回复的字数。两者直接对比会得出『生成 5.6 万只回 830 字』的错位结论。",
        "2. A1（SDD 单任务评审）与 C（测评方案独立复查）全部是单轮子代理（无 coordinator 复检消息），不受此口径问题影响。",
        "3. 真实分轮口径：7 个首轮平均墙钟 220.4s（3m40s），平均输出 53,923 token（thinking 49,591，约 92%），首轮报告平均 1,903.4 字（最短 431、最长 3,832）；232 字与 264 字均为复检确认回复。4 个 builder 子代理共发生 5 轮 SendMessage 复检（复检模型侧平均 16.4s，复检之间还夹着主模型读报告、思考与 Edit 文档的耗时）。",
        "4. 12:07:54 那次（阶段 3 设计 builder check）首轮内部调用了 Skill 工具加载 detailed-design，技能正文以 user 角色注入（开头 Base directory for this skill），不是新复检轮，已合并算回首轮（合计 126.2s）。",
    ]
    payload = {"notes": notes, "summary": summary, "agents": agents}
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("wrote:", OUT_JSON, OUT_JSON.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
