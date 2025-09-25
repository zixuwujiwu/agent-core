"""
子图内部工具定义

这个模块定义了子图Agent将使用的内部工具的数据模型。
这些工具包括执行bash命令和向用户提问的能力。
"""

import subprocess
import shlex
from typing import Optional
from pydantic import BaseModel, Field


class ExecuteBash(BaseModel):
    """执行bash命令的工具模型"""
    command: str = Field(..., description="要执行的bash命令")


class AskUser(BaseModel):
    """向用户提问并等待输入的工具模型"""
    question: str = Field(..., description="要向用户提出的问题")


# 安全配置
MAX_OUTPUT_SIZE = 10000  # 最大输出大小（字符）
COMMAND_TIMEOUT = 30  # 命令超时时间（秒）

# 危险命令黑名单（PoC版本，生产环境需要更严格的限制）
DANGEROUS_COMMANDS = {
    'rm', 'del', 'format', 'fdisk', 'mkfs', 'dd', 'shutdown', 'reboot',
    'halt', 'poweroff', 'init', 'killall', 'pkill', 'kill', 'sudo',
    'su', 'passwd', 'chmod', 'chown', 'chgrp', 'mount', 'umount'
}


def execute_bash_tool(command: str) -> str:
    """
    执行bash命令的工具函数
    
    Args:
        command: 要执行的bash命令
        
    Returns:
        命令的输出结果
        
    Note:
        这是一个PoC实现，生产环境需要更严格的安全措施
    """
    try:
        # 安全检查：检查命令是否包含危险操作
        command_lower = command.lower().strip()
        first_word = command_lower.split()[0] if command_lower.split() else ""
        
        if first_word in DANGEROUS_COMMANDS:
            return f"❌ 安全警告：命令 '{first_word}' 被阻止执行。这是为了安全考虑。"
        
        # 使用shlex安全解析命令
        try:
            parsed_command = shlex.split(command)
        except ValueError as e:
            return f"❌ 命令解析错误: {e}"
        
        # 执行命令
        # 在Windows上，某些命令需要通过shell执行
        use_shell = False
        if len(parsed_command) > 0 and parsed_command[0] in ['dir', 'echo', 'type', 'copy', 'move', 'del']:
            use_shell = True
        
        result = subprocess.run(
            parsed_command,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT,
            shell=use_shell
        )
        
        # 构建输出结果
        output_parts = []
        
        if result.stdout:
            stdout_output = result.stdout[:MAX_OUTPUT_SIZE]
            if len(result.stdout) > MAX_OUTPUT_SIZE:
                stdout_output += "\n... (输出被截断)"
            output_parts.append(f"标准输出:\n{stdout_output}")
        
        if result.stderr:
            stderr_output = result.stderr[:MAX_OUTPUT_SIZE]
            if len(result.stderr) > MAX_OUTPUT_SIZE:
                stderr_output += "\n... (错误输出被截断)"
            output_parts.append(f"错误输出:\n{stderr_output}")
        
        if not output_parts:
            output_parts.append("命令执行完成，无输出")
        
        # 添加返回码信息
        output_parts.append(f"返回码: {result.returncode}")
        
        return "\n".join(output_parts)
        
    except subprocess.TimeoutExpired:
        return f"❌ 命令执行超时（超过{COMMAND_TIMEOUT}秒）"
    except FileNotFoundError:
        return f"❌ 命令未找到: {command.split()[0] if command.split() else command}"
    except Exception as e:
        return f"❌ 命令执行失败: {str(e)}"


def ask_user_tool(question: str) -> str:
    """
    向用户提问的工具函数
    
    Args:
        question: 要向用户提出的问题
        
    Returns:
        用户的回答
        
    Note:
        这个函数将触发LangGraph的中断机制，暂停图的执行
    """
    # 触发中断，暂停图的执行
    # 使用自定义异常来模拟中断机制
    class UserInterrupt(Exception):
        def __init__(self, question):
            self.question = question
            super().__init__(f"USER_INTERRUPT: {question}")
    
    raise UserInterrupt(question)
