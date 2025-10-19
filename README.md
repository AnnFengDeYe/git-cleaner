# Git Cleanup Tool (BiliBili: 安枫的叶)

一个用于清理 Git 仓库中不需要的文件的命令行工具。

## 功能特性

- 🔍 **自动检测**：扫描 Git 仓库中已提交的常见隐藏文件和临时文件
- 🗑️ **安全移除**：从 Git 仓库中移除指定文件，同时保留本地副本
- 📝 **智能配置**：自动更新 `.gitignore` 文件，防止再次提交
- ✨ **交互式选择**：提供友好的命令行界面，选择要清理的文件
- 🔒 **安全备份**：执行前自动创建备份分支

## 常见清理目标

- `.DS_Store` - macOS 系统文件
- `Thumbs.db` - Windows 缩略图缓存
- `__pycache__/` - Python 编译缓存
- `*.pyc` - Python 字节码文件
- `node_modules/` - Node.js 依赖（如果误提交）
- `.vscode/` - VSCode 配置
- `.idea/` - JetBrains IDE 配置

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 基本使用

```bash
python git-cleanup.py
```

### 2. 指定仓库路径

```bash
python git-cleanup.py --repo /path/to/your/repo
```

### 3. 自定义清理模式

```bash
# 交互式选择
python git-cleanup.py --interactive

# 清理所有常见文件
python git-cleanup.py --all

# 清理特定文件
python git-cleanup.py --files .DS_Store Thumbs.db
```

### 4. 预览模式（不执行修改）

```bash
python git-cleanup.py --dry-run
```

## 工作流程

1. 扫描 Git 仓库，检测已提交的目标文件
2. 显示检测结果，让用户确认
3. 创建安全备份分支
4. 使用 `git rm --cached` 从索引中移除文件
5. 更新 `.gitignore` 文件
6. 提交更改并提供后续操作指引

## 注意事项

⚠️ **重要提示**：
- 此工具会从 Git 索引中移除文件，但保留本地文件
- 如果需要清理历史记录，请使用 `git filter-repo` 或 `git filter-branch`
- 执行后需要推送到远程仓库
- 团队成员需要拉取最新更改

## 技术栈

- Python 3.8+
- Click - 命令行界面
- Rich - 美化终端输出
- GitPython（可选）

## Author

**author: 安枫的叶**

## License

MIT License
