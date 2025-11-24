#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Git Cleaner Purge - 从 Git 历史中彻底删除文件
Author: 安枫的叶
Description: 危险操作！从所有分支的历史中彻底删除指定文件
Warning: 此操作不可逆，会重写 Git 历史
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path
from typing import List, Dict, Tuple
from datetime import datetime
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Confirm, Prompt
from rich import print as rprint

console = Console()


class GitHistoryPurger:
    """Git 历史清理工具类 - 彻底删除文件"""
    
    def __init__(self, repo_path: str = '.', config_path: str = None):
        self.repo_path = Path(repo_path).resolve()
        self.console = Console()
        self.config = self._load_config(config_path)
        self.backup_path = None
        
    def _load_config(self, config_path: str = None) -> Dict:
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent / 'purge-config.json'
        else:
            config_path = Path(config_path)
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.console.print(f"[green]✓ 已加载配置文件: {config_path.resolve()}[/green]")
                    return config
            except Exception as e:
                self.console.print(f"[yellow]⚠ 读取配置文件失败: {e}[/yellow]")
        
        return {
            "files_to_purge": [],
            "patterns_to_purge": [],
            "settings": {
                "require_clean_workdir": True,
                "create_backup": True,
                "backup_suffix": "backup-purge",
                "use_filter_repo": True,
                "force_gc": True
            }
        }
    
    def check_git_repo(self) -> bool:
        """检查是否为有效的 Git 仓库"""
        git_dir = self.repo_path / '.git'
        if not git_dir.exists():
            self.console.print(f"[red]错误: {self.repo_path} 不是一个 Git 仓库[/red]")
            return False
        return True
    
    def check_workdir_clean(self) -> bool:
        """检查工作目录是否干净"""
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            if result.stdout.strip():
                self.console.print("[red]✗ 工作目录不干净，存在未提交的更改[/red]")
                self.console.print("[yellow]请先提交或暂存所有更改后再执行此操作[/yellow]")
                return False
            
            return True
        except subprocess.CalledProcessError:
            return False
    
    def get_all_branches(self) -> List[str]:
        """获取所有分支列表"""
        try:
            result = subprocess.run(
                ['git', 'branch', '-a'],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            branches = []
            for line in result.stdout.strip().split('\n'):
                branch = line.strip().lstrip('* ').strip()
                if branch and not branch.startswith('remotes/origin/HEAD'):
                    branches.append(branch)
            
            return branches
        except subprocess.CalledProcessError:
            return []
    
    def estimate_affected_commits(self, files: List[str]) -> int:
        """估算受影响的提交数"""
        try:
            affected = set()
            for file in files:
                result = subprocess.run(
                    ['git', 'log', '--all', '--oneline', '--', file],
                    cwd=self.repo_path,
                    capture_output=True,
                    text=True
                )
                commits = result.stdout.strip().split('\n')
                affected.update([c.split()[0] for c in commits if c])
            
            return len(affected)
        except:
            return 0
    
    def create_backup(self) -> bool:
        """创建完整仓库备份"""
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        suffix = self.config['settings'].get('backup_suffix', 'backup-purge')
        backup_name = f"{self.repo_path.name}.{suffix}-{timestamp}"
        self.backup_path = self.repo_path.parent / backup_name
        
        self.console.print(f"[yellow]正在创建完整备份...[/yellow]")
        
        try:
            # 使用 git clone --mirror 创建完整备份
            subprocess.run(
                ['git', 'clone', '--mirror', str(self.repo_path / '.git'), str(self.backup_path / '.git')],
                check=True,
                capture_output=True
            )
            
            self.console.print(f"[green]✓ 备份已保存到: {self.backup_path}[/green]")
            return True
        except subprocess.CalledProcessError as e:
            self.console.print(f"[red]✗ 创建备份失败: {e}[/red]")
            return False
    
    def check_filter_repo_available(self) -> bool:
        """检查 git-filter-repo 是否可用"""
        try:
            result = subprocess.run(
                ['git', 'filter-repo', '--version'],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def purge_with_filter_repo(self, files: List[str]) -> bool:
        """使用 git filter-repo 删除文件"""
        self.console.print("[yellow]正在使用 git filter-repo 重写历史...[/yellow]")
        
        try:
            # 构建 --path 参数
            args = ['git', 'filter-repo', '--force']
            for file in files:
                args.extend(['--path', file])
            args.append('--invert-paths')
            
            result = subprocess.run(
                args,
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.console.print("[green]✓ 历史重写完成[/green]")
                return True
            else:
                self.console.print(f"[red]✗ 历史重写失败: {result.stderr}[/red]")
                return False
                
        except Exception as e:
            self.console.print(f"[red]✗ 执行失败: {e}[/red]")
            return False
    
    def purge_with_filter_branch(self, files: List[str]) -> bool:
        """使用 git filter-branch 删除文件（备用方案）"""
        self.console.print("[yellow]正在使用 git filter-branch 重写历史（较慢）...[/yellow]")
        
        try:
            # 构建文件列表
            file_list = ' '.join([f'"{f}"' for f in files])
            
            # 使用 filter-branch 删除文件
            cmd = f'git filter-branch --force --index-filter "git rm -rf --cached --ignore-unmatch {file_list}" --prune-empty --tag-name-filter cat -- --all'
            
            result = subprocess.run(
                cmd,
                shell=True,
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.console.print("[green]✓ 历史重写完成[/green]")
                return True
            else:
                self.console.print(f"[red]✗ 历史重写失败: {result.stderr}[/red]")
                return False
                
        except Exception as e:
            self.console.print(f"[red]✗ 执行失败: {e}[/red]")
            return False
    
    def force_gc(self) -> bool:
        """强制垃圾回收"""
        self.console.print("[yellow]正在强制垃圾回收...[/yellow]")
        
        try:
            # 清理引用日志
            subprocess.run(
                ['git', 'reflog', 'expire', '--expire=now', '--all'],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            # 强制垃圾回收
            subprocess.run(
                ['git', 'gc', '--aggressive', '--prune=now'],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            self.console.print("[green]✓ 垃圾回收完成[/green]")
            return True
            
        except subprocess.CalledProcessError as e:
            self.console.print(f"[yellow]⚠ 垃圾回收失败: {e}[/yellow]")
            return False
    
    def get_repo_size(self) -> int:
        """获取仓库大小（字节）"""
        try:
            git_dir = self.repo_path / '.git'
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(git_dir):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    if os.path.exists(fp):
                        total_size += os.path.getsize(fp)
            return total_size
        except:
            return 0
    
    def format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f}{unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f}TB"
    
    def display_warning(self, files: List[str], branches: List[str], estimated_commits: int):
        """显示警告信息"""
        panel = Panel.fit(
            "[bold red]⚠️  危险操作：Git 历史清理模式[/bold red]\n"
            "[dim](author: 安枫的叶)[/dim]",
            border_style="red",
            title="Git Cleaner Purge"
        )
        self.console.print(panel)
        
        self.console.print("\n[bold red]将要从 Git 历史中彻底删除以下文件：[/bold red]")
        for file in files:
            self.console.print(f"  • [yellow]{file}[/yellow]")
        
        self.console.print(f"\n[bold]影响范围：[/bold]")
        self.console.print(f"  • 分支数：[cyan]{len(branches)}[/cyan]")
        self.console.print(f"  • 预估影响提交：[cyan]{estimated_commits}[/cyan] 个")
        
        self.console.print("\n[bold red]⚠️  警告：[/bold red]")
        self.console.print("  1. [red]此操作不可逆，将重写所有历史[/red]")
        self.console.print("  2. [red]团队成员需要重新克隆仓库[/red]")
        self.console.print("  3. [red]所有分支的哈希值将改变[/red]")
        self.console.print("  4. [red]已推送的历史需要强制推送覆盖[/red]")


@click.command()
@click.option('--repo', default='.', help='Git 仓库路径 (默认: 当前目录)')
@click.option('--config', default=None, help='配置文件路径 (默认: purge-config.json)')
@click.option('--files', multiple=True, help='要从历史中删除的文件路径')
@click.option('--dry-run', is_flag=True, help='预览模式，不执行实际操作')
@click.option('--force', is_flag=True, help='跳过确认（危险！）')
def main(repo, config, files, dry_run, force):
    """
    Git Cleaner Purge - 从 Git 历史中彻底删除文件
    
    Author: 安枫的叶
    
    警告：这是一个危险操作，会重写 Git 历史！
    """
    
    purger = GitHistoryPurger(repo, config)
    
    # 检查是否为 Git 仓库
    if not purger.check_git_repo():
        sys.exit(1)
    
    # 获取要清理的文件列表
    files_to_purge = list(files) if files else purger.config.get('files_to_purge', [])
    
    if not files_to_purge:
        console.print("[yellow]没有指定要清理的文件[/yellow]")
        console.print("使用方法：")
        console.print("  --files <file1> --files <file2>  指定文件")
        console.print("  或在 purge-config.json 中配置 files_to_purge")
        sys.exit(0)
    
    # 获取仓库信息
    branches = purger.get_all_branches()
    estimated_commits = purger.estimate_affected_commits(files_to_purge)
    initial_size = purger.get_repo_size()
    
    # 显示警告信息
    purger.display_warning(files_to_purge, branches, estimated_commits)
    
    if dry_run:
        console.print("\n[bold yellow]预览模式 - 不会执行任何操作[/bold yellow]")
        sys.exit(0)
    
    # 第一次确认
    if not force:
        console.print()
        if not Confirm.ask("[bold red]是否继续？此操作不可逆[/bold red]", default=False):
            console.print("[yellow]已取消操作[/yellow]")
            sys.exit(0)
    
    # 第二次确认 - 要求输入确认文本
    if not force:
        confirmation = Prompt.ask(
            "\n[bold red]请输入 'DELETE HISTORY' 确认[/bold red]",
            default=""
        )
        
        if confirmation != "DELETE HISTORY":
            console.print("[yellow]确认失败，已取消操作[/yellow]")
            sys.exit(0)
    
    # 检查工作目录
    if purger.config['settings'].get('require_clean_workdir', True):
        if not purger.check_workdir_clean():
            sys.exit(1)
    
    # 创建备份
    if purger.config['settings'].get('create_backup', True):
        if not purger.create_backup():
            if not Confirm.ask("创建备份失败，是否继续？", default=False):
                sys.exit(1)
    
    # 执行历史清理
    console.print()
    success = False
    
    if purger.config['settings'].get('use_filter_repo', True):
        if purger.check_filter_repo_available():
            success = purger.purge_with_filter_repo(files_to_purge)
        else:
            console.print("[yellow]⚠ git-filter-repo 未安装，使用 filter-branch 替代[/yellow]")
            console.print("[dim]提示: 可以通过 'pip install git-filter-repo' 安装以获得更好性能[/dim]")
            success = purger.purge_with_filter_branch(files_to_purge)
    else:
        success = purger.purge_with_filter_branch(files_to_purge)
    
    if not success:
        console.print("[red]✗ 历史清理失败[/red]")
        sys.exit(1)
    
    # 强制垃圾回收
    if purger.config['settings'].get('force_gc', True):
        purger.force_gc()
    
    # 获取清理后的仓库大小
    final_size = purger.get_repo_size()
    size_saved = initial_size - final_size
    
    # 显示清理报告
    console.print("\n[bold green]✓ 清理完成！[/bold green]\n")
    
    table = Table(title="清理报告", show_header=True, header_style="bold cyan")
    table.add_column("项目", style="cyan")
    table.add_column("数值", style="yellow")
    
    table.add_row("删除文件数", str(len(files_to_purge)))
    table.add_row("影响提交数", str(estimated_commits))
    table.add_row("影响分支数", str(len(branches)))
    table.add_row("初始大小", purger.format_size(initial_size))
    table.add_row("清理后大小", purger.format_size(final_size))
    table.add_row("节省空间", f"{purger.format_size(size_saved)} ({size_saved / initial_size * 100:.1f}%)")
    if purger.backup_path:
        table.add_row("备份路径", str(purger.backup_path))
    
    console.print(table)
    
    # 后续操作指引
    console.print("\n[bold yellow]后续操作（重要！）：[/bold yellow]")
    console.print("1. 强制推送到远程仓库（覆盖历史）：")
    console.print("   [cyan]git push origin --force --all[/cyan]")
    console.print("   [cyan]git push origin --force --tags[/cyan]")
    console.print("\n2. 通知所有团队成员：")
    console.print("   [red]⚠️  仓库历史已重写，请重新克隆：[/red]")
    console.print("   [cyan]git clone <repo-url> new-folder[/cyan]")
    
    if purger.backup_path:
        console.print("\n3. 如需回滚，恢复备份：")
        console.print(f"   [cyan]rm -rf .git[/cyan]")
        console.print(f"   [cyan]cp -r {purger.backup_path}/.git .[/cyan]")


if __name__ == '__main__':
    main()
