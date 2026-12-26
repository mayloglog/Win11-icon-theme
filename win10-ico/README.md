# Win10 图标一键构建说明

本分支只保存**构建脚本与映射清单**，不保存任何从 Windows 系统提取的图标文件。目的是让图标仓库在分发时不包含微软版权资产：由使用者在本机 Windows 上运行时，从自己系统的系统资源中实时提取并生成 PNG，直接替换进 `main` 分支的主题目录，达到 `win10-ico-replacement` 分支的图标效果。

## 环境要求

- Windows 10（已在 10.0.19045 / WinSxS `.mun` 资源结构上验证）
- Python 3.8 及以上，**仅使用标准库**，无需安装 Pillow / icoutils / Wine
- 本机 Git（脚本要求在 `main` 分支且工作区干净）

## 快速开始

在 `main` 分支的仓库根目录执行：

```bat
git fetch origin win10-icon-builder
git checkout origin/win10-icon-builder -- win10-ico
git reset -q HEAD -- win10-ico
python win10-ico/apply_win10_icons_oneclick.py
```

`git checkout origin/win10-icon-builder -- win10-ico` 仅把构建脚本与清单复制到当前 `main` 工作区，随后 `git reset` 取消暂存，不改变主线内容。脚本执行完成后：

- 新增 150 个 `src/` 下的 PNG / SVG 容器文件（最大原始像素，通常 256×256，baobab 为 48×48）
- 删除 126 个被替换的旧 SVG 与 `links/` 符号链接条目
- 生成文件**保持未提交状态**，直接可用于本机 Linux 主题安装或测试

也可以直接切换到本分支查看、修改脚本：

```bat
git checkout win10-icon-builder
python win10-ico/apply_win10_icons_oneclick.py --dry-run
```

注意：脚本默认要求当前分支为 `main`，直接在本分支运行需加 `--force-branch`；而本分支不含主题 SVG 基线，因此推荐按上面的「快速开始」在 `main` 上运行。

## 脚本选项

| 选项 | 说明 |
|---|---|
| `--dry-run` | 只提取并校验，不改动任何文件 |
| `--force-branch` | 允许在非 `main` 分支运行 |
| `--allow-dirty` | 允许工作区存在未提交改动时运行 |
| `--skip-verify` | 跳过 SHA-256 校验（不同 Windows 版本资源组编号可能变化，结果不受校验保证） |
| `--win-dir PATH` | 指定 Windows 目录，默认 `C:\Windows` |

## 校验与可靠性

- `win10-icon-manifest.json` 记录 31 个实际使用的源图标组（`.mun` 文件名 + 整数资源 ID + 期望 PNG 的 SHA-256）、150 个目标文件（路径 + 期望 SHA-256）以及 126 个待删除路径。
- 脚本先完成全部源提取与目标内容校验，全部通过后才一次性写入；任一项失败则会中止，不留下半替换状态。
- 3 个分类/设备图标（`src/preferences/32/cs-cat-admin.svg`、`src/apps/scalable/cs-cat-admin.svg`、`src/devices/scalable/cs-mouse.svg`）采用 **32×32 SVG 容器内嵌 256×256 原始 PNG（base64）**：Cinnamon 以 `Gtk.IconSize.BUTTON` 渲染这些图标时不会缩小 PNG，但会正确缩放 SVG，这样既保留最大原始像素又不会显示过大。
- 其他目标直接写入 ICO 最大帧的原始 PNG 字节，不做缩放或重编码。

## 文件清单

| 文件 | 作用 |
|---|---|
| `apply_win10_icons_oneclick.py` | 一键提取、校验、替换入口（纯标准库） |
| `pe_icons.py` | Windows PE / `.mun` 图标资源解析与 PNG 编码模块 |
| `extract_win10_ico.py` | `.mun` 原始资源分组函数 `mun_groups_raw`（供入口脚本调用） |
| `win10-icon-manifest.json` | 源组、目标文件哈希与删除清单 |
| `.gitignore` | 忽略本机提取的原始 ICO 与中间产物，仅保留脚本与清单 |

## 常见问题

- **报 `hash mismatch` / 提取失败**：不同 Windows 10 构建或语言版本可能调整 `.mun` 内的资源组 ID。请确认系统为 Windows 10 19045 附近版本；确需在其他版本上尝试可加 `--skip-verify`，但生成图标的正确性需自行目视核对。
- **报 `working tree has uncommitted changes`**：先提交或还原现有改动，或加 `--allow-dirty`。
- **报 `expected 'main'`**：先 `git checkout main`，或加 `--force-branch`。
- **是否需要提交生成结果**：**不建议**。提交这些 PNG/SVG 会把微软衍生图标写入仓库历史，违背本分支的设计目的；分发时只需分发本构建分支或 `main` 的干净代码。
- **Linux 上如何生效**：把 `src/` 目录内容按主题规范安装到 `~/.local/share/icons/<主题名>/`（或运行仓库的 `install.sh`），再执行 `gtk-update-icon-cache -f -t ~/.local/share/icons/<主题名>`。
