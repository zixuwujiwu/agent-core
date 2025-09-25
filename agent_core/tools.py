"""
内部工具模型定义和实现

本模块定义了子图 Agent 将使用的内部工具的数据模型和实现。
使用 Pydantic 进行数据验证和类型检查。
"""

import subprocess
import shlex
from typing import Optional, List
from pydantic import BaseModel, Field


class ExecuteBash(BaseModel):
    """执行 bash 命令的工具
    
    这个工具允许子 Agent 执行系统命令来完成任务，
    如列出文件、读取文档内容等。
    """
    command: str = Field(
        ..., 
        description="要执行的 bash 命令",
        min_length=1,
        max_length=1000
    )


class AskUser(BaseModel):
    """向用户提问并等待输入的工具
    
    当子 Agent 需要额外信息或澄清时，可以使用此工具
    向用户提问。这将触发 LangGraph 的中断机制。
    """
    question: str = Field(
        ..., 
        description="要向用户提出的问题",
        min_length=1,
        max_length=500
    )


# 安全命令白名单（PoC 版本，生产环境需要更严格的限制）
ALLOWED_COMMANDS = {
    'ls', 'dir', 'pwd', 'cd', 'cat', 'type', 'echo', 'find', 'grep', 'head', 'tail',
    'wc', 'sort', 'uniq', 'cut', 'awk', 'sed', 'tr', 'mkdir', 'rmdir', 'touch',
    'cp', 'copy', 'mv', 'move', 'rm', 'del', 'chmod', 'chown', 'file', 'stat',
    'which', 'where', 'whoami', 'hostname', 'date', 'time', 'ps', 'top', 'df', 'du'
}

# 危险命令黑名单
FORBIDDEN_PATTERNS = [
    'rm -rf', 'del /s', 'format', 'fdisk', 'mkfs', 'dd if=', 'shutdown', 'reboot',
    'halt', 'poweroff', 'init 0', 'init 6', 'sudo', 'su ', 'passwd', 'useradd',
    'userdel', 'groupadd', 'groupdel', 'chmod 777', 'chown root', '> /dev/',
    'curl', 'wget', 'nc', 'netcat', 'telnet', 'ssh', 'scp', 'rsync'
]


def execute_bash_tool(command: str) -> str:
    """执行 bash 命令的工具实现
    
    Args:
        command: 要执行的命令
        
    Returns:
        格式化的执行结果字符串
        
    Raises:
        ValueError: 如果命令不安全或格式错误
        subprocess.TimeoutExpired: 如果命令执行超时
    """
    # 安全检查
    if not _is_command_safe(command):
        return f"❌ 安全错误: 命令 '{command}' 被拒绝，可能包含危险操作"
    
    try:
        # 解析命令
        if command.strip().startswith(('ls', 'dir')):
            # Windows 兼容性：将 ls 转换为 dir
            if command.strip().startswith('ls'):
                command = command.replace('ls', 'dir', 1)
        
        # 执行命令
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,  # 30秒超时
            encoding='utf-8',
            errors='replace'
        )
        
        # 格式化输出
        output = _format_command_output(command, result)
        return output
        
    except subprocess.TimeoutExpired:
        return f"⏰ 超时错误: 命令 '{command}' 执行超过30秒，已终止"
    except Exception as e:
        return f"❌ 执行错误: 命令 '{command}' 执行失败: {str(e)}"


def _is_command_safe(command: str) -> bool:
    """检查命令是否安全
    
    Args:
        command: 要检查的命令
        
    Returns:
        True 如果命令安全，False 否则
    """
    command_lower = command.lower().strip()
    
    # 检查黑名单模式
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in command_lower:
            return False
    
    # 检查白名单（简化版本）
    first_word = command_lower.split()[0] if command_lower.split() else ""
    if first_word not in ALLOWED_COMMANDS:
        # 允许一些特殊情况
        if not (command_lower.startswith('echo ') or 
                command_lower.startswith('type ') or
                command_lower.startswith('cat ')):
            return False
    
    return True


def _format_command_output(command: str, result: subprocess.CompletedProcess) -> str:
    """格式化命令输出
    
    Args:
        command: 执行的命令
        result: subprocess 执行结果
        
    Returns:
        格式化的输出字符串
    """
    output_lines = []
    output_lines.append(f"🔧 执行命令: {command}")
    output_lines.append(f"📊 返回码: {result.returncode}")
    
    if result.stdout:
        # 限制输出大小
        stdout = result.stdout
        if len(stdout) > 2000:
            stdout = stdout[:2000] + "\n... (输出被截断，超过2000字符)"
        output_lines.append(f"📤 标准输出:\n{stdout}")
    
    if result.stderr:
        # 限制错误输出大小
        stderr = result.stderr
        if len(stderr) > 1000:
            stderr = stderr[:1000] + "\n... (错误输出被截断，超过1000字符)"
        output_lines.append(f"⚠️ 错误输出:\n{stderr}")
    
    if not result.stdout and not result.stderr:
        output_lines.append("ℹ️ 命令执行完成，无输出")
    
    return "\n".join(output_lines)


def ask_user_tool(question: str) -> str:
    """向用户提问的工具实现
    
    注意：这个工具会触发 LangGraph 的中断机制，
    实际实现需要在 LangGraph 的上下文中使用。
    
    Args:
        question: 要向用户提出的问题
        
    Returns:
        用户回答的占位符（实际实现中会被中断机制处理）
    """
    # 在 PoC 中，我们返回一个占位符
    # 在实际的 LangGraph 实现中，这会触发中断
    return f"🔄 等待用户输入: {question}\n(在实际实现中，这里会暂停执行等待用户回答)"

