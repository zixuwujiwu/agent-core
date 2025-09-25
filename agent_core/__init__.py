"""
Agent Core - LangGraph 子图即工具技术验证项目

这个包包含了实现"子图即工具"概念的核心组件。
"""

# 导入核心功能
from .models import TaskResult, TaskInput
from .subgraph import create_subgraph_agent, run_subgraph_task
from .tools import execute_bash_tool, ask_user_tool
from .encapsulation import (
    create_delegated_task_executor_tool,
    create_streaming_delegated_task_executor_tool,
    create_simple_delegated_task_executor_tool
)

__all__ = [
    # 数据模型
    "TaskResult",
    "TaskInput",
    
    # 子图功能
    "create_subgraph_agent",
    "run_subgraph_task",
    
    # 工具功能
    "execute_bash_tool",
    "ask_user_tool",
    
    # 封装功能
    "create_delegated_task_executor_tool",
    "create_streaming_delegated_task_executor_tool",
    "create_simple_delegated_task_executor_tool",
]

