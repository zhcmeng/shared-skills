#!/usr/bin/env bash
# 评测准备脚本：把 eval.yaml 里的 @USERPROFILE@ 替换成当前用户目录，
# 生成同目录的本地配置，供 skill-up 跑测使用。eval.yaml 本身不改写。
set -u

usage() {
  echo "用法: bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2
}

die() {
  echo "prepare-local: $*" >&2
  exit 1
}

# 反斜杠转正斜杠，MSYS 盘符形式 /c/... 转 C:/...，去掉末尾斜杠。
normalize_user_dir() {
  local dir="$1" drive
  dir="${dir//\\//}"
  case "$dir" in
    /[A-Za-z]/*)
      drive=$(printf '%s' "${dir:1:1}" | tr '[:lower:]' '[:upper:]')
      dir="${drive}:${dir:2}"
      ;;
  esac
  while [ "${#dir}" -gt 1 ] && [ "${dir%/}" != "$dir" ]; do
    dir="${dir%/}"
  done
  case "$dir" in
    [A-Za-z]:) dir="${dir}/" ;;
  esac
  printf '%s' "$dir"
}

escape_sed_replacement() {
  printf '%s' "$1" | sed 's/[\\&|]/\\&/g'
}

# Windows 上的 sed 默认按文本模式读写，会把 CRLF 转成 LF；--binary 保留原换行。
# BSD sed 没有这个选项，但它本来就不做转换，探测失败时不加参数。
sed_binary=""
if sed --binary -n '1p' /dev/null >/dev/null 2>&1; then
  sed_binary="--binary"
fi

if [ "$#" -eq 0 ]; then
  usage
  exit 2
fi

inputs=()
targets=()
canon_inputs=()
canon_targets=()

# 逐份检查输入并派生目标路径；目标路径按规范化后的绝对路径比较，
# 同一次调用目标重复、或目标撞上任一输入文件时拒绝。
for input in "$@"; do
  if [ ! -f "$input" ]; then
    echo "prepare-local: 不是普通文件: $input" >&2
    exit 2
  fi
  if [ ! -r "$input" ]; then
    echo "prepare-local: 不可读: $input" >&2
    exit 2
  fi

  case "$input" in
    */*) input_dir="${input%/*}" ;;
    *) input_dir="." ;;
  esac

  if ! canon_dir=$(cd "$input_dir" && pwd -P); then
    echo "prepare-local: 无法进入目录: $input_dir" >&2
    exit 2
  fi
  canon_dir=$(normalize_user_dir "$canon_dir")

  base="${input##*/}"
  case "$base" in
    *.yaml) stem="${base%.yaml}" ;;
    *.yml) stem="${base%.yml}" ;;
    *) stem="$base" ;;
  esac

  canon_input="${canon_dir}/${base}"
  canon_target="${canon_dir}/${stem}.local.yaml"

  i=0
  while [ "$i" -lt "${#canon_targets[@]}" ]; do
    if [ "$canon_input" = "${canon_targets[$i]}" ]; then
      echo "prepare-local: 输入本身是另一份输入的目标路径: $input" >&2
      exit 2
    fi
    i=$((i + 1))
  done

  inputs[${#inputs[@]}]="$input"
  targets[${#targets[@]}]="$canon_target"
  canon_inputs[${#canon_inputs[@]}]="$canon_input"

  i=0
  while [ "$i" -lt "${#canon_targets[@]}" ]; do
    if [ "$canon_target" = "${canon_targets[$i]}" ]; then
      echo "prepare-local: 两个输入指向同一目标路径: $canon_target" >&2
      exit 2
    fi
    i=$((i + 1))
  done
  canon_targets[${#canon_targets[@]}]="$canon_target"

  i=0
  while [ "$i" -lt "${#canon_inputs[@]}" ]; do
    if [ "$canon_target" = "${canon_inputs[$i]}" ]; then
      echo "prepare-local: 目标路径与输入文件相同: $canon_target" >&2
      exit 2
    fi
    i=$((i + 1))
  done
done

user_dir=""
if [ -n "${USERPROFILE:-}" ] && [ -d "${USERPROFILE:-}" ]; then
  user_dir="$USERPROFILE"
elif [ -n "${HOME:-}" ] && [ -d "${HOME:-}" ]; then
  user_dir="$HOME"
else
  die "USERPROFILE 与 HOME 都不可用"
fi

user_dir=$(normalize_user_dir "$user_dir")

case "$user_dir" in
  /*|[A-Za-z]:/*) ;;
  *) die "用户目录不是绝对路径: $user_dir" ;;
esac

escaped_user_dir=$(escape_sed_replacement "$user_dir")

# 校验所有含占位符的 path 行；一次列全缺失项，任一失败不写任何目标。
missing=""
for input in "${inputs[@]}"; do
  while IFS= read -r line || [ -n "$line" ]; do
    printf '%s' "$line" | grep -q '@USERPROFILE@' || continue
    printf '%s' "$line" | grep -qE '^[[:space:]]*(-[[:space:]]+)?path:' || continue

    value="${line#*path:}"
    value="${value#"${value%%[![:space:]]*}"}"
    case "$value" in
      \"*)
        value="${value#\"}"
        value="${value%%\"*}"
        ;;
      *)
        value="${value%%[[:space:]]#*}"
        value="${value%"${value##*[![:space:]]}"}"
        ;;
    esac

    resolved="${value//@USERPROFILE@/"$user_dir"}"
    case "$resolved" in
      /*|[A-Za-z]:/*) ;;
      *) die "path 不是绝对路径: $resolved" ;;
    esac
    if [ ! -d "$resolved" ] || [ ! -f "${resolved}/SKILL.md" ]; then
      missing="${missing}  ${resolved}（输入：${input}）
"
    fi
  done < "$input"
done

if [ -n "$missing" ]; then
  echo "prepare-local: 以下技能路径不存在或缺少 SKILL.md:" >&2
  printf '%s' "$missing" >&2
  exit 1
fi

i=0
while [ "$i" -lt "${#targets[@]}" ]; do
  if [ -d "${targets[$i]}" ]; then
    echo "prepare-local: 目标路径是目录，不能写入: ${targets[$i]}" >&2
    exit 1
  fi
  i=$((i + 1))
done

# 全部校验通过后写临时文件，全部写成功再统一改名。
tmps=()
cleanup_tmps() {
  local j=0
  while [ "$j" -lt "${#tmps[@]}" ]; do
    rm -f "${tmps[$j]}"
    j=$((j + 1))
  done
}
trap cleanup_tmps EXIT
trap 'exit 130' INT TERM

i=0
while [ "$i" -lt "${#inputs[@]}" ]; do
  input="${inputs[$i]}"
  target="${targets[$i]}"

  if ! tmp=$(mktemp "${target}.tmp.XXXXXX" 2>/dev/null); then
    echo "prepare-local: 无法创建临时文件: ${target}.tmp.XXXXXX" >&2
    exit 1
  fi
  tmps[${#tmps[@]}]="$tmp"

  if ! sed $sed_binary "s|@USERPROFILE@|${escaped_user_dir}|g" "$input" > "$tmp" 2>/dev/null; then
    echo "prepare-local: 写文件失败: $tmp" >&2
    exit 1
  fi

  if grep -q '@USERPROFILE@' "$tmp"; then
    echo "prepare-local: 替换后仍有占位符残留: $target" >&2
    exit 1
  fi

  if ! grep -q '@USERPROFILE@' "$input"; then
    echo "提示：${input} 没有占位符，生成内容相同的本地配置"
  fi

  i=$((i + 1))
done

updated=()
i=0
while [ "$i" -lt "${#targets[@]}" ]; do
  target="${targets[$i]}"
  tmp="${tmps[$i]}"

  if [ -d "$target" ] || ! mv "$tmp" "$target" 2>/dev/null; then
    echo "prepare-local: 改名失败: $target" >&2
    if [ "${#updated[@]}" -gt 0 ]; then
      echo "prepare-local: 已更新:" >&2
      for t in "${updated[@]}"; do
        echo "  $t" >&2
      done
    else
      echo "prepare-local: 没有目标被更新" >&2
    fi
    echo "prepare-local: 未更新:" >&2
    j="$i"
    while [ "$j" -lt "${#targets[@]}" ]; do
      echo "  ${targets[$j]}" >&2
      j=$((j + 1))
    done
    exit 1
  fi

  updated[${#updated[@]}]="$target"
  i=$((i + 1))
done

i=0
while [ "$i" -lt "${#targets[@]}" ]; do
  echo "已生成 ${targets[$i]}"
  i=$((i + 1))
done
