"""
数据模型定义

这个模块定义了系统中使用的各种数据模型。
"""

from pydantic import BaseModel
from typing import Literal


class TaskResult(BaseModel):
    """任务执行的结构化结果"""
    status: Literal["completed", "failed", "in_progress"]
    result: str


class TaskInput(BaseModel):
    """任务执行的输入参数"""
    task_description: str
    task_guidance: str | None = None
