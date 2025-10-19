# 快速开始指南 (author: 安枫的叶)

## 安装

### 1. 克隆或下载项目

```bash
cd /Users/annfengdeye/Desktop/front-project
cd git-cleanup-tool
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

## 基本使用

### 场景 1: 清理当前项目中的 .DS_Store 文件

如果你的项目已经提交了 `.DS_Store` 文件到 Git，可以这样清理：

```bash
# 进入你的项目目录
cd /path/to/your/project

# 运行清理工具
python /Users/annfengdeye/Desktop/front-project/git-cleanup-tool/git-cleanup.py
```

### 场景 2: 清理指定项目

```bash
python git-cleanup.py --repo /path/to/your/project
```

### 场景 3: 先预览再决定

```bash
# 预览模式，不执行任何操作
python git-cleanup.py --repo /path/to/your/project --dry-run

# 如果结果满意，再执行清理
python git-cleanup.py --repo /path/to/your/project
```

### 场景 4: 只清理特定文件

```bash
# 只清理 .DS_Store
python git-cleanup.py --repo /path/to/your/project --files .DS_Store

# 清理多个文件
python git-cleanup.py --repo /path/to/your/project --files .DS_Store Thumbs.db
```

### 场景 5: 交互式选择

```bash
python git-cleanup.py --repo /path/to/your/project --interactive
```

工具会询问你是否要清理每个类别的文件。

## 清理后的操作

工具执行完成后，你需要：

### 1. 检查更改

```bash
git status
git log -1  # 查看最新的提交
```

### 2. 推送到远程仓库

```bash
# 推送到当前分支
git push origin <your-branch-name>

# 如果是主分支
git push origin main
# 或
git push origin master
```

### 3. 如果需要清理历史记录

⚠️ **注意**: 这会改变 Git 历史，需谨慎操作！

如果你想从整个 Git 历史中删除文件（减小仓库大小），可以使用：

```bash
# 安装 git-filter-repo
pip install git-filter-repo

# 清理所有历史中的 .DS_Store
git filter-repo --invert-paths --path .DS_Store

# 强制推送（危险操作！）
git push origin --force --all
```

## 常见问题

### Q: 工具会删除我的本地文件吗？

**A**: 不会！工具使用 `git rm --cached` 只从 Git 索引中移除文件，本地文件会保留。

### Q: 我需要通知团队成员吗？

**A**: 如果只是从索引中移除文件，团队成员只需要正常拉取更新即可。但如果你使用了 `git filter-repo` 清理历史，团队成员需要重新克隆仓库。

### Q: 我的 .gitignore 会自动更新吗？

**A**: 是的！工具会自动将清理的文件模式添加到 `.gitignore`，防止再次提交。

### Q: 如果我后悔了怎么办？

**A**: 工具会在执行前创建备份分支，你可以随时切换回去：

```bash
# 查看所有分支
git branch

# 切换到备份分支
git checkout backup-YYYYMMDD-HHMMSS
```

## 示例输出

### 预览模式

```
╭──────────────────╮
│ Git Cleanup Tool │
│ Author: 安枫的叶 │
╰──────────────────╯

正在扫描 Git 仓库...

┏━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 类别          ┃ 文件数量 ┃ 示例文件                  ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ macOS         │        3 │ .DS_Store, src/.DS_Store  │
│ Python        │       12 │ __pycache__/main.cpython… │
└───────────────┴──────────┴───────────────────────────┘

预览模式 - 将要清理的文件:
  - .DS_Store
  - src/.DS_Store
  - backend/.DS_Store

将要添加到 .gitignore 的模式:
  - .DS_Store
  - ._*
  - .AppleDouble
  - .LSOverride
```

## 技术细节

- 工具使用 `git ls-files` 列出所有已跟踪的文件
- 使用模式匹配检测不需要的文件
- 使用 `git rm --cached` 安全移除文件
- 自动更新 `.gitignore` 文件
- 创建备份分支以防万一

## 支持的文件类型

- **macOS**: `.DS_Store`, `._*`, `.AppleDouble`, `.LSOverride`
- **Windows**: `Thumbs.db`, `ehthumbs.db`, `Desktop.ini`
- **Python**: `__pycache__/`, `*.pyc`, `*.pyo`, `*.pyd`
- **Node.js**: `node_modules/`, `.npm`
- **IDE**: `.vscode/`, `.idea/`, `*.swp`, `*.swo`
- **Build**: `dist/`, `build/`, `*.egg-info/`

---

**Author: 安枫的叶**  
如有问题或建议，欢迎反馈！
