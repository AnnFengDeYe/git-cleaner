#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Git Cleanup Tool
Author: 安枫的叶
Description: 清理 Git 仓库中不需要的文件
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import List, Set, Tuple
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich import print as rprint

console = Console()

# 常见需要清理的文件模式
COMMON_PATTERNS = {
    'macOS': ['.DS_Store', '._*', '.AppleDouble', '.LSOverride'],
    'Windows': ['Thumbs.db', 'ehthumbs.db', 'Desktop.ini'],
    'Python': ['__pycache__/', '*.pyc', '*.pyo', '*.pyd'],
    'Node.js': ['node_modules/', '.npm'],
    'IDE': ['.vscode/', '.idea/', '*.swp', '*.swo'],
    'Build': ['dist/', 'build/', '*.egg-info/'],
}


class GitCleanupTool:
    """Git 清理工具类"""
    
    def __init__(self, repo_path: str = '.'):
        self.repo_path = Path(repo_path).resolve()
        self.console = Console()
        
    def check_git_repo(self) -> bool:
        """检查是否为有效的 Git 仓库"""
        git_dir = self.repo_path / '.git'
        if not git_dir.exists():
            self.console.print(f"[red]错误: {self.repo_path} 不是一个 Git 仓库[/red]")
            return False
        return True
    
    def scan_unwanted_files(self) -> dict:
        """扫描 Git 仓库中已提交的不需要的文件"""
        self.console.print("[yellow]正在扫描 Git 仓库...[/yellow]")
        
        found_files = {}
        
        # 获取所有已跟踪的文件
        try:
            result = subprocess.run(
                ['git', 'ls-files'],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            tracked_files = result.stdout.strip().split('\n')
        except subprocess.CalledProcessError as e:
            self.console.print(f"[red]获取文件列表失败: {e}[/red]")
            return {}
        
        # 检查每个模式
        for category, patterns in COMMON_PATTERNS.items():
            matches = []
            for pattern in patterns:
                for file in tracked_files:
                    if self._match_pattern(file, pattern):
                        matches.append(file)
            
            if matches:
                found_files[category] = {
                    'patterns': patterns,
                    'files': list(set(matches))
                }
        
        return found_files
    
    def _match_pattern(self, filepath: str, pattern: str) -> bool:
        """简单的模式匹配"""
        if pattern.endswith('/'):
            # 目录匹配
            return pattern.rstrip('/') in filepath.split('/')
        elif pattern.startswith('*.'):
            # 扩展名匹配
            ext = pattern[1:]
            return filepath.endswith(ext)
        elif pattern.startswith('._'):
            # 前缀匹配
            return os.path.basename(filepath).startswith('._')
        else:
            # 精确匹配
            return pattern in filepath or os.path.basename(filepath) == pattern
    
    def display_scan_results(self, found_files: dict) -> None:
        """显示扫描结果"""
        if not found_files:
            self.console.print("[green]✓ 未发现需要清理的文件[/green]")
            return
        
        table = Table(title="发现的不需要的文件", show_header=True, header_style="bold magenta")
        table.add_column("类别", style="cyan", width=15)
        table.add_column("文件数量", justify="right", style="yellow", width=10)
        table.add_column("示例文件", style="white", width=50)
        
        for category, data in found_files.items():
            files = data['files']
            examples = ', '.join(files[:3])
            if len(files) > 3:
                examples += f' ... (共{len(files)}个)'
            table.add_row(category, str(len(files)), examples)
        
        self.console.print(table)
    
    def create_backup_branch(self) -> bool:
        """创建备份分支"""
        import datetime
        backup_name = f"backup-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        try:
            subprocess.run(
                ['git', 'branch', backup_name],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            self.console.print(f"[green]✓ 已创建备份分支: {backup_name}[/green]")
            return True
        except subprocess.CalledProcessError as e:
            self.console.print(f"[red]创建备份分支失败: {e}[/red]")
            return False
    
    def remove_files_from_git(self, files: List[str]) -> bool:
        """从 Git 仓库中移除文件但保留本地副本"""
        self.console.print(f"[yellow]正在从 Git 移除 {len(files)} 个文件...[/yellow]")
        
        for file in files:
            try:
                # 使用 git rm --cached 只从索引中删除，保留工作目录中的文件
                subprocess.run(
                    ['git', 'rm', '--cached', '-r', file],
                    cwd=self.repo_path,
                    check=True,
                    capture_output=True,
                    stderr=subprocess.STDOUT
                )
            except subprocess.CalledProcessError:
                # 文件可能已经被删除，忽略错误
                pass
        
        return True
    
    def update_gitignore(self, patterns: Set[str]) -> bool:
        """更新 .gitignore 文件"""
        gitignore_path = self.repo_path / '.gitignore'
        
        # 读取现有内容
        existing_patterns = set()
        if gitignore_path.exists():
            with open(gitignore_path, 'r', encoding='utf-8') as f:
                existing_patterns = set(line.strip() for line in f if line.strip() and not line.startswith('#'))
        
        # 添加新模式
        new_patterns = patterns - existing_patterns
        
        if new_patterns:
            with open(gitignore_path, 'a', encoding='utf-8') as f:
                f.write('\n# Added by git-cleanup-tool (安枫的叶)\n')
                for pattern in sorted(new_patterns):
                    f.write(f'{pattern}\n')
            
            self.console.print(f"[green]✓ 已更新 .gitignore，添加了 {len(new_patterns)} 个模式[/green]")
            return True
        else:
            self.console.print("[green]✓ .gitignore 已包含所有模式[/green]")
            return False
    
    def commit_changes(self) -> bool:
        """提交更改"""
        try:
            subprocess.run(
                ['git', 'add', '.gitignore'],
                cwd=self.repo_path,
                check=True
            )
            
            subprocess.run(
                ['git', 'commit', '-m', 'chore: 清理不需要的文件并更新 .gitignore'],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            self.console.print("[green]✓ 已提交更改[/green]")
            return True
        except subprocess.CalledProcessError as e:
            if 'nothing to commit' in str(e.stderr):
                self.console.print("[yellow]没有需要提交的更改[/yellow]")
                return True
            self.console.print(f"[red]提交失败: {e}[/red]")
            return False


@click.command()
@click.option('--repo', default='.', help='Git 仓库路径')
@click.option('--interactive', '-i', is_flag=True, help='交互式选择要清理的文件')
@click.option('--dry-run', is_flag=True, help='预览模式，不执行实际操作')
@click.option('--all', 'clean_all', is_flag=True, help='清理所有检测到的文件')
@click.option('--files', multiple=True, help='指定要清理的文件')
def main(repo, interactive, dry_run, clean_all, files):
    """
    Git Cleanup Tool - 清理 Git 仓库中的不需要的文件
    
    Author: 安枫的叶
    """
    console.print(Panel.fit(
        "[bold cyan]Git Cleanup Tool[/bold cyan]\n[dim]Author: 安枫的叶[/dim]",
        border_style="blue"
    ))
    
    tool = GitCleanupTool(repo)
    
    # 检查是否为 Git 仓库
    if not tool.check_git_repo():
        sys.exit(1)
    
    # 扫描文件
    found_files = tool.scan_unwanted_files()
    tool.display_scan_results(found_files)
    
    if not found_files:
        return
    
    # 收集要清理的文件和模式
    files_to_clean = []
    patterns_to_ignore = set()
    
    if files:
        # 使用命令行指定的文件
        files_to_clean = list(files)
        patterns_to_ignore = set(files)
    elif clean_all:
        # 清理所有检测到的文件
        for data in found_files.values():
            files_to_clean.extend(data['files'])
            patterns_to_ignore.update(data['patterns'])
    elif interactive:
        # 交互式选择
        console.print("\n[bold]请选择要清理的类别:[/bold]")
        for category, data in found_files.items():
            if Confirm.ask(f"清理 {category} 类别的文件？"):
                files_to_clean.extend(data['files'])
                patterns_to_ignore.update(data['patterns'])
    else:
        # 默认询问
        if Confirm.ask("\n是否清理所有检测到的文件？"):
            for data in found_files.values():
                files_to_clean.extend(data['files'])
                patterns_to_ignore.update(data['patterns'])
        else:
            console.print("[yellow]已取消操作[/yellow]")
            return
    
    if not files_to_clean:
        console.print("[yellow]没有选择要清理的文件[/yellow]")
        return
    
    # 预览模式
    if dry_run:
        console.print("\n[bold yellow]预览模式 - 将要清理的文件:[/bold yellow]")
        for f in files_to_clean:
            console.print(f"  - {f}")
        console.print(f"\n[bold yellow]将要添加到 .gitignore 的模式:[/bold yellow]")
        for p in patterns_to_ignore:
            console.print(f"  - {p}")
        return
    
    # 确认操作
    console.print(f"\n[bold red]警告: 即将从 Git 移除 {len(files_to_clean)} 个文件[/bold red]")
    if not Confirm.ask("是否继续？"):
        console.print("[yellow]已取消操作[/yellow]")
        return
    
    # 创建备份
    if not tool.create_backup_branch():
        if not Confirm.ask("创建备份失败，是否继续？"):
            return
    
    # 执行清理
    tool.remove_files_from_git(files_to_clean)
    tool.update_gitignore(patterns_to_ignore)
    tool.commit_changes()
    
    # 显示后续操作提示
    console.print("\n[bold green]✓ 清理完成！[/bold green]")
    console.print("\n[bold yellow]后续操作:[/bold yellow]")
    console.print("1. 检查更改: git status")
    console.print("2. 推送到远程仓库: git push origin <branch-name>")
    console.print("3. [red]如果需要清理历史记录，考虑使用 git filter-repo[/red]")
    console.print("\n[dim]注意: 如果是共享仓库，团队成员可能需要重新克隆[/dim]")


if __name__ == '__main__':
    main()
