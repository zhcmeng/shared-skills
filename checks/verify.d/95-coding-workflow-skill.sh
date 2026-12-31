# ── coding-workflow 技能正文与 plan.md 骨架 ─────────────────────────
# 技能正文写了产物文件名、Status 取值与阶段小节字段，plan.md 骨架照它建。两边漂移时
# 使用者照骨架建出的 plan.md 与正文对不上，而这种事不报错：没人会注意到骨架少了一栏。
# 只查这三样在正文里还在、骨架文件在不在、骨架里的栏目与字段齐不齐，
# 不查说明文字与示例内容。
# fail 由 module-env.sh 提供。
# watch: plugin/skills/coding-workflow/ checks/verify.d/95-coding-workflow-skill.sh checks/module-env.sh
_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env
skill_dir="${PLUGIN_DIR}/skills/coding-workflow"
skill_md="${skill_dir}/SKILL.md"

# 正文不在，后面几项都读不了它，直接结束
if [ ! -f "$skill_md" ]; then
  fail "缺技能正文 plugin/skills/coding-workflow/SKILL.md"
  exit 1
fi

grep -F -x -q 'name: coding-workflow' "$skill_md" \
  || fail "SKILL.md 的 frontmatter 里没有 name: coding-workflow"
grep -F -x -q 'disable-model-invocation: true' "$skill_md" \
  || fail "SKILL.md 的 frontmatter 里没有 disable-model-invocation: true"

[ -f "${skill_dir}/references/plan.md" ] \
  || fail "缺骨架文件 references/plan.md"

# 名字两侧要有边界：子串匹配会让 nonfunctional-requirements.md 满足 requirements.md、
# ready-for-agent 满足 ready，漂移了也查不出来。前后是字母、数字或连字符的算同一个词。
cw_has() {   # cw_has <名字> <文件>
  local n="${1//./\\.}"
  grep -E -q "(^|[^[:alnum:]-])${n}([^[:alnum:]-]|\$)" "$2"
}

for cw_name in map.md issues/ requirements.md nonfunctional-requirements.md \
               architecture-design.md high-level-design.md \
               high-level-design/stage-N.md plan.md \
               'stage-design-<子编号>.md' 'stage-plan-<子编号>.md'; do
  cw_has "$cw_name" "$skill_md" \
    || fail "SKILL.md 里没有产物文件名 ${cw_name}"
done

for cw_status in needs-info ready draft frozen; do
  cw_has "$cw_status" "$skill_md" \
    || fail "SKILL.md 里没有 Status 取值 ${cw_status}"
done

for cw_field in 类型 目的 改哪些文件 关键实现点 完成判据; do
  grep -F -q -- "$cw_field" "$skill_md" \
    || fail "SKILL.md 里没有阶段小节字段 ${cw_field}"
done

# 骨架照正文建：五个栏目与五个字段少一个，建出来的 plan.md 就缺一块，而这事不报错
plan_tpl="${skill_dir}/references/plan.md"
if [ -f "$plan_tpl" ]; then
  for cw_section in '## 目标' '## 前提' '## 阶段' '## 依赖关系' '## 范围外'; do
    grep -F -x -q -- "$cw_section" "$plan_tpl" \
      || fail "references/plan.md 里没有栏目 ${cw_section}"
  done
  for cw_tpl_field in '**类型**' '**目的**' '**改哪些文件**' '**关键实现点**' '**完成判据**'; do
    grep -F -q -- "$cw_tpl_field" "$plan_tpl" \
      || fail "references/plan.md 里没有阶段小节字段 ${cw_tpl_field}"
  done
fi
