"""
子图封装模块

这个模块实现了将子图封装为工具的功能，包括流式输出桥接。
"""

import json
from typing import Dict, Any, Iterator, AsyncIterator
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.runnables import Runnable

# 延迟导入以避免循环依赖
# from .subgraph import create_subgraph_agent
from .models import TaskResult, TaskInput


def create_delegated_task_executor_tool():
    """
    创建封装后的任务执行器工具
    
    Returns:
        封装后的LangChain工具
    """
    
    @tool
    def delegated_task_executor(task_description: str, task_guidance: str = None) -> str:
        """
        一个能够自主执行复杂任务的专家工具。
        
        当你需要完成一项具体、耗时的任务时，请调用它。
        这个工具能够理解任务描述，制定执行计划，使用内部工具完成任务，
        并在需要时向用户提问以获取更多信息。
        
        Args:
            task_description: 对需要完成任务的清晰、无歧义的描述
            task_guidance: 可选的任务指导或验收标准
            
        Returns:
            任务执行的结构化结果（JSON格式）
        """
        # 创建子图（延迟导入）
        from .subgraph import create_subgraph_agent
        app = create_subgraph_agent()
        
        # 初始状态
        initial_state = {
            "messages": [],
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        # 执行子图（配置检查点）
        config = {"configurable": {"thread_id": "encapsulation_test"}}
        result = app.invoke(initial_state, config=config)
        
        # 提取最终结果
        if isinstance(result, dict) and 'messages' in result:
            messages = result['messages']
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, 'content') and last_message.content:
                    content = str(last_message.content)
                    
                    # 尝试解析JSON格式的结果
                    try:
                        # 查找JSON格式的结果
                        if content.strip().startswith('{') and content.strip().endswith('}'):
                            json_result = json.loads(content.strip())
                            return json.dumps(json_result, ensure_ascii=False)
                        else:
                            # 如果不是JSON格式，包装成标准格式
                            task_result = TaskResult(
                                status="completed",
                                result=content
                            )
                            return task_result.model_dump_json()
                    except json.JSONDecodeError:
                        # 如果解析失败，包装成标准格式
                        task_result = TaskResult(
                            status="completed",
                            result=content
                        )
                        return task_result.model_dump_json()
        
        # 如果没有找到结果，返回默认格式
        task_result = TaskResult(
            status="failed",
            result="任务执行失败，未找到有效结果"
        )
        return task_result.model_dump_json()
    
    return delegated_task_executor


def create_streaming_delegated_task_executor_tool():
    """
    创建支持流式输出的任务执行器工具
    
    Returns:
        支持流式输出的封装工具
    """
    
    class StreamingDelegatedTaskExecutor:
        """支持流式输出的任务执行器"""
        
        def __init__(self):
            self.name = "delegated_task_executor"
            self.description = """一个能够自主执行复杂任务的专家工具。
            
当你需要完成一项具体、耗时的任务时，请调用它。
这个工具能够理解任务描述，制定执行计划，使用内部工具完成任务，
并在需要时向用户提问以获取更多信息。"""
        
        def invoke(self, input_data: Dict[str, Any]) -> str:
            """同步调用方法"""
            task_description = input_data.get("task_description", "")
            task_guidance = input_data.get("task_guidance")
            
            # 创建子图（延迟导入）
            from .subgraph import create_subgraph_agent
            app = create_subgraph_agent()
            
            # 初始状态
            initial_state = {
                "messages": [],
                "task_description": task_description,
                "task_guidance": task_guidance
            }
            
            # 执行子图
            result = app.invoke(initial_state)
            
            # 提取最终结果
            return self._extract_result(result)
        
        def stream(self, input_data: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
            """流式调用方法"""
            task_description = input_data.get("task_description", "")
            task_guidance = input_data.get("task_guidance")
            
            # 创建子图（延迟导入）
            from .subgraph import create_subgraph_agent
            app = create_subgraph_agent()
            
            # 初始状态
            initial_state = {
                "messages": [],
                "task_description": task_description,
                "task_guidance": task_guidance
            }
            
            # 流式执行子图（配置检查点）
            config = {"configurable": {"thread_id": "streaming_test"}}
            for chunk in app.stream(initial_state, config=config):
                # 转发子图的事件流
                yield chunk
            
            # 最后返回最终结果
            final_result = app.invoke(initial_state, config=config)
            result_json = self._extract_result(final_result)
            
            # 返回最终结果
            yield {
                "final_result": result_json
            }
        
        def _extract_result(self, result: Dict[str, Any]) -> str:
            """提取最终结果"""
            if isinstance(result, dict) and 'messages' in result:
                messages = result['messages']
                if messages:
                    last_message = messages[-1]
                    if hasattr(last_message, 'content') and last_message.content:
                        content = str(last_message.content)
                        
                        # 尝试解析JSON格式的结果
                        try:
                            if content.strip().startswith('{') and content.strip().endswith('}'):
                                json_result = json.loads(content.strip())
                                return json.dumps(json_result, ensure_ascii=False)
                            else:
                                # 如果不是JSON格式，包装成标准格式
                                task_result = TaskResult(
                                    status="completed",
                                    result=content
                                )
                                return task_result.model_dump_json()
                        except json.JSONDecodeError:
                            # 如果解析失败，包装成标准格式
                            task_result = TaskResult(
                                status="completed",
                                result=content
                            )
                            return task_result.model_dump_json()
            
            # 如果没有找到结果，返回默认格式
            task_result = TaskResult(
                status="failed",
                result="任务执行失败，未找到有效结果"
            )
            return task_result.model_dump_json()
    
    return StreamingDelegatedTaskExecutor()


def create_simple_delegated_task_executor_tool():
    """
    创建简单的任务执行器工具（用于测试）
    
    Returns:
        简单的封装工具
    """
    
    @tool
    def simple_delegated_task_executor(task_description: str, task_guidance: str = None) -> str:
        """
        简单的任务执行器工具
        
        Args:
            task_description: 任务描述
            task_guidance: 任务指导
            
        Returns:
            任务结果
        """
        # 创建子图（延迟导入）
        from .subgraph import create_subgraph_agent
        app = create_subgraph_agent()
        
        # 初始状态
        initial_state = {
            "messages": [],
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        # 执行子图（配置检查点）
        config = {"configurable": {"thread_id": "simple_test"}}
        result = app.invoke(initial_state, config=config)
        
        # 简单返回结果
        if isinstance(result, dict) and 'messages' in result:
            messages = result['messages']
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, 'content') and last_message.content:
                    return str(last_message.content)
        
        return "任务执行完成"
    
    return simple_delegated_task_executor
