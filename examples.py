"""
使用示例
Author: 安枫的叶
"""

# 示例 1: 基本使用 - 扫描当前目录的 Git 仓库
python git-cleanup.py

# 示例 2: 指定 Git 仓库路径
python git-cleanup.py --repo /path/to/your/repository

# 示例 3: 交互式模式 - 让用户选择要清理的类别
python git-cleanup.py --interactive

# 示例 4: 清理所有检测到的文件
python git-cleanup.py --all

# 示例 5: 预览模式 - 只查看将要清理的文件，不执行操作
python git-cleanup.py --dry-run

# 示例 6: 清理特定文件
python git-cleanup.py --files .DS_Store

# 示例 7: 清理多个特定文件
python git-cleanup.py --files .DS_Store Thumbs.db

# 示例 8: 组合使用 - 在指定仓库中交互式清理
python git-cleanup.py --repo ../recursion-visualizer --interactive

# 示例 9: 预览指定仓库的清理结果
python git-cleanup.py --repo ../recursion-visualizer --dry-run

# 示例 10: 清理递归可视化项目中的 .DS_Store 文件
python git-cleanup.py --repo ../recursion-visualizer --files .DS_Store
