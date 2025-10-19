# Git Cleanup Tool - 项目信息

**Author: 安枫的叶**  
**Version: v1.0.0**  
**Created: 2025-10-19**

## 项目背景

这个工具是为了解决一个常见的 Git 管理问题：**已经提交到 Git 仓库的不需要的文件**，如 `.DS_Store`、`__pycache__`、`Thumbs.db` 等。

### 问题场景

在使用 Git 进行版本控制时，我们经常会不小心提交一些系统生成的隐藏文件或临时文件：

- macOS 的 `.DS_Store` 文件
- Windows 的 `Thumbs.db` 缩略图缓存
- Python 的 `__pycache__` 编译缓存
- IDE 配置文件（`.vscode/`, `.idea/`）
- 构建产物（`dist/`, `build/`）

即使后来在 `.gitignore` 中添加了这些文件，它们仍然存在于 Git 历史中，会被推送到远程仓库。

### 解决方案

Git Cleanup Tool 提供了一个简单、安全的方式来：

1. **扫描**: 自动检测 Git 仓库中已提交的不需要的文件
2. **移除**: 从 Git 索引中移除这些文件（保留本地副本）
3. **保护**: 自动更新 `.gitignore`，防止再次提交
4. **备份**: 创建备份分支，以防需要回滚

## 项目结构

```
git-cleanup-tool/
├── .git/                  # Git 仓库
├── .gitignore             # Git 忽略配置
├── README.md              # 项目说明文档
├── QUICKSTART.md          # 快速开始指南
├── PROJECT_INFO.md        # 项目信息（本文件）
├── LICENSE                # MIT 许可证
├── requirements.txt       # Python 依赖
├── git-cleanup.py         # 主程序
└── examples.py            # 使用示例

```

## 核心功能

### 1. 自动检测

工具内置了常见的文件模式，能自动检测：

```python
COMMON_PATTERNS = {
    'macOS': ['.DS_Store', '._*', '.AppleDouble', '.LSOverride'],
    'Windows': ['Thumbs.db', 'ehthumbs.db', 'Desktop.ini'],
    'Python': ['__pycache__/', '*.pyc', '*.pyo', '*.pyd'],
    'Node.js': ['node_modules/', '.npm'],
    'IDE': ['.vscode/', '.idea/', '*.swp', '*.swo'],
    'Build': ['dist/', 'build/', '*.egg-info/'],
}
```

### 2. 多种使用模式

- **默认模式**: 检测所有问题并询问是否清理
- **交互模式** (`--interactive`): 逐类别选择要清理的文件
- **预览模式** (`--dry-run`): 只查看结果，不执行操作
- **全清理模式** (`--all`): 清理所有检测到的文件
- **指定文件** (`--files`): 只清理特定文件

### 3. 安全机制

- 使用 `git rm --cached` 保留本地文件
- 执行前创建备份分支
- 需要用户确认才执行操作
- 提供预览模式

### 4. 自动化配置

- 自动更新 `.gitignore`
- 自动提交更改
- 提供后续操作指引

## 技术实现

### 技术栈

- **Python 3.8+**: 主要编程语言
- **Click 8.1.7**: 命令行界面框架
- **Rich 13.7.0**: 终端输出美化
- **subprocess**: Git 命令执行

### 核心类

#### GitCleanupTool

主要功能类，包含以下方法：

- `check_git_repo()`: 检查是否为有效的 Git 仓库
- `scan_unwanted_files()`: 扫描不需要的文件
- `display_scan_results()`: 显示扫描结果（使用 Rich 表格）
- `create_backup_branch()`: 创建备份分支
- `remove_files_from_git()`: 从 Git 移除文件
- `update_gitignore()`: 更新 .gitignore 文件
- `commit_changes()`: 提交更改

### 命令行参数

```python
@click.command()
@click.option('--repo', default='.', help='Git 仓库路径')
@click.option('--interactive', '-i', is_flag=True, help='交互式选择')
@click.option('--dry-run', is_flag=True, help='预览模式')
@click.option('--all', 'clean_all', is_flag=True, help='清理所有')
@click.option('--files', multiple=True, help='指定文件')
```

## 使用场景

### 场景 1: 清理 macOS 的 .DS_Store

```bash
python git-cleanup.py --files .DS_Store
```

### 场景 2: 清理 Python 项目

```bash
python git-cleanup.py --interactive
# 选择清理 Python 类别
```

### 场景 3: 批量清理多个项目

```bash
# 为每个项目运行
for repo in project1 project2 project3; do
    python git-cleanup.py --repo ../$repo --all
done
```

### 场景 4: 预览再执行

```bash
# 先预览
python git-cleanup.py --dry-run

# 确认后执行
python git-cleanup.py
```

## 版本历史

### v1.0.0 (2025-10-19)

**首个稳定版本发布**

- ✅ 实现核心功能：检测、移除、配置
- ✅ 支持 6 大类常见文件模式
- ✅ 交互式命令行界面
- ✅ 预览模式
- ✅ 安全备份机制
- ✅ 完整文档和使用示例
- ✅ MIT 开源许可证

**提交记录**:
- `4497500`: feat: 初始化 Git Cleanup Tool 项目
- `7703e0e`: docs: 添加快速开始指南和示例

## 后续计划

### v1.1.0 (计划中)

- [ ] 支持自定义文件模式配置文件
- [ ] 添加 GitHub Actions 集成
- [ ] 支持批量处理多个仓库
- [ ] 添加统计报告功能

### v2.0.0 (未来)

- [ ] 集成 `git filter-repo` 支持历史清理
- [ ] Web UI 界面
- [ ] 持续监控模式
- [ ] 团队协作功能

## 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 联系方式

- **Author**: 安枫的叶
- **BiliBili**: 安枫的叶

---

**创建于**: 2025-10-19  
**最后更新**: 2025-10-19  
**项目状态**: ✅ 稳定版本
