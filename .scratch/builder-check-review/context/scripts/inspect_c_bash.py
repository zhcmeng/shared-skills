import json
import glob

base = r"C:/Users/Administrator/.claude/projects/C--Study-work"
targets = {
    "dbae223b-5835-469f-b820-5867421a5fef": "空表-测评复查",
    "76c97803-b7a6-4373-863c-37e736c109ee": "忽略-测评复查",
    "3b1b6721-6989-4deb-bf56-12367aaaaf6f": "名单-测评复查",
}
for sid, label in targets.items():
    for sf in glob.glob(f"{base}/{sid}/subagents/*.jsonl"):
        with open(sf, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        head = "".join(lines[:12])
        if "独立复查" not in head:
            continue
        bash_list = []
        write_list = []
        for line in lines:
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get("type") != "assistant":
                continue
            for x in (o.get("message") or {}).get("content") or []:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    inp = x.get("input") or {}
                    if x.get("name") == "Bash":
                        bash_list.append(str(inp.get("command", "")).replace("\n", " ")[:130])
                    elif x.get("name") in ("Write", "Edit"):
                        content = str(inp.get("content") or inp.get("new_string") or "")
                        write_list.append((x.get("name"), str(inp.get("file_path"))[-40:], len(content)))
        print(f"=== {label} (Write/Edit 次数={len(write_list)}) ===")
        for w in write_list[:8]:
            print("  W/E:", w)
        print(f"  Bash 共 {len(bash_list)} 条，示例:")
        for b in bash_list[:16]:
            print("   $", b)
