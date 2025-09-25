"""
本地 LLM 支持

提供本地 LLM 的替代方案，避免需要 OpenAI API
"""

from typing import Optional, List, Dict, Any
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForLLMRun
from langchain_core.language_models.llms import LLM
from langchain_core.outputs import LLMResult, Generation
import json


class MockLLM(LLM):
    """模拟 LLM，用于测试和演示"""
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """模拟 LLM 调用"""
        
        # 简单的规则基础响应
        if "任务描述" in prompt and "列出" in prompt:
            return """我需要使用 execute_bash 工具来列出文件。

让我执行 dir 命令来列出当前目录的文件。

<tool_call>
<tool_name>execute_bash</tool_name>
<tool_input>{"command": "dir"}</tool_input>
</tool_call>"""
        
        elif "任务描述" in prompt and "时间" in prompt:
            return """我需要显示当前时间。

让我使用 date 和 time 命令来获取当前时间。

<tool_call>
<tool_name>execute_bash</tool_name>
<tool_input>{"command": "date /t"}</tool_input>
</tool_call>"""
        
        elif "工具调用结果" in prompt or "执行命令" in prompt:
            return """根据工具执行结果，任务已完成。

总结：
- 命令执行成功
- 获得了所需的信息
- 任务目标达成

如果您需要更多信息或有其他任务，请告诉我。"""
        
        else:
            return """我理解了您的请求。让我分析一下需要执行的任务。

根据任务描述，我需要使用适当的工具来完成任务。让我开始执行。"""

    @property
    def _llm_type(self) -> str:
        return "mock"


class SimpleAgent:
    """简单的规则基础 Agent，不依赖外部 API"""
    
    def __init__(self):
        self.llm = MockLLM()
    
    def process_task(self, task_description: str, task_guidance: Optional[str] = None) -> str:
        """处理任务"""
        
        # 构建提示
        prompt = f"任务描述: {task_description}"
        if task_guidance:
            prompt += f"\n任务指导: {task_guidance}"
        
        # 获取响应
        response = self.llm._call(prompt)
        
        return response
    
    def should_use_tool(self, response: str) -> bool:
        """判断是否需要使用工具"""
        return "<tool_call>" in response
    
    def extract_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        """提取工具调用信息"""
        if not self.should_use_tool(response):
            return None
        
        try:
            # 简单的解析逻辑
            if "execute_bash" in response and "command" in response:
                # 提取命令
                start = response.find('"command": "') + 12
                end = response.find('"', start)
                command = response[start:end]
                
                return {
                    "tool": "execute_bash",
                    "input": {"command": command}
                }
        except:
            pass
        
        return None


def create_local_subgraph():
    """创建使用本地 LLM 的子图"""
    from .tools import execute_bash_tool
    
    class LocalSubgraph:
        def __init__(self):
            self.agent = SimpleAgent()
        
        def run_task(self, task_description: str, task_guidance: Optional[str] = None) -> Dict[str, Any]:
            """运行任务"""
            
            # 第一步：Agent 分析任务
            response = self.agent.process_task(task_description, task_guidance)
            
            # 第二步：检查是否需要工具调用
            if self.agent.should_use_tool(response):
                tool_call = self.agent.extract_tool_call(response)
                
                if tool_call and tool_call["tool"] == "execute_bash":
                    # 执行工具
                    command = tool_call["input"]["command"]
                    tool_result = execute_bash_tool(command)
                    
                    # 第三步：基于工具结果生成最终响应
                    final_prompt = f"工具调用结果: {tool_result}"
                    final_response = self.agent.llm._call(final_prompt)
                    
                    return {
                        "messages": [
                            {"role": "user", "content": f"任务: {task_description}"},
                            {"role": "assistant", "content": response},
                            {"role": "tool", "content": tool_result},
                            {"role": "assistant", "content": final_response}
                        ],
                        "task_description": task_description,
                        "task_guidance": task_guidance
                    }
            
            # 如果没有工具调用，直接返回响应
            return {
                "messages": [
                    {"role": "user", "content": f"任务: {task_description}"},
                    {"role": "assistant", "content": response}
                ],
                "task_description": task_description,
                "task_guidance": task_guidance
            }
    
    return LocalSubgraph()
