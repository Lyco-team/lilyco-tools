# Lilyco Terminal Preview

在 Linux 终端预览本地图片，并让 Codex 在支持 Kitty 图形协议的 Konsole 中启用图片预览。

## 安装

从 GitHub Release 下载并解压发行包。进入解压目录后执行。

```bash
bash install.sh
```

命令安装到 `~/.local/bin`。可通过 `PREFIX` 指定其他目录。安装器遇到同名的不同文件会停止，可以显式传入 `--force` 来更新已确认的文件。

需要 Bash 和 Kitty 的 `kitten`。系统有 `xdg-open` 时，终端无法显示的图片可交给默认图片查看器。如果从 Codex 的后台命令调用，工具会优先在现有 Konsole 窗口中新建预览标签页。

## 使用

```bash
img /path/to/screenshot.png
codex-konsole resume
```

如需在新的 Konsole 会话中直接使用 `codex`，把这一行加入 `~/.zshrc`，然后重新启动终端或加载配置。若指定了 `PREFIX`，请将路径改成对应的安装位置。

```zsh
source ~/.local/share/lilyco-terminal-preview/codex-konsole.zsh
```

`codex-konsole` 会先做 Kitty 协议探测，通过后只向这一 Codex 进程提供终端图形能力提示。它适用于本机 Codex 启动，并保留 tmux、Zellij 和非交互调用的原有行为。已经运行的 Codex 需要重新启动才能读取该提示。

已在 Konsole 26.08.3、Kitty 0.51.1 与 Codex 0.173.0 的环境中验证终端图形探测、图片显示命令及启动器环境传递。
