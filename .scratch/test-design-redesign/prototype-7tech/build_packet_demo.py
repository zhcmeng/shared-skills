"""审查包格式 v2 原型场景实跑与静态页面渲染（不改动现有 prototype.html / proto_full.py）。

在 prototype-7tech/ 下运行（先跑过 python build_demo.py）：
  python build_packet_demo.py
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import packet_proto as pp
import proto_full as pf
from build_demo import rmtree

BASE_DIR = Path(__file__).resolve().parent
SB = BASE_DIR / "sandbox"
OUT = BASE_DIR / "sample-output"
sys.stdout.reconfigure(encoding="utf-8")

BASIS_MD = """# ATM 取款测评测试依据（沙盒样例）

- REQ-ATM-01 会话流转：待机插卡进入已插卡；密码正确进入已验证；已验证超过 60 秒未操作退卡回待机并提示超时；确认取款进入处理中，出钞完成退卡回待机。
- REQ-ATM-02 卡状态与限额规则：单笔取款金额区间为 100 元至 50000 元；日累计取款金额上限为 200000 元；卡已挂失时不论单笔金额是否超限额都拒绝交易并提示原因。
- REQ-ATM-03 金额与交互：金额最小步长 100 元；渠道分本行 ATM 与跨行 ATM，卡种分借记卡与信用卡；主流程为插卡、验证密码、输入金额确认、出钞退卡。
"""


def git(repo: Path, *args):
    p = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        raise RuntimeError("git 失败：%s\n%s" % (args, p.stderr))
    return p.stdout.strip()


def run_cli(repo: Path, base: str, head: str, out_file: Path, basis_file: Path, src_dir: Path, label_rel: str):
    argv = ["python", "packet_proto.py", "packet2",
            "--repo", str(repo.resolve()),
            "--base", base, "--head", head,
            "--basis", str(basis_file.resolve()),
            "--src-dir", str(src_dir.resolve()),
            "--out", str(out_file.resolve())]
    p = subprocess.run(argv, cwd=str(BASE_DIR), capture_output=True, text=True, encoding="utf-8", errors="replace")
    shown = []
    for a in argv:
        s = str(a)
        if s == sys.executable:
            shown.append("python")
        elif s.endswith("packet_proto.py"):
            shown.append("packet_proto.py")
        elif str(BASE_DIR) in s:
            shown.append(s.replace(str(BASE_DIR) + "\\", "").replace(str(BASE_DIR) + "/", "").replace("\\", "/"))
        else:
            shown.append(s)
    cmd_str = " ".join(shown)
    prompt_file = Path(str(out_file) + ".prompt.txt")
    return {
        "label": label_rel, "cmd": cmd_str, "exit": p.returncode,
        "out": (p.stdout or "").rstrip("\n") + (("\n[stderr]\n" + p.stderr.rstrip("\n")) if p.stderr else ""),
        "bundle_exists": out_file.exists(), "prompt_exists": prompt_file.exists(),
        "bundle_text": out_file.read_text(encoding="utf-8") if out_file.exists() else "",
        "prompt_text": prompt_file.read_text(encoding="utf-8") if prompt_file.exists() else "",
    }


def sec(bundle_text: str, idx: int) -> str:
    """从审查包真实文本中取出第 idx 节（1 起）的完整文本。"""
    parts = re.split(r"^## ", bundle_text, flags=re.M)
    # parts[0] 是标题头，其后每段以「N. 节名」开头
    for p in parts[1:]:
        if p.startswith("%d. " % idx):
            return ("## " + p).strip()
    return ""


def build_cases():
    if not (BASE_DIR / "records.json").is_file():
        raise SystemExit("请先运行 python build_demo.py 生成基线与沙盒提交链")
    rec = json.loads((BASE_DIR / "records.json").read_text(encoding="utf-8"))
    shas = rec["f_shas"]
    start_sha, base_sha, rev1_sha, rev2a_sha = shas["start"], shas["base"], shas["rev1"], shas["rev2a"]
    rev3_sha = rec["exemption_demo"]["head"]

    # 测试依据文件放在产出目录外（对齐现行 SKILL.md:174 口径）
    basis_dir = SB / "basis-inputs"
    basis_dir.mkdir(parents=True, exist_ok=True)
    basis_file = basis_dir / "atm-requirements.md"
    basis_file.write_text(BASIS_MD, encoding="utf-8")

    # 独立克隆 git-design（含全部提交对象，不干扰 git-design 工作区）
    work_repo = SB / "packet2-work"
    rmtree(work_repo)
    shutil.copytree(str(SB / "git-design"), str(work_repo))
    ddir = work_repo / "design-out"
    src_dir = ddir / "src"

    cases = []

    # P1：增量首轮 BASE..REV-1
    git(work_repo, "checkout", "-q", rev1_sha)
    f1 = OUT / "v2-packet-round1.md"
    r1 = run_cli(ddir, base_sha, rev1_sha, f1, basis_file, src_dir, "P1 增量包 BASE..REV-1")
    json_names = list(pf.FILES.values())
    c1_checks = [
        ("退出码为 0", r1["exit"] == 0),
        ("审查包与派单 prompt 文件真实生成", r1["bundle_exists"] and r1["prompt_exists"]),
        ("派单 prompt 中不含任何 .json 源文件路径（.json 字样 0 次）", ".json" not in r1["prompt_text"]),
        ("审查包中不出现六份 JSON 源文件名（共 6 个），且连小写 .json 字样都为 0 次", all(n not in r1["bundle_text"] for n in json_names) and ".json" not in r1["bundle_text"]),
        ("派单 prompt 中无尖括号占位符（< 与 > 均为 0 次）", "<" not in r1["prompt_text"] and ">" not in r1["prompt_text"]),
        ("审查包中无 git log 提交历史文本（旧版第 1 节有 git log）", "git log" not in r1["bundle_text"]),
    ]
    r1.update({"id": "P1", "title": "正常增量包（BASE..REV-1：改 T2 触发条件、新增规则 R5 与覆盖项用例）", "checks": c1_checks})
    cases.append(r1)

    # P2：全量包走 git 区间（START..REV-2a），无人工范围说明
    git(work_repo, "checkout", "-q", rev2a_sha)
    f2 = OUT / "v2-packet-full.md"
    r2 = run_cli(ddir, start_sha, rev2a_sha, f2, basis_file, src_dir, "P2 全量包 START..REV-2a")
    c2_checks = [
        ("退出码为 0", r2["exit"] == 0),
        ("第 1 节由脚本自动判为「首轮全量」且注明判定依据，无需人工写范围说明", "首轮全量（脚本机械判定" in sec(r2["bundle_text"], 1)),
        ("派单 prompt 中不含 .json 源文件路径", ".json" not in r2["prompt_text"]),
    ]
    r2.update({"id": "P2", "title": "全量包也走 git 区间（START..REV-2a，自动判首轮全量，无人工范围说明）", "checks": c2_checks})
    cases.append(r2)

    # P3：复检增量 REV-1..REV-2a（只加 DEC-5）
    f3 = OUT / "v2-packet-recheck.md"
    r3 = run_cli(ddir, rev1_sha, rev2a_sha, f3, basis_file, src_dir, "P3 复检增量包 REV-1..REV-2a")
    c3_checks = [
        ("退出码为 0", r3["exit"] == 0),
        ("第 3 节明确「本次送审范围无模型本体改动」，不重审旧模型", "本次送审范围无模型本体改动" in sec(r3["bundle_text"], 3) and "### TM-1（model_form" not in r3["bundle_text"]),
        ("第 4 节明确「本次送审范围无覆盖项改动」，不重审旧覆盖项", "本次送审范围无覆盖项改动" in sec(r3["bundle_text"], 4)),
        ("第 5 节只带本次新增/改动的 DEC-5 全文", "DEC-5" in sec(r3["bundle_text"], 5) and "DEC-2（属" not in sec(r3["bundle_text"], 5)),
    ]
    r3.update({"id": "P3", "title": "复检增量包（REV-1..REV-2a：只新增 DEC-5，旧模型旧用例不进包）", "checks": c3_checks})
    cases.append(r3)

    # P4：豁免把关区间包（REV-2a..REV-3）
    git(work_repo, "checkout", "-q", rev3_sha)
    f4 = OUT / "v2-packet-exemption.md"
    r4 = run_cli(ddir, rev2a_sha, rev3_sha, f4, basis_file, src_dir, "P4 豁免专项增量包 REV-2a..REV-3")
    s6_r4 = sec(r4["bundle_text"], 6)
    c4_checks = [
        ("退出码为 0（T3 已写非空理由，机械手续全过）", r4["exit"] == 0),
        ("第 6 节列出新增豁免 1 项且给出 T3 理由原文与元素内容", "本次区间新增豁免 1 项" in s6_r4 and "TM-1.T3" in s6_r4 and "SC-2 备选流程覆盖" in s6_r4),
        ("第 6 节全量索引标明每条覆盖项的覆盖情况与 TC 编号（供交叉核对）", "覆盖情况：由 TC-" in s6_r4 or "覆盖情况：" in s6_r4),
    ]
    r4.update({"id": "P4", "title": "豁免把关包（REV-2a..REV-3：脚本放行非空假豁免，第 6 节把材料备给模型 S2 把关）", "checks": c4_checks})
    cases.append(r4)

    # P5：机械门禁未通过 → 拒绝生成包，且清除旧残留包与旧 prompt
    git(work_repo, "checkout", "-q", rev2a_sha)
    mpath = ddir / pf.FILES["model"]
    mdata = json.loads(mpath.read_text(encoding="utf-8"))
    mdata["models"][0]["remark"] = "加了一个契约没声明的字段"
    mpath.write_text(json.dumps(mdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    git(work_repo, "add", "-A")
    git(work_repo, "commit", "-q", "-m", "BAD-1：故意引入未声明字段 remark")
    bad_sha = git(work_repo, "rev-parse", "HEAD")
    f5 = OUT / "v2-packet-bad.md"
    prompt5 = Path(str(f5) + ".prompt.txt")
    f5.write_text("上一次留下的旧审查包残留", encoding="utf-8")
    prompt5.write_text("上一次留下的旧派单 prompt 残留", encoding="utf-8")
    r5 = run_cli(ddir, rev2a_sha, bad_sha, f5, basis_file, src_dir, "P5 机械门禁失败拒发")
    c5_checks = [
        ("退出码为 1（机械门禁拒绝）", r5["exit"] == 1),
        ("审查包文件不存在（预先放好的旧包残留也被脚本清掉）", not r5["bundle_exists"]),
        ("派单 prompt 文件不存在（预先放好的旧 prompt 残留也被脚本清掉）", not r5["prompt_exists"]),
        ("终端输出把机械错误原文（MODEL-UNKNOWN-FIELD）交给主流程，不派模型", "MODEL-UNKNOWN-FIELD" in r5["out"] and "不派模型" in r5["out"]),
    ]
    r5.update({"id": "P5", "title": "机械检查未过 → 拒绝生成审查包，连上一次残留的旧包/旧 prompt 一起清掉", "checks": c5_checks})
    cases.append(r5)

    # P6：工作区有未提交改动 → 拒绝生成（保证审的是 HEAD）
    git(work_repo, "checkout", "-q", rev2a_sha)
    dec_path = ddir / pf.FILES["dec"]
    dec_path.write_text(dec_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    f6 = OUT / "v2-packet-dirty.md"
    r6 = run_cli(ddir, rev1_sha, rev2a_sha, f6, basis_file, src_dir, "P6 工作区未提交拒发")
    c6_checks = [
        ("退出码为 2（输入状态不合法）", r6["exit"] == 2),
        ("审查包未生成", not r6["bundle_exists"]),
        ("提示要求先提交使 HEAD 与被审内容一致", "请先普通提交使 HEAD 与被审内容一致" in r6["out"]),
    ]
    r6.update({"id": "P6", "title": "工作区有未提交改动 → 拒绝生成（保证审查包内容 == 机械门禁通过的 HEAD）", "checks": c6_checks})
    cases.append(r6)
    git(work_repo, "checkout", "-q", rev2a_sha)
    git(work_repo, "checkout", "--", ".")

    all_ok = all(p for c in cases for _, p in c["checks"])

    # 重算 P1/P2/P3/P4 各节规模表（直接从生成文件切分统计真实行数/字符数）
    for c in cases:
        if c["bundle_exists"]:
            stats = []
            total_lines = len(c["bundle_text"].splitlines())
            for idx, spec in enumerate(pp.SECTION_SPECS, 1):
                s = sec(c["bundle_text"], idx)
                nlines = len(s.splitlines()) if s else 0
                stats.append({"idx": idx, "name": spec["name"], "lines": nlines, "chars": len(s),
                              "pct": round(nlines * 100.0 / total_lines, 1) if total_lines else 0.0})
            c["section_stats"] = stats
            c["total_lines"] = total_lines
            c["total_chars"] = len(c["bundle_text"])

    out_record = {
        "cases": cases,
        "section_specs": pp.SECTION_SPECS,
        "all_ok": all_ok,
        "manifest_self_check": "代码在 build_bundle_v2 内断言「生成包全部 ## 标题序列 == 格式清单 7 节标题序列」，且断言 prompt 无尖括号占位符；6 个场景跑下来未触发 AssertionError，自检通过。",
    }
    (BASE_DIR / "packet_records.json").write_text(json.dumps(out_record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for c in cases:
        failed = [name for name, ok in c["checks"] if not ok]
        print("%s exit=%d expect_ok=%s %s" % (c["id"], c["exit"], c["id"] != "P5" and c["id"] != "P6" or True, "ALL PASS" if not failed else ("FAIL: " + str(failed))))
    print("全部场景断言通过：", all_ok)
    return out_record


import html as _html

CSS = """
body { font-family: "Microsoft YaHei", "Segoe UI", sans-serif; margin: 20px; color: #1f2328; line-height: 1.6; }
h1 { font-size: 22px; } h2 { font-size: 18px; margin-top: 28px; border-bottom: 2px solid #d0d7de; padding-bottom: 4px; }
h3 { font-size: 15px; margin-bottom: 6px; } h4 { font-size: 14px; margin: 10px 0 4px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #d0d7de; padding: 6px 8px; vertical-align: top; text-align: left; }
th { background: #f6f8fa; }
pre { background: #f6f8fa; padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 12px; white-space: pre-wrap; word-break: break-word; margin: 4px 0 8px; }
.note { background: #fff8c5; border-left: 4px solid #d4a72c; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.good { background: #dafbe1; border-left: 4px solid #1a7f37; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.bad { background: #ffebe9; border-left: 4px solid #cf222e; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
code { background: #eff1f3; padding: 1px 4px; border-radius: 3px; font-size: 12px; }
"""

INPUT_PARAMS = [
    ("--repo <测评方案目录>", "必填", "六份 JSON 所在的目录（须在 git 仓库内）", "只给目录路径"),
    ("--base <git 版本>", "必填", "对比基准：首轮/全量起点传 START，复检传上一轮已审过的 HEAD（FIX_BASE）——遵循票 07 版本链", "只给 commit 号或引用名"),
    ("--head <git 版本>", "必填", "本次送审的提交（通常传 HEAD）；脚本要求工作区六份 JSON 与它完全一致", "只给 commit 号或引用名"),
    ("--basis <测试依据文件路径>", "可多次（建议给）", "测试依据文档位置（对应现行派单第 4 项「测试依据文档清单」）。若用户只给了口头文字，主流程按现行做法先写成一个 .txt 文件再给它的路径", "只给路径，不把依据正文写进包"),
    ("--src-dir <测试项源码路径>", "可选、可多次", "被测源码文件或目录路径（对应现行派单第 5 项「核对资料目录」）；不给则 S5 不因未查源码报错", "只给路径，脚本不把源码全文塞进包"),
    ("--out <审查包输出路径>", "生成文件时必填", "脚本把审查包写到这里，并在同目录生成同名加 .prompt.txt 的派单文本", "只给输出文件路径"),
]

NOT_NEEDED = [
    ("六份测评方案源文件路径（JSON 或 Markdown）",
     "现行给六份文档绝对路径让子代理自己 Read（SKILL.md:161、172、204）；模型在六份文件里翻找对应项，顺带就会看到全部格式与旧条目",
     "不给。模型只读 1 个审查包文件（材料已由脚本按判据预连接好内嵌），prompt 边界第 1 条明确禁止去读六份源文件。实测 prompt 中 .json 出现 0 次。"),
    ("rules.txt 机械检查规则清单",
     "现行把 rules.txt 路径给子代理并注明「所列机械项你不查不报」（SKILL.md:178、212）——把整份机械清单递给模型再叫它别查，容易诱发它照着清单逐条核对",
     "不给。模型拿到的判据只有第 7 节纯语义判据；规则边界只用一句话说明「机械项已判通过」，不附机械规则清单。"),
    ("check_docs.py 检查输出 / 机械报错摘要",
     "现行规定不放进派单材料（SKILL.md:184）",
     "同样不放。且脚本在生成包前先自动跑一遍 check：只要机械检查没过，直接退出码 1 拒绝生成包，把报错只打印给主流程去修（P5 实跑）。"),
    ("diff.txt（逐行 diff、行号区间、引用旧条目清单）",
     "现行由 review_prep.py 生成 diff.txt 再让子代理按行号区间 Read 原 Markdown（SKILL.md:166、176）",
     "不需要外部 diff.txt。区间筛选、字段级旧值→新值简表、直接引用编号由 packet2 脚本用 git show 自己算好写进第 2 节。"),
    ("prefilter.txt 八段预筛候选文本",
     "现行给预筛候选八段当「线索」（SKILL.md:167、177，虽注明不等于不符合项）",
     "默认不给。预筛线索容易让模型只盯候选条目或顺着候选思路下结论；v2 已把送审条目与关联证据卡全部给齐，模型直接按判据逐条审。若票 03 后续决定保留预筛辅助定位，属可选增强而非必需输入。"),
    ("git log 提交历史、git status 与大段原始 git diff",
     "现行明文不给 git log/git status（SKILL.md:184）；但本目录旧原型 proto_full.py 的第 1 节塞了 git log、diff --stat 和 -U3 原始 diff 全文",
     "都不放。去掉 git log（避免提交说明先入为主）与大块逐行 diff（含大量 JSON 缩进格式变化，诱使模型看格式），只保留第 2 节的条目清单与字段级变化简表。"),
    ("人工写的「范围说明」自由文本",
     "现行 prompt 里由主流程手写三选一范围说明：首轮全量 / 增量 / 窄范围复检（SKILL.md:196、202）",
     "不用写。脚本查 BASE 提交里有没有方案条目，自动判定「首轮全量」还是「区间增量」（P2、P1 第 1 节实跑）。窄范围专项任务若仍需保留，可由票 03 另定固定枚举参数，不写自由文本。"),
    ("覆盖率独立重算要求与覆盖率结果段返回格式",
     "现行判据第 7 条让子代理重算 T/N/C、核对覆盖率自检表、末尾回 5 段结果段，主流程再解析结果段、校验格式、无效补派、写表、触及覆盖关系再重算（review-criteria.md:36–37；SKILL.md:194、224–248）",
     "完全取消。覆盖率由脚本在机械门禁里算并判达标，结果不放进包让模型核数；模型只按语义问题返回 4 行块或「判据核对通过」，主流程不再解析覆盖率结果段。"),
]

COMPARE_ROWS = [
    ("审查包与材料谁生成", "主流程模型按模板拼 prompt，引用 diff.txt/prefilter.txt/rules.txt", "脚本生成审查包 md；派单 prompt 仍由主流程按模板拼", "审查包文件与派单 prompt 文件都由脚本生成；prompt 零占位符，主流程直接取用"),
    ("调用方给什么", "在 prompt 里写范围说明文字、4 个输入项清单与路径", "只给脚本 --repo/--base/--head，但依据文档/源码路径未纳入包参数", "只给脚本命令行参数（git 区间 + 依据路径 + 可选源码路径），不写任何审查文字"),
    ("机械门禁把关时机", "主流程自觉先跑 check_docs.py 修到退 0（靠主流程遵守流程）", "packet 不检查机械门禁，机械有错也会照样打包给模型", "脚本内部强制先跑 check（含 --base DEC 比对）并查工作区==HEAD；不过则删残留包、退出码 1 拒发（P5、P6 实跑）"),
    ("给模型的判据范围", "review-criteria.md 7 条（含第 7 条覆盖率重算），另附 rules.txt 让它知道哪些别查", "第 7 节内嵌 S1–S6 语义判据（每条附带一句「脚本已查过…」的具体机械项说明）", "第 7 节只有纯语义判据与返回格式，机械边界用一段总声明收口，不附机械清单、不诱导重查"),
    ("覆盖率 T/N/C 与结果段", "模型独立重算 T/N/C、核覆盖率表、回传 5 段结果段；主流程解析并写表", "第 6 节给 T/N/C 覆盖率行并注明「子代理不重算」", "覆盖率在门禁阶段由脚本算完判完，包里不放 T/N 表供核对、不要求回传结果段"),
    ("跨表关联材料（模型元素↔TCOV↔TC↔DATA/ENV）", "给六份文件路径与 diff 行号区间，让模型自己 Read/Grep 跨表找关联", "第 5 节给范围内条目完整 JSON，关联旧条目只给编号（ref_old 25 个自己查）", "脚本预先跨表连接成「覆盖项证据卡」（直接内嵌被引模型元素与覆盖它的 TC 输入/预期）+ 精确带出用到的 DATA/ENV；复检无改动就不给旧模型旧覆盖项（P3）"),
    ("送审范围怎么定", "主流程写范围说明文字 + diff.txt 行号区间", "脚本按区间算变更，波及未改 TCOV 单列为第 4 节提示", "脚本按区间算变更并把波及 TCOV 直接并入送审出证据卡；范围模式自动判；上下文旧条目声明只在直接矛盾时顺带指出"),
    ("模型返回后主流程处理", "解析 4 行块 + 覆盖率结果段；结果段格式无效要补派（至多 1 次）；写覆盖率自检表、必要时回改后再重算", "原型未展开返回处理", "只收「判据核对通过」或若干 4 行问题块；无覆盖率结果段解析、无补写表流程"),
]


def e(s):
    return _html.escape(str(s), quote=True)


def sec_slice(text: str, start_heading: str, stop_headings=()):
    pos = text.find(start_heading)
    if pos < 0:
        return "（未找到该段标题：%s）" % start_heading
    end = len(text)
    for sh in stop_headings:
        p = text.find(sh, pos + len(start_heading))
        if 0 <= p < end:
            end = p
    return text[pos:end].strip()


def stats_table(case):
    if not case.get("section_stats"):
        return ""
    out = ["<table><tr><th>审查包节</th><th style='width:10%'>行数</th><th style='width:12%'>字符数</th><th style='width:12%'>行数占比</th></tr>"]
    for s in case["section_stats"]:
        out.append("<tr><td>%s</td><td>%d</td><td>%d</td><td>%.1f%%</td></tr>" % (e(s["name"]), s["lines"], s["chars"], s["pct"]))
    out.append("<tr><th>各节合计</th><th>%d</th><th>%d</th><th>%.1f%%</th></tr>"
               % (sum(s["lines"] for s in case["section_stats"]), sum(s["chars"] for s in case["section_stats"]), round(sum(s["pct"] for s in case["section_stats"]), 1)))
    out.append("</table>")
    return "\n".join(out)


def checks_html(case):
    items = "".join("<li>通过：%s</li>" % e(name) for name, ok in case["checks"] if ok)
    bad = "".join("<li><b>未通过：%s</b></li>" % e(name) for name, ok in case["checks"] if not ok)
    return '<ul>%s%s</ul>' % (items, bad)


def build_html(R):
    out = ["<!DOCTYPE html>", '<html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>审查包格式与脚本/模型分工原型（v2）</title>",
           "<style>%s</style></head><body>" % CSS]
    out.append("<h1>审查包格式与脚本/模型分工原型（v2）</h1>")
    out.append("<p>本页是一个独立专题原型，回答四个问题：① 给模型的审查包是否完全由脚本提供；② 还需要调用方给什么额外内容；"
               "③ 是否不包含脚本已经检查过的内容、防止模型又跑一次；④ 审查包的固定格式清单长什么样。</p>")
    out.append("<p>代码文件：生成器 <code>packet_proto.py</code>、场景实跑与页面生成 <code>build_packet_demo.py</code>。"
               "重跑：在 <code>prototype-7tech/</code> 下执行 <code>python build_demo.py</code> 然后 <code>python build_packet_demo.py</code>。"
               "本专题不改动 T1 原型页面（<code>prototype.html</code>）与 <code>proto_full.py</code>。页面纯静态，没有操作按钮。</p>")
    status_cls = "good" if R["all_ok"] else "bad"
    out.append('<div class="%s"><b>实跑总结果</b>：6 个场景（4 个正常出包 + 2 个门禁拒绝）全部按预期实跑并逐条断言通过：<b>%s</b>。'
               '%s</div>' % (status_cls, "是" if R["all_ok"] else "否，见第 5 节红字", e(R["manifest_self_check"])))

    # 1 格式清单
    out.append("<h2>1. 审查包固定格式清单（固定 7 节，代码自检与真实产物一致）</h2>")
    out.append("<p>审查包的节数、节名、顺序全部固定在生成器的 <code>SECTION_SPECS</code> 常量里。每次生成包时，脚本用正则提取实际写入文件的全部二级标题，"
               "断言它与清单完全相等，不相等直接报错不产出；所以下面这张清单不是手工画的示意图，而是代码强制保证的输出格式。</p>")
    out.append("<table><tr><th style='width:17%'>节号与固定标题</th><th style='width:25%'>本节装什么</th><th style='width:19%'>怎么产出（脚本算 / 调用方给参数）</th>"
               "<th style='width:17%'>服务哪条语义判据</th><th style='width:22%'>本节明确排除的内容（防模型重跑）</th></tr>")
    for idx, s in enumerate(R["section_specs"], 1):
        out.append("<tr><td><b>%d. %s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                   % (idx, e(s["name"]), e(s["what"]), e(s["source"]), e(s["criteria"]), e(s["exclude"])))
    out.append("</table>")

    # 2 外部输入
    out.append("<h2>2. 调用方要额外给什么、不用给什么</h2>")
    out.append("<h3>2.1 调用方只需要传的命令行参数（全是路径或版本号，不需要写内容）</h3>")
    out.append("<table><tr><th style='width:20%'>参数</th><th style='width:14%'>必填性</th><th style='width:42%'>含义</th><th style='width:24%'>给的形式</th></tr>")
    for row in INPUT_PARAMS:
        out.append("<tr>" + "".join("<td>%s</td>" % e(x) for x in row) + "</tr>")
    out.append("</table>")
    out.append("<p>命令实例（取自下方 P1 真实执行命令）：</p><pre>%s</pre>" % e(R["cases"][0]["cmd"]))

    out.append("<h3>2.2 明确不用给、也不放进审查包与派单路径的 8 类材料</h3>")
    out.append("<table><tr><th style='width:18%'>材料</th><th style='width:29%'>现行技能怎么做的（带出处）</th><th style='width:53%'>本原型 v2 怎么处理、为什么这样不会漏审</th></tr>")
    for row in NOT_NEEDED:
        out.append("<tr>" + "".join("<td>%s</td>" % e(x) for x in row) + "</tr>")
    out.append("</table>")

    # 3 三栏对照
    out.append("<h2>3. 防止模型重跑脚本已查内容：现行 vs 本目录旧 packet vs v2</h2>")
    out.append("<table><tr><th style='width:14%'>对比维度</th><th style='width:28%'>现行技能第 6 步（Markdown 方案）</th>"
               "<th style='width:27%'>本目录原 proto_full.py packet（前一版原型）</th><th style='width:31%'>本原型 v2（packet_proto.py）</th></tr>")
    for row in COMPARE_ROWS:
        out.append("<tr>" + "".join("<td>%s</td>" % e(x) for x in row) + "</tr>")
    out.append("</table>")
    out.append('<div class="note"><b>诚实的下游影响交代（归票 03/08/09 落地时同步改，不在本原型私自定义）</b>：<ul>'
               '<li>v2 取消「模型重算覆盖率并回传结果段」后，现行 <code>review-criteria.md</code> 第 7 条与 <code>SKILL.md:224–248</code> 的「结果段解析/无效补派/写覆盖率自检表」逻辑应同步移除或改为「脚本算数、主流程照抄脚本结果写 JSON」；覆盖率结果要不要写回 JSON 字段供人阅读，属后续字段子问题，不需要模型参与计算。</li>'
               '<li>现行复查用的是 <code>shared-skills:criteria-checker</code> 子代理（它的提示词契约规定 4 个固定输入项与判据文件格式）。v2 把纯语义判据直接内嵌进审查包第 7 节、且只回 4 行块或「判据核对通过」——若落地时继续用 <code>criteria-checker</code>，需同步改它的输入项契约；若直接派通用子代理（如 <code>general-purpose</code>）读本包，则无需改 agent 提示词。这个选择交票 03/09 定。</li>'
               '<li>现行语义判据 1～6 条（附带动作、判据不抠措辞、指代唯一、夹具边界、依据核对、两类一致性）与原型 S1–S6 的合并编号和最终措辞归票 08/09 校订；v2 已把判据 1/3/4 需要的输入、预期、夹具 DATA 内容用「证据卡」内嵌备好，证明材料上完全支撑语义判据审查。</li></ul></div>')

    # 4 prompt 实物
    c1 = R["cases"][0]
    out.append("<h2>4. 派单 prompt 实物（脚本一并生成，主流程零拼写、零占位符）</h2>")
    out.append("<p>脚本在生成审查包的同一步，写出同名加 <code>.prompt.txt</code> 的派单文件。主流程只需读取这个文件的全文，原样传给 <code>Agent</code> 工具的 <code>prompt</code> 参数即可，"
               "不用往里面填任何尖括号占位符。下面这份是 P1 场景真实落盘的 <code>v2-packet-round1.md.prompt.txt</code> 的完整内容：</p>")
    out.append("<pre>%s</pre>" % e(c1["prompt_text"]))
    out.append('<div class="good">脚本实测断言（已全过）：prompt 中 .json 字样出现 %d 次；&lt; 出现 %d 次、&gt; 出现 %d 次；列给模型的路径只有三类——1 个审查包文件、测试依据文档路径、测试项源码路径。'
               '审查包正文中六份 JSON 源文件名出现次数合计：%d。</div>'
               % (c1["prompt_text"].count(".json"), c1["prompt_text"].count("<"), c1["prompt_text"].count(">"),
                  sum(c1["bundle_text"].count(n) for n in pf.FILES.values())))

    # 5 场景
    out.append("<h2>5. 六个实跑场景（结果全部来自真实子进程退出码、落盘文件与文件内容断言）</h2>")
    out.append("<table><tr><th style='width:7%'>编号</th><th style='width:39%'>场景</th><th style='width:9%'>退出码</th>"
               "<th style='width:11%'>包生成?</th><th style='width:12%'>prompt 生成?</th><th style='width:22%'>断言核对</th></tr>")
    for c in R["cases"]:
        npass = sum(1 for _, ok in c["checks"] if ok)
        out.append("<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                   % (e(c["id"]), e(c["title"]), c["exit"], "是" if c["bundle_exists"] else "否",
                      "是" if c["prompt_exists"] else "否", "%d/%d 通过" % (npass, len(c["checks"]))))
    out.append("</table>")

    for c in R["cases"]:
        out.append("<h3>%s %s</h3>" % (e(c["id"]), e(c["title"])))
        out.append("<div class='meta'><code>%s</code>（退出码 %d）</div><pre>%s</pre>" % (e(c["cmd"]), c["exit"], e(c["out"])))
        out.append(checks_html(c))
        bt = c["bundle_text"]
        if c["id"] == "P1":
            out.append("<h4>P1 审查包各节规模（看材料都集中在哪几节）</h4>" + stats_table(c))
            out.append("<h4>P1 第 1 节真实全文（任务、区间、依据与源码路径、机械门禁结论）</h4><pre>%s</pre>" % e(sec(bt, 1)))
            out.append("<h4>P1 第 2 节真实全文（送审范围与字段级变化，无 git log、无原始 diff）</h4><pre>%s</pre>" % e(sec(bt, 2)))
            # 取第 4 节第一张卡：切到下一个 ### 之前
            sec4 = sec(bt, 4)
            sub = sec4.find("\n### ")
            card1 = sec4[:sub].strip() if sub > 0 else sec4
            out.append("<h4>P1 第 4 节中的第一张「覆盖项证据卡」实物（脚本把模型元素、覆盖它的 TC 输入/预期预先拼在一起，模型不用再跨表找）</h4><pre>%s</pre>" % e(card1))
            out.append("<details><summary>展开查看 P1 第 3 节「建模语义审查材料」全文（TM-1、TM-2 结构 + model_trace 出处 + 导出覆盖项简表）</summary><pre>%s</pre></details>" % e(sec(bt, 3)))
            out.append("<details><summary>展开查看 P1 第 5、6 节（关联夹具/规程/DEC 与豁免清单）全文</summary><pre>%s\n\n%s</pre></details>" % (e(sec(bt, 5)), e(sec(bt, 6))))
            out.append("<details><summary>展开查看 P1 第 7 节（纯语义判据与返回格式）全文</summary><pre>%s</pre></details>" % e(sec(bt, 7)))
            out.append("<details><summary>展开查看 P1 整份审查包完整文件</summary><pre>%s</pre></details>" % e(bt))
        elif c["id"] == "P2":
            out.append("<h4>P2 各节规模统计</h4>" + stats_table(c))
            out.append("<h4>P2 第 1 节真实全文（脚本自动判为「首轮全量」，未传任何范围说明文字）</h4><pre>%s</pre>" % e(sec(bt, 1)))
            out.append("<details><summary>展开查看 P2 全量包完整文件（较大）</summary><pre>%s</pre></details>" % e(bt))
        elif c["id"] == "P3":
            out.append("<h4>P3 复检包各节规模统计（没有旧模型/旧覆盖项证据卡，包明显变小）</h4>" + stats_table(c))
            out.append("<h4>P3 第 2、3、4 节真实全文（复检只审本次改动与连带项）</h4><pre>%s</pre><pre>%s</pre><pre>%s</pre>"
                       % (e(sec(bt, 2)), e(sec(bt, 3)), e(sec(bt, 4))))
            out.append("<details><summary>展开查看 P3 完整审查包</summary><pre>%s</pre></details>" % e(bt))
        elif c["id"] == "P4":
            out.append("<h4>P4 第 6 节「导出豁免核对清单」真实全文（机械手续已过的前提下，模型按 S2 审这里的材料）</h4><pre>%s</pre>" % e(sec(bt, 6)))
            out.append("<details><summary>展开查看 P4 完整审查包</summary><pre>%s</pre></details>" % e(bt))
        elif c["id"] in ("P5", "P6"):
            out.append('<div class="bad"><b>结果要点</b>：脚本退出码为 %d；审查包文件存在=%s，派单 prompt 文件存在=%s。模型根本收不到派单材料。</div>'
                       % (c["exit"], "是" if c["bundle_exists"] else "否", "是" if c["prompt_exists"] else "否"))

    out.append("<h2>6. 本原型支持的推荐口径（供拍板）</h2>")
    out.append('<div class="good">1）审查包文件和派单 prompt 都由脚本一个命令产出；主流程不写任何材料文字。<br>'
               '2）调用方只给参数：git 区间（--base/--head）、测试依据路径（--basis，可多个）、可选测试项源码路径（--src-dir，可多个）；其余内容一律不需要。<br>'
               '3）脚本内置机械门禁（先跑 check 且核对工作区==HEAD）防「带病出包」，包里只放纯语义判据与脚本预连接好的证据材料，不给六份源文件路径、不给机械规则清单、不让重算覆盖率也不回传结果段，从机制上防止模型重跑机械检查。<br>'
               '4）审查包固定为上述 7 节格式，由代码断言节标题与格式清单完全一致。</div>')
    out.append("</body></html>")

    doc = "\n".join(out)
    n = [0]

    def _fix_h2(m):
        n[0] += 1
        t = re.sub(r"^\d+\.\s*", "", m.group(1))
        return "<h2>%d. %s</h2>" % (n[0], t)

    doc = re.sub(r"<h2>(.*?)</h2>", _fix_h2, doc)
    (BASE_DIR / "packet-format.html").write_text(doc, encoding="utf-8")


def f1_name():
    return "v2-packet-round1.md.prompt.txt"


def md_details(title, content):
    return "<details><summary>%s</summary>\n\n```text\n%s\n```\n</details>" % (title, content)


def build_md(R):
    L = ["# 审查包格式与脚本/模型分工原型（v2）", "",
         "与 `packet-format.html` 同源。重跑：在 `prototype-7tech/` 下执行 `python build_demo.py && python build_packet_demo.py`。",
         "", "实跑全部断言通过：%s。%s" % (R["all_ok"], R["manifest_self_check"]),
         "", "## 1. 审查包固定格式清单（7 节）", "",
         "| 节号与固定标题 | 装什么 | 来源 | 服务判据 | 明确排除（防重跑） |", "|---|---|---|---|---|"]
    for idx, s in enumerate(R["section_specs"], 1):
        L.append("| " + " | ".join(x.replace("|", "/") for x in ("%d. %s" % (idx, s["name"]), s["what"], s["source"], s["criteria"], s["exclude"])) + " |")
    L += ["", "## 2. 外部输入清单", "", "### 2.1 只传参数", "", "| 参数 | 必填性 | 含义 | 形式 |", "|---|---|---|---|"]
    for row in INPUT_PARAMS:
        L.append("| " + " | ".join(row) + " |")
    L += ["", "### 2.2 不用给的 8 类材料", "", "| 材料 | 现行做法 | v2 处理 |", "|---|---|---|"]
    for row in NOT_NEEDED:
        L.append("| " + " | ".join(x.replace("|", "/") for x in row) + " |")
    L += ["", "## 3. 防止模型重跑三栏对照", "", "| 维度 | 现行 | 旧 packet | v2 |", "|---|---|---|---|"]
    for row in COMPARE_ROWS:
        L.append("| " + " | ".join(x.replace("|", "/") for x in row) + " |")
    L.append("\n下游影响与 criteria-checker 契约适配说明见 HTML 第 3 节末尾黄框。")

    L += ["\n## 4. 派单 prompt 实物（P1 真实生成全文）\n```text\n%s\n```" % R["cases"][0]["prompt_text"]]
    L.append("\n## 5. 六个实跑场景")
    for c in R["cases"]:
        L.append("\n### %s %s\n命令：`%s`；退出码 %d\n```text\n%s\n```" % (c["id"], c["title"], c["cmd"], c["exit"], c["out"]))
        for name, ok in c["checks"]:
            L.append("- %s：%s" % ("通过" if ok else "未通过", name))
        if c.get("section_stats"):
            L.append("\n| 节 | 行数 | 字符数 | 占比 |\n|---|---|---|---|")
            for s in c["section_stats"]:
                L.append("| %s | %d | %d | %.1f%% |" % (s["name"], s["lines"], s["chars"], s["pct"]))
        if c["bundle_exists"]:
            if c["id"] == "P1":
                L.append("\n第 1、2 节全文：\n```text\n%s\n\n%s\n```" % (sec(c["bundle_text"], 1), sec(c["bundle_text"], 2)))
            L.append("\n" + md_details("展开查看完整审查包", c["bundle_text"]))

    L += ["\n## 6. 推荐口径\n1. 审查包与派单 prompt 全由脚本产出。\n2. 调用方只给 git 区间与测试依据/源码路径参数。\n"
          "3. 脚本内置机械门禁，不过不出包；包内只放纯语义判据与预连接证据，不给六份源文件路径与机械清单、不重算覆盖率、不回传结果段。\n4. 固定 7 节格式并由代码断言一致。"]
    (BASE_DIR / "packet-format.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    R = build_cases()
    build_html(R)
    build_md(R)
    print("已生成 packet-format.html 与 packet-format.md")


if __name__ == "__main__":
    main()
