"""
子图（任务执行器）实现

这个模块实现了LangGraph子图，作为通用任务执行器。
它能够理解任务描述，使用内部工具完成任务，并返回结构化结果。
"""

from typing import Annotated, TypedDict, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from .tools import ExecuteBash, AskUser, execute_bash_tool, ask_user_tool


class SubgraphState(TypedDict):
    """子图状态定义"""
    messages: Annotated[List[BaseMessage], add_messages]
    task_description: str
    task_guidance: str | None


# 将工具函数包装为LangChain工具
@tool
def execute_bash(command: str) -> str:
    """执行bash命令的工具"""
    return execute_bash_tool(command)


@tool
def ask_user(question: str) -> str:
    """向用户提问的工具"""
    return ask_user_tool(question)


# 创建Agent的Prompt模板
AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个通用的任务执行专家。你的职责是理解用户的任务描述，制定执行计划，并使用可用的工具来完成任务。

你的能力包括：
- 执行bash命令来操作文件系统
- 向用户提问以获取更多信息

执行原则：
1. 仔细分析任务描述和指导
2. 制定清晰的执行计划
3. 逐步执行，观察每一步的结果
4. 如果遇到问题，主动向用户寻求帮助
5. 完成任务后，提供清晰的总结

人机协同指导：
- 如果你在执行任务过程中发现信息不明确，或者需要人类的决策才能继续，请果断使用 ask_user 工具向用户提问
- 提问时，请确保你的问题清晰、具体，以便用户能提供有用的信息
- 例如：当需要创建文件但文件名未指定时，应该问"请指定要创建的文件名"

输出格式要求：
- 当任务完成时，你的最终回答必须是一个JSON格式的结构化结果
- 格式：{"status": "completed", "result": "任务完成的详细总结"}
- status可以是："completed"（完成）、"failed"（失败）、"in_progress"（进行中）
- result应该包含任务执行的详细结果和总结

可用工具：
- execute_bash: 执行bash命令
- ask_user: 向用户提问（会暂停执行等待用户回答）

请根据任务描述开始工作。"""),
    ("placeholder", "{messages}")
])


def create_subgraph_agent():
    """创建子图Agent"""
    
    # 初始化模型
    model = ChatOpenAI(
        model="deepseek-chat",
        api_key="sk-0fb75ee49eaf4c618607ef85a3adb974",
        base_url="https://api.deepseek.com",
        temperature=0.1
    )
    
    # 绑定工具
    tools = [execute_bash, ask_user]
    model_with_tools = model.bind_tools(tools)
    
    # 创建Agent节点
    def agent_node(state: SubgraphState):
        """Agent决策节点"""
        messages = state["messages"]
        
        # 如果是第一次调用，添加任务描述
        if len(messages) == 0:
            task_msg = f"任务描述: {state['task_description']}"
            if state.get('task_guidance'):
                task_msg += f"\n任务指导: {state['task_guidance']}"
            messages = [HumanMessage(content=task_msg)]
        
        # 调用模型
        response = model_with_tools.invoke(messages)
        return {"messages": [response]}
    
    # 创建工具节点
    tool_node = ToolNode(tools)
    
    # 定义条件边
    def should_continue(state: SubgraphState):
        """决定是否继续执行"""
        messages = state["messages"]
        last_message = messages[-1]
        
        # 如果有工具调用，继续到工具节点
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "tools"
        # 否则结束
        return END
    
    # 构建图
    workflow = StateGraph(SubgraphState)
    
    # 添加节点
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)
    
    # 设置入口点
    workflow.set_entry_point("agent")
    
    # 添加边
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    workflow.add_edge("tools", "agent")
    
    # 编译图，配置MemorySaver检查点
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    
    return app


def run_subgraph_task(task_description: str, task_guidance: str = None):
    """
    运行子图任务
    
    Args:
        task_description: 任务描述
        task_guidance: 可选的任务指导
        
    Returns:
        任务执行结果
    """
    app = create_subgraph_agent()
    
    # 初始状态
    initial_state = {
        "messages": [],
        "task_description": task_description,
        "task_guidance": task_guidance
    }
    
    # 执行图
    result = app.invoke(initial_state)
    
    return result