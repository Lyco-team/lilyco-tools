#!/usr/bin/env bash
set -euo pipefail

source_dir=$(cd -- "$(dirname -- "$0")" && pwd)
prefix=${PREFIX:-"$HOME/.local"}
replace=false

if [[ ${1:-} == --force ]]; then
    replace=true
    shift
fi
if [[ $# -ne 0 ]]; then
    printf '用法：PREFIX=安装目录 bash install.sh [--force]\n' >&2
    exit 2
fi

commands=(bin/img bin/codex-konsole)
shell_hook=share/lilyco-terminal-preview/codex-konsole.zsh
if ! "$replace"; then
    for path in "${commands[@]}"; do
        if [[ -e "$prefix/$path" || -L "$prefix/$path" ]] &&
            ! cmp -s -- "$source_dir/$path" "$prefix/$path"; then
            printf '安装位置已经有其他文件：%s\n' "$prefix/$path" >&2
            exit 1
        fi
    done
    if [[ -e "$prefix/$shell_hook" || -L "$prefix/$shell_hook" ]] &&
        ! cmp -s -- "$source_dir/shell/codex-konsole.zsh" "$prefix/$shell_hook"; then
        printf '安装位置已经有其他文件：%s\n' "$prefix/$shell_hook" >&2
        exit 1
    fi
fi

for path in "${commands[@]}"; do
    install -Dm755 -- "$source_dir/$path" "$prefix/$path"
done
install -Dm644 -- "$source_dir/shell/codex-konsole.zsh" "$prefix/$shell_hook"
printf '已安装到 %s/bin\n' "$prefix"
