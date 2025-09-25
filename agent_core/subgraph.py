"""
子图（任务执行器）实现

本模块实现了 LangGraph 子图，作为通用任务执行器。
子图能够理解任务描述，使用内部工具完成任务，并返回结构化结果。
"""

from typing import Annotated, TypedDict, Optional, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from .tools import ExecuteBash, AskUser, execute_bash_tool, ask_user_tool


class SubgraphState(TypedDict):
    """子图状态定义
    
    定义了在子图节点之间传递的数据结构。
    """
    messages: Annotated[List[BaseMessage], "对话历史消息列表"]
    task_description: str  # 任务描述
    task_guidance: Optional[str]  # 可选的任务指导


# 创建工具实例
@tool
def execute_bash(command: str) -> str:
    """执行 bash 命令的工具
    
    Args:
        command: 要执行的 bash 命令
        
    Returns:
        命令执行结果
    """
    return execute_bash_tool(command)


@tool
def ask_user(question: str) -> str:
    """向用户提问的工具
    
    注意：这个工具会触发 LangGraph 的中断机制。
    
    Args:
        question: 要向用户提出的问题
        
    Returns:
        用户回答（通过中断机制获取）
    """
    return ask_user_tool(question)


# 工具列表
tools = [execute_bash, ask_user]

# 创建 LLM 实例（延迟初始化）
llm = None
llm_with_tools = None


def get_llm():
    """获取 LLM 实例（延迟初始化）"""
    global llm, llm_with_tools
    
    if llm is None:
        try:
            llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.1,
                max_tokens=1000
            )
            llm_with_tools = llm.bind_tools(tools)
        except Exception as e:
            raise RuntimeError(f"无法初始化 LLM: {e}")
    
    return llm_with_tools

# 创建 Agent Prompt
AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个通用的任务执行专家，专门负责理解和执行各种任务。

你的职责：
1. 理解用户提供的任务描述和指导
2. 制定执行计划
3. 使用可用的工具来完成任务
4. 提供清晰、准确的执行结果

可用工具：
- execute_bash: 执行系统命令（如列出文件、读取内容等）
- ask_user: 向用户提问以获取额外信息

执行原则：
- 安全第一：只执行安全的命令
- 逐步执行：将复杂任务分解为简单步骤
- 验证结果：检查每个步骤的输出
- 清晰沟通：向用户解释你的操作和发现

当任务完成时，请提供：
1. 任务执行总结
2. 关键发现或结果
3. 任何需要注意的事项"""),
    ("placeholder", "{messages}")
])


def agent_node(state: SubgraphState) -> SubgraphState:
    """Agent 节点：进行决策和工具调用
    
    Args:
        state: 当前图状态
        
    Returns:
        更新后的状态
    """
    # 构建消息历史
    messages = state["messages"]
    
    # 如果是第一次调用，添加任务描述
    if len(messages) == 0:
        task_msg = f"任务描述: {state['task_description']}"
        if state.get('task_guidance'):
            task_msg += f"\n任务指导: {state['task_guidance']}"
        messages.append(HumanMessage(content=task_msg))
    
    # 调用 LLM
    llm_with_tools = get_llm()
    response = llm_with_tools.invoke(AGENT_PROMPT.format_messages(messages=messages))
    
    # 更新消息历史
    messages.append(response)
    
    return {"messages": messages}


def should_continue(state: SubgraphState) -> str:
    """决定是否继续执行
    
    Args:
        state: 当前图状态
        
    Returns:
        下一个节点的名称
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # 如果最后一条消息包含工具调用，则执行工具
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    else:
        return END


def create_subgraph() -> StateGraph:
    """创建子图
    
    Returns:
        编译后的子图应用
    """
    # 创建图
    workflow = StateGraph(SubgraphState)
    
    # 添加节点
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(tools))
    
    # 设置入口点
    workflow.set_entry_point("agent")
    
    # 添加条件边
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    
    # 从工具节点返回 agent 节点
    workflow.add_edge("tools", "agent")
    
    # 编译图
    app = workflow.compile(checkpointer=MemorySaver())
    
    return app


def run_subgraph_task(
    task_description: str,
    task_guidance: Optional[str] = None,
    config: Optional[dict] = None
) -> dict:
    """运行子图任务
    
    Args:
        task_description: 任务描述
        task_guidance: 可选的任务指导
        config: 可选的配置参数
        
    Returns:
        任务执行结果
    """
    # 创建子图
    app = create_subgraph()
    
    # 准备输入
    input_data = {
        "messages": [],
        "task_description": task_description,
        "task_guidance": task_guidance
    }
    
    # 运行图
    if config is None:
        config = {"configurable": {"thread_id": "subgraph_thread"}}
    
    result = app.invoke(input_data, config=config)
    
    return result


def stream_subgraph_task(
    task_description: str,
    task_guidance: Optional[str] = None,
    config: Optional[dict] = None
):
    """流式运行子图任务
    
    Args:
        task_description: 任务描述
        task_guidance: 可选的任务指导
        config: 可选的配置参数
        
    Yields:
        流式执行事件
    """
    # 创建子图
    app = create_subgraph()
    
    # 准备输入
    input_data = {
        "messages": [],
        "task_description": task_description,
        "task_guidance": task_guidance
    }
    
    # 流式运行图
    if config is None:
        config = {"configurable": {"thread_id": "subgraph_thread"}}
    
    for event in app.stream(input_data, config=config):
        yield event
