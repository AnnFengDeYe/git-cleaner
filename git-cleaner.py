#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Git Cleaner
Author: 安枫的叶
Description: 清理 Git 仓库中不需要的文件
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import List, Set, Tuple, Dict
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich import print as rprint

console = Console()

# 默认的文件模式（当配置文件不存在时使用）
DEFAULT_PATTERNS = {
    'macOS': ['.DS_Store', '._*', '.AppleDouble', '.LSOverride'],
    'Windows': ['Thumbs.db', 'ehthumbs.db', 'Desktop.ini'],
    'Python': ['__pycache__/', '*.pyc', '*.pyo', '*.pyd'],
    'Node.js': ['node_modules/', '.npm'],
    'IDE': ['.vscode/', '.idea/', '*.swp', '*.swo'],
    'Build': ['dist/', 'build/', '*.egg-info/'],
    'Custom': [],  # 用户自定义模式
}


def load_config(config_path: str = None) -> Dict[str, list]:
    """加载配置文件
    
    Args:
        config_path: 配置文件路径，如果为 None 则查找默认位置
    
    Returns:
        文件模式字典
    """
    # 默认配置文件路径
    if config_path is None:
        # 先尝试当前目录
        config_path = Path('cleaner-config.json')
        if not config_path.exists():
            # 再尝试脚本所在目录
            script_dir = Path(__file__).parent
            config_path = script_dir / 'cleaner-config.json'
    else:
        config_path = Path(config_path)
    
    # 如果配置文件存在，读取它
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                patterns = config.get('patterns', {})
                if patterns:
                    console.print(f"[green]✓ 已加载配置文件: {config_path.resolve()}[/green]")
                    return patterns
        except json.JSONDecodeError as e:
            console.print(f"[yellow]⚠ 配置文件格式错误: {e}，使用默认配置[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ 读取配置文件失败: {e}，使用默认配置[/yellow]")
    
    # 使用默认配置
    return DEFAULT_PATTERNS


class GitCleaner:
    """Git 清理工具类"""
    
    def __init__(self, repo_path: str = '.', config_path: str = None):
        self.repo_path = Path(repo_path).resolve()
        self.console = Console()
        self.patterns = load_config(config_path)
        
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
        for category, patterns in self.patterns.items():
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
    
    def scan_untracked_unwanted_files(self) -> dict:
        """扫描本地存在但未被 Git 跟踪的不需要文件"""
        import glob
        
        untracked_files = {}
        
        # 获取所有未跟踪的文件
        try:
            result = subprocess.run(
                ['git', 'ls-files', '--others', '--exclude-standard'],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            untracked_list = result.stdout.strip().split('\n') if result.stdout.strip() else []
        except subprocess.CalledProcessError:
            untracked_list = []
        
        # 也扫描本地文件系统（包括被 .gitignore 忽略的）
        for category, patterns in self.patterns.items():
            matches = []
            
            for pattern in patterns:
                # 对于目录模式
                if pattern.endswith('/'):
                    dir_pattern = pattern.rstrip('/')
                    for root, dirs, files in os.walk(self.repo_path):
                        for d in dirs:
                            if d == dir_pattern or d.startswith(dir_pattern):
                                rel_path = os.path.relpath(os.path.join(root, d), self.repo_path)
                                if rel_path not in untracked_list:
                                    # 检查是否在 .gitignore 中但仍存在于本地
                                    matches.append(rel_path)
                
                # 对于文件模式
                elif pattern.startswith('*.'):
                    ext = pattern[1:]
                    for root, dirs, files in os.walk(self.repo_path):
                        # 跳过 .git 目录
                        if '.git' in root:
                            continue
                        for f in files:
                            if f.endswith(ext):
                                rel_path = os.path.relpath(os.path.join(root, f), self.repo_path)
                                if rel_path in untracked_list or self._is_ignored(rel_path):
                                    matches.append(rel_path)
                
                # 对于精确文件名
                else:
                    for root, dirs, files in os.walk(self.repo_path):
                        if '.git' in root:
                            continue
                        for f in files:
                            if f == pattern or pattern in f:
                                rel_path = os.path.relpath(os.path.join(root, f), self.repo_path)
                                if rel_path in untracked_list or self._is_ignored(rel_path):
                                    matches.append(rel_path)
            
            if matches:
                untracked_files[category] = list(set(matches))
        
        return untracked_files
    
    def _is_ignored(self, filepath: str) -> bool:
        """检查文件是否被 .gitignore 忽略"""
        try:
            result = subprocess.run(
                ['git', 'check-ignore', filepath],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False
    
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
                    capture_output=True
                )
            except subprocess.CalledProcessError:
                # 文件可能已经被删除，忽略错误
                pass
        
        return True
    
    def delete_local_files(self, files: List[str]) -> bool:
        """删除本地文件系统中的文件"""
        import shutil
        
        deleted_count = 0
        failed_files = []
        
        self.console.print(f"[yellow]正在删除本地文件...[/yellow]")
        
        for file in files:
            file_path = self.repo_path / file
            try:
                if file_path.is_file():
                    file_path.unlink()
                    deleted_count += 1
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
                    deleted_count += 1
            except Exception as e:
                failed_files.append(f"{file} ({e})")
        
        if deleted_count > 0:
            self.console.print(f"[green]✓ 已删除 {deleted_count} 个本地文件/目录[/green]")
        
        if failed_files:
            self.console.print(f"[yellow]⚠ 以下文件删除失败:[/yellow]")
            for f in failed_files:
                self.console.print(f"  - {f}")
        
        return deleted_count > 0
    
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
                f.write('\n# Added by Git Cleaner (安枫的叶)\n')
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
                ['git', 'commit', '-m', 'chore: 清理不需要的文件并更新 .gitignore (Git Cleaner)'],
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
@click.option('--config', default=None, help='指定配置文件路径 (默认: cleaner-config.json)')
@click.option('--interactive', '-i', is_flag=True, help='交互式选择要清理的文件')
@click.option('--dry-run', is_flag=True, help='预览模式，不执行实际操作')
@click.option('--all', 'clean_all', is_flag=True, help='清理所有检测到的文件')
@click.option('--files', multiple=True, help='指定要清理的文件')
def main(repo, config, interactive, dry_run, clean_all, files):
    """
    Git Cleaner - 清理 Git 仓库中的不需要的文件
    
    Author: 安枫的叶
    """
    console.print(Panel.fit(
        "[bold cyan]Git Cleaner[/bold cyan]\n[dim]Author: 安枫的叶[/dim]",
        border_style="blue"
    ))
    
    tool = GitCleaner(repo, config)
    
    # 检查是否为 Git 仓库
    if not tool.check_git_repo():
        sys.exit(1)
    
    # 扫描文件
    found_files = tool.scan_unwanted_files()
    tool.display_scan_results(found_files)
    
    # 收集要清理的文件和模式
    files_to_clean = []
    patterns_to_ignore = set()
    
    if found_files:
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
                # 不 return，继续扫描本地文件
        
        if files_to_clean:
            # 预览模式
            if dry_run:
                console.print("\n[bold yellow]预览模式 - 将要清理的文件:[/bold yellow]")
                for f in files_to_clean:
                    console.print(f"  - {f}")
                console.print(f"\n[bold yellow]将要添加到 .gitignore 的模式:[/bold yellow]")
                for p in patterns_to_ignore:
                    console.print(f"  - {p}")
                # 不 return，继续扫描本地文件
            else:
                # 确认操作
                console.print(f"\n[bold red]警告: 即将从 Git 移除 {len(files_to_clean)} 个文件[/bold red]")
                if not Confirm.ask("是否继续？"):
                    console.print("[yellow]已取消操作[/yellow]")
                    # 不 return，继续扫描本地文件
                else:
                    # 创建备份
                    if not tool.create_backup_branch():
                        if not Confirm.ask("创建备份失败，是否继续？"):
                            # 不 return，继续扫描本地文件
                            pass
                        else:
                            # 执行清理
                            tool.remove_files_from_git(files_to_clean)
                            tool.update_gitignore(patterns_to_ignore)
                            tool.commit_changes()
                            console.print("\n[bold green]✓ 清理完成！[/bold green]")
                    else:
                        # 执行清理
                        tool.remove_files_from_git(files_to_clean)
                        tool.update_gitignore(patterns_to_ignore)
                        tool.commit_changes()
                        console.print("\n[bold green]✓ 清理完成！[/bold green]")
    
    # 扫描未跟踪的垃圾文件
    console.print("\n[yellow]正在扫描本地未跟踪的垃圾文件...[/yellow]")
    untracked_unwanted = tool.scan_untracked_unwanted_files()
    
    # 合并所有未跟踪的文件
    all_untracked_files = []
    for files_list in untracked_unwanted.values():
        all_untracked_files.extend(files_list)
    all_untracked_files = list(set(all_untracked_files))
    
    # 处理本地文件
    if files_to_clean or all_untracked_files:
        console.print("\n[bold cyan]本地文件处理:[/bold cyan]")
        
        if files_to_clean:
            console.print(f"[dim]{len(files_to_clean)} 个文件已从 Git 索引中移除，但仍保留在本地文件系统中[/dim]")
        
        # 显示未跟踪的垃圾文件
        if all_untracked_files:
            console.print(f"\n[bold yellow]ℹ️  发现 {len(all_untracked_files)} 个未被 Git 跟踪的垃圾文件:[/bold yellow]")
            
            # 按类别显示
            for category, files_list in untracked_unwanted.items():
                if files_list:
                    console.print(f"\n[cyan]{category}:[/cyan]")
                    for f in files_list[:5]:  # 最多显示5个
                        console.print(f"  - {f}")
                    if len(files_list) > 5:
                        console.print(f"  [dim]... 还有 {len(files_list) - 5} 个文件[/dim]")
            
            # 合并到要删除的文件列表
            combined_files = files_to_clean + all_untracked_files
            
            if files_to_clean:
                console.print(f"\n[dim]总计: {len(files_to_clean)} 个已跟踪 + {len(all_untracked_files)} 个未跟踪 = {len(combined_files)} 个文件[/dim]")
        else:
            console.print("\n[green]✓ 未发现未跟踪的垃圾文件[/green]")
            combined_files = files_to_clean
        
        if combined_files:
            if Confirm.ask("\n是否删除这些本地文件？", default=False):
                # 显示警告
                console.print("\n[bold red]⚠️  警告: 此操作将永久删除本地文件！[/bold red]")
                if Confirm.ask("确认删除本地文件？", default=False):
                    tool.delete_local_files(combined_files)
                else:
                    console.print("[yellow]已取消删除本地文件[/yellow]")
            else:
                console.print("[green]✓ 已保留本地文件[/green]")
    else:
        console.print("\n[green]✓ 未发现需要处理的本地文件[/green]")
    
    console.print("\n[bold yellow]后续操作:[/bold yellow]")
    console.print("1. 检查更改: git status")
    console.print("2. 推送到远程仓库: git push origin <branch-name>")
    console.print("3. [red]如果需要清理历史记录，考虑使用 git filter-repo[/red]")
    console.print("\n[dim]注意: 如果是共享仓库，团队成员可能需要重新克隆[/dim]")


if __name__ == '__main__':
    main()
