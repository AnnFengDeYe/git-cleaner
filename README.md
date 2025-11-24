# Git Cleaner (YouTube: 安枫的叶)

**Version: v1.0.0** | **Created: 2025-10-19**

一个用于清理 Git 仓库中不需要的文件的命令行工具。

## 🎯 项目背景

在使用 Git 进行版本控制时，我们经常会不小心提交一些系统生成的隐藏文件或临时文件：

- macOS 的 `.DS_Store` 文件
- Windows 的 `Thumbs.db` 缩略图缓存
- Python 的 `__pycache__` 编译缓存
- IDE 配置文件（`.vscode/`, `.idea/`）
- 构建产物（`dist/`, `build/`）

即使后来在 `.gitignore` 中添加了这些文件，它们仍然存在于 Git 历史中。**Git Cleaner** 提供了一个简单、安全的解决方案。

## ✨ 功能特性

- 🔍 **自动检测**：扫描 Git 仓库中已提交的常见隐藏文件和临时文件（支持的文件类型在代码中配置）
- 🗑️ **安全移除**：从 Git 仓库中移除指定文件，同时保留本地副本
- 📝 **智能配置**：自动更新 `.gitignore` 文件，防止再次提交
- 🎨 **交互式选择**：提供友好的命令行界面，选择要清理的文件
- 🔒 **安全备份**：执行前自动创建备份分支
- 👀 **预览模式**：支持 `--dry-run`，先查看结果再决定

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 基本使用

```bash
# 方式 1: 在 git-cleaner 目录下执行，清理当前目录
python git-cleaner.py

# 方式 2: 在任意位置执行，指定要清理的项目路径
python /path/to/git-cleaner/git-cleaner.py --repo /path/to/your/project

# 方式 3: 进入需要清理的项目目录，指定 git-cleaner.py 的完整路径，清理当前目录
cd /path/to/your/project
python /path/to/git-cleaner/git-cleaner.py --repo .

# 或者使用波浪号 ~ 表示用户目录
python ~/Desktop/github-project/git-cleaner/git-cleaner.py --repo .

# 预览模式（不执行任何操作）
python /path/to/git-cleaner/git-cleaner.py --dry-run
```

## 📖 使用示例

### 场景 1: 清理 .DS_Store 文件

```bash
python git-cleaner.py --files .DS_Store
```

### 场景 2: 交互式选择清理

```bash
python git-cleaner.py --interactive
```

工具会询问你是否要清理每个类别的文件。

### 场景 3: 清理所有检测到的文件

```bash
python git-cleaner.py --all
```

### 场景 4: 清理多个特定文件

```bash
python git-cleaner.py --files .DS_Store Thumbs.db
```

### 场景 5: 先预览再执行

```bash
# 先预览
python git-cleaner.py --dry-run

# 确认后执行
python git-cleaner.py
```

## 🎮 命令行参数

```bash
python git-cleaner.py [OPTIONS]

Options:
  --repo PATH          Git 仓库路径 (默认: 当前目录)
  --config TEXT        指定配置文件路径 (默认: cleaner-config.json)
  -i, --interactive    交互式选择要清理的文件类别
  --dry-run           预览模式，只显示结果不执行操作
  --all               清理所有检测到的文件
  --files TEXT        指定要清理的文件 (可多次使用)
  --help              显示帮助信息
```

## ⚙️ 自定义配置

工具支持通过配置文件 `cleaner-config.json` 自定义要清理的文件模式：

```json
{
  "patterns": {
    "macOS": [".DS_Store", "._*", ".AppleDouble", ".LSOverride"],
    "Windows": ["Thumbs.db", "ehthumbs.db", "Desktop.ini"],
    "Python": ["__pycache__/", "*.pyc", "*.pyo", "*.pyd"],
    "Node.js": ["node_modules/", ".npm", "package-lock.json"],
    "IDE": [".vscode/", ".idea/", "*.swp", "*.swo"],
    "Build": ["dist/", "build/", "*.egg-info/", "target/"],
    "Custom": [
      "*.log",
      "*.tmp",
      "cache/",
      "temp/"
    ]
  }
}
```

**自定义说明：**
- 在 `Custom` 类别中添加你需要清理的文件模式
- 支持通配符：`*.ext` 匹配所有扩展名为 ext 的文件
- 支持目录：`dirname/` 匹配指定目录
- 支持精确文件名：`filename` 匹配特定文件
- 可以添加任意数量的自定义模式，实现对所有文件类型的支持

## 🔧 工作流程

1. **扫描**: 检测 Git 仓库中已提交的不需要的文件
2. **显示**: 分类展示检测结果（使用 Rich 美化表格）
3. **确认**: 询问用户是否执行清理
4. **备份**: 创建安全备份分支 `backup-YYYYMMDD-HHMMSS`
5. **移除**: 使用 `git rm --cached` 从索引中移除文件（保留本地文件）
6. **配置**: 自动更新 `.gitignore` 文件
7. **提交**: 提交更改并提供后续操作指引

## 📋 清理后的操作

工具执行完成后，你需要：

### 1. 检查更改

```bash
git status
git log -1  # 查看最新的提交
```

### 2. 推送到远程仓库

```bash
git push origin <your-branch-name>
```

### 3. 如果需要回滚

```bash
# 查看备份分支
git branch

# 切换到备份分支
git checkout backup-YYYYMMDD-HHMMSS
```

## ⚠️ 注意事项

- ✅ 工具使用 `git rm --cached`，**只从 Git 索引中移除文件，本地文件会保留**
- ✅ 执行前会自动创建备份分支，可随时回滚
- ⚠️ 执行后需要推送到远程仓库，团队成员需要拉取更新
- ⚠️ 如需清理历史记录（减小仓库大小），请使用 `git filter-repo`

## 💡 常见问题

**Q: 工具会删除我的本地文件吗？**  
A: 不会！工具使用 `git rm --cached` 只从 Git 索引中移除文件，本地文件会保留。

**Q: 我需要通知团队成员吗？**  
A: 如果只是从索引中移除文件，团队成员只需要正常拉取更新即可。

**Q: 我的 .gitignore 会自动更新吗？**  
A: 是的！工具会自动将清理的文件模式添加到 `.gitignore`，防止再次提交。

**Q: 如果我后悔了怎么办？**  
A: 工具会在执行前创建备份分支，你可以随时切换回去。

**Q: 如何添加自定义文件模式？**  
A: 在 `cleaner-config.json` 的 `Custom` 类别中添加你需要的文件模式，支持通配符、目录和精确文件名。

**Q: git-cleaner.py 不在当前目录，如何清理其他项目？**  
A: 有两种方式：  
1. 使用 `--repo` 参数指定项目路径：`python /path/to/git-cleaner.py --repo /path/to/your/project`  
2. 进入项目目录后执行：`cd /path/to/your/project && python ~/Desktop/github-project/git-cleaner/git-cleaner.py --repo .`  
注意：`--repo .` 表示清理当前目录，也可以省略该参数（默认就是当前目录）

## 🛠️ 技术实现

### 技术栈

- **Python 3.8+**: 主要编程语言
- **Click 8.1.7**: 命令行界面框架
- **Rich 13.7.0**: 终端输出美化

### 核心实现

```python
# 主要功能类
class GitCleaner:
    - check_git_repo()          # 检查是否为有效的 Git 仓库
    - scan_unwanted_files()     # 扫描不需要的文件
    - display_scan_results()    # 显示扫描结果（Rich 表格）
    - create_backup_branch()    # 创建备份分支
    - remove_files_from_git()   # 从 Git 移除文件
    - update_gitignore()        # 更新 .gitignore 文件
    - commit_changes()          # 提交更改
```

## 📁 项目结构

```
git-cleaner/
├── git-cleaner.py         # 主程序
├── cleaner-config.json    # 配置文件
├── examples.py            # 使用示例
├── demo.sh                # 演示脚本
├── requirements.txt       # Python 依赖
├── README.md              # 项目文档
└── .gitignore             # Git 忽略配置
```

## 📅 版本历史

### v1.0.0 (2025-10-19)

**首个稳定版本发布**

- ✅ 实现核心功能：检测、移除、配置
- ✅ 支持 6 大类常见文件模式 + 自定义模式（支持所有文件类型）
- ✅ 交互式命令行界面
- ✅ 预览模式
- ✅ 安全备份机制
- ✅ 完整文档和使用示例
- ✅ MIT 开源许可证

## 👤 Author

**author: 安枫的叶**

## 📞 联系方式

- **YouTube**: https://www.youtube.com/@%E5%AE%89%E6%9E%AB%E7%9A%84%E5%8F%B6

## 📄 License

MIT License

---

**创建于**: 2025-10-19 | **最后更新**: 2025-10-19 | **项目状态**: ✅ 稳定版本
