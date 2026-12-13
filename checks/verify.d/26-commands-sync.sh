# ── 入口命令两处副本 ────────────────────────────────────────────────
# .claude/commands/ 是源，给本仓库自己用；plugin/commands/ 是随插件发出去的产物。
# 产物由本模块从源同步：内容一致跳过，源里删掉的命令产物也删。
# 同步断了的表现是静默的：本工程用的和插件发出去的是两套命令。
# 与 25 的「只校验不代改」不同，这里由检查脚本代改产物——两处不是手改的两份，是源与产物。
# fail 由 module-env.sh 提供；REPO_ROOT 指仓库根。
# watch: plugin/commands/ .claude/commands/
_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env

src_dir="${REPO_ROOT}/.claude/commands"
dst_dir="${REPO_ROOT}/plugin/commands"

sync_commands() {
  local src="$1" dst="$2" f name
  mkdir -p "$dst" || { fail "无法创建 ${dst}"; return 1; }
  for f in "$src"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    cmp -s "$f" "$dst/$name" || cp "$f" "$dst/$name"
  done
  for f in "$dst"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    [ -f "$src/$name" ] || rm -f "$f"
  done
}

# —— 先拿临时目录验证同步本身的行为，不碰仓库 ——
src_t="$(scratch_dir)"
dst_t="$(scratch_dir)"
mkdir -p "$src_t"
printf '命令甲\n' > "$src_t/alpha.md"

sync_commands "$src_t" "$dst_t"
[ -f "$dst_t/alpha.md" ] || fail "同步没有把新命令写到产物目录"
cmp -s "$src_t/alpha.md" "$dst_t/alpha.md" || fail "同步过去的命令与源不一致"

# 幂等：内容一致时不该重写。把产物时间戳拨回 2000-01-01 再跑一次，
# 拿一个 2000-01-02 的参照文件去比；被重写了就是「现在」，比参照新。
touch -t 200001010000 "$dst_t/alpha.md"
idem_ref="$(scratch_file)"
touch -t 200001020000 "$idem_ref"
sync_commands "$src_t" "$dst_t"
[ "$dst_t/alpha.md" -ot "$idem_ref" ] || fail "内容一致时仍重写了命令产物（同步不幂等）"

# 产物被改坏要能修回，否则「源是唯一真相」这句话不成立
printf '\n# 校验脚本塞的杂质\n' >> "$dst_t/alpha.md"
sync_commands "$src_t" "$dst_t"
cmp -s "$src_t/alpha.md" "$dst_t/alpha.md" || fail "产物被改坏后没能同步回源版本"

# 源里删掉的命令，产物要跟着删——留着的旧命令会被插件继续分发出去
rm -f "$src_t/alpha.md"
sync_commands "$src_t" "$dst_t"
[ ! -f "$dst_t/alpha.md" ] || fail "源里删掉的命令，产物目录里还留着"

# —— 再对真实目录同步并校验结果 ——
# 源目录不存在要报出来；目录在、只是暂时没有命令（0 个 .md）是合法状态，不 fail。
if [ ! -d "$src_dir" ]; then
  fail "仓库里缺 .claude/commands/ 目录（命令的源目录）"
else
  sync_commands "$src_dir" "$dst_dir"

  for f in "$src_dir"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    if [ ! -f "$dst_dir/$name" ]; then
      fail "产物目录缺 plugin/commands/${name}"
      continue
    fi
    cmp -s "$f" "$dst_dir/$name" \
      || fail "plugin/commands/${name} 与源 .claude/commands/${name} 不一致"
    git -C "$REPO_ROOT" ls-files --error-unmatch ".claude/commands/${name}" >/dev/null 2>&1 \
      || fail ".claude/commands/${name} 还没入库——干净检出上没有源，检查与提交钩子都会失败"
    git -C "$REPO_ROOT" ls-files --error-unmatch "plugin/commands/${name}" >/dev/null 2>&1 \
      || fail "plugin/commands/${name} 还没入库——插件分发的产物没提交"
  done

  for f in "$dst_dir"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    [ -f "$src_dir/$name" ] || fail "plugin/commands/${name} 在源里已删掉，产物还在"
  done
fi
