#!/bin/bash
# Git Cleanup Tool 使用演示
# Author: 安枫的叶

echo "========================================"
echo "Git Cleanup Tool 使用演示"
echo "Author: 安枫的叶"
echo "========================================"
echo ""

# 检查是否安装了依赖
echo "1️⃣  检查依赖..."
python -c "import click, rich" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ 依赖已安装"
else
    echo "❌ 请先安装依赖: pip install -r requirements.txt"
    exit 1
fi
echo ""

# 显示帮助信息
echo "2️⃣  显示帮助信息..."
python git-cleanup.py --help
echo ""

# 演示 1: 预览模式
echo "3️⃣  演示场景 1: 在递归可视化项目中运行预览模式"
echo "命令: python git-cleanup.py --repo ../recursion-visualizer --dry-run"
echo ""
python git-cleanup.py --repo ../recursion-visualizer --dry-run 2>/dev/null || echo "注意: 递归可视化项目路径可能不存在或不是 Git 仓库"
echo ""

# 演示 2: 查看当前目录
echo "4️⃣  演示场景 2: 扫描当前 Git 仓库"
echo "命令: python git-cleanup.py --dry-run"
echo ""
python git-cleanup.py --dry-run
echo ""

# 总结
echo "========================================"
echo "✅ 演示完成！"
echo ""
echo "📖 更多使用方法请查看:"
echo "   - README.md - 项目概述"
echo "   - QUICKSTART.md - 快速开始指南"
echo "   - PROJECT_INFO.md - 详细项目信息"
echo ""
echo "🎯 常用命令:"
echo "   python git-cleanup.py --help              # 查看帮助"
echo "   python git-cleanup.py --dry-run           # 预览模式"
echo "   python git-cleanup.py --interactive       # 交互模式"
echo "   python git-cleanup.py --files .DS_Store   # 清理特定文件"
echo ""
echo "Author: 安枫的叶"
echo "========================================"
