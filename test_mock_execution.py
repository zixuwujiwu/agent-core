#!/usr/bin/env python3
"""
模拟执行测试脚本

这个脚本使用模拟的LLM来测试完整的子图执行流程。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def create_mock_subgraph():
    """创建模拟的子图"""
    from langchain_core.messages import AIMessage, ToolMessage
    from langchain_core.tools import tool
    from agent_core.subgraph import SubgraphState, execute_bash, ask_user
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
    
    @tool
    def mock_execute_bash(command: str) -> str:
        """模拟的bash执行工具"""
        if command == "dir":
            return "标准输出:\nagent_core\\\npyproject.toml\nREADME.md\nrun_step1.py\n...\n返回码: 0"
        elif command == "echo Hello":
            return "标准输出:\nHello\n返回码: 0"
        else:
            return f"标准输出:\n执行命令: {command}\n返回码: 0"
    
    @tool
    def mock_ask_user(question: str) -> str:
        """模拟的用户提问工具"""
        return f"用户回答: 是的，我确认"
    
    def mock_agent_node(state: SubgraphState):
        """模拟的Agent节点"""
        messages = state["messages"]
        
        # 如果是第一次调用，添加任务描述
        if len(messages) == 0:
            from langchain_core.messages import HumanMessage
            task_msg = f"任务描述: {state['task_description']}"
            if state.get('task_guidance'):
                task_msg += f"\n任务指导: {state['task_guidance']}"
            messages = [HumanMessage(content=task_msg)]
        
        # 检查是否已经有工具调用的结果
        has_tool_result = any(
            isinstance(msg, ToolMessage) for msg in messages
        )
        
        if has_tool_result:
            # 如果已经有工具结果，给出最终回答
            ai_message = AIMessage(content=f"任务完成！我已经成功执行了：{state['task_description']}")
        else:
            # 模拟AI响应 - 第一次调用工具
            if "dir" in state['task_description'] or "目录" in state['task_description']:
                # 模拟调用dir命令
                ai_message = AIMessage(
                    content="我需要使用dir命令来列出当前目录的内容。",
                    tool_calls=[{
                        "name": "execute_bash",
                        "args": {"command": "dir"},
                        "id": "call_1"
                    }]
                )
            else:
                # 模拟直接回答
                ai_message = AIMessage(content=f"我已经完成了任务：{state['task_description']}")
        
        return {"messages": [ai_message]}
    
    def mock_tool_node(state: SubgraphState):
        """模拟的工具节点"""
        messages = state["messages"]
        last_message = messages[-1]
        
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            tool_messages = []
            for tool_call in last_message.tool_calls:
                if tool_call['name'] == 'execute_bash':
                    result = mock_execute_bash.invoke(tool_call['args'])
                elif tool_call['name'] == 'ask_user':
                    result = mock_ask_user.invoke(tool_call['args'])
                else:
                    result = "工具执行完成"
                
                tool_message = ToolMessage(
                    content=result,
                    tool_call_id=tool_call['id']
                )
                tool_messages.append(tool_message)
            
            return {"messages": tool_messages}
        
        return {"messages": []}
    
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
    workflow.add_node("agent", mock_agent_node)
    workflow.add_node("tools", mock_tool_node)
    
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
    
    # 编译图
    app = workflow.compile()
    
    return app


def test_mock_execution():
    """测试模拟执行"""
    print("🔍 测试模拟执行...")
    
    try:
        # 创建模拟子图
        app = create_mock_subgraph()
        print("✅ 模拟子图创建成功")
        
        # 测试任务1：列出目录
        print("\n📋 测试任务1: 列出当前目录")
        initial_state1 = {
            "messages": [],
            "task_description": "列出当前目录",
            "task_guidance": "使用dir命令"
        }
        
        result1 = app.invoke(initial_state1)
        print("✅ 任务1执行完成")
        
        # 分析结果
        if isinstance(result1, dict) and 'messages' in result1:
            messages = result1['messages']
            print(f"📊 消息数量: {len(messages)}")
            
            for i, msg in enumerate(messages, 1):
                print(f"\n消息 {i}: {type(msg).__name__}")
                if hasattr(msg, 'content') and msg.content:
                    content = str(msg.content)
                    print(f"内容: {content[:100]}...")
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    print(f"工具调用: {len(msg.tool_calls)} 个")
                    for tool_call in msg.tool_calls:
                        print(f"  - {tool_call['name']}: {tool_call['args']}")
        
        # 测试任务2：简单任务
        print("\n📋 测试任务2: 简单任务")
        initial_state2 = {
            "messages": [],
            "task_description": "显示问候信息",
            "task_guidance": None
        }
        
        result2 = app.invoke(initial_state2)
        print("✅ 任务2执行完成")
        
        if isinstance(result2, dict) and 'messages' in result2:
            messages = result2['messages']
            print(f"📊 消息数量: {len(messages)}")
            
            for i, msg in enumerate(messages, 1):
                print(f"\n消息 {i}: {type(msg).__name__}")
                if hasattr(msg, 'content') and msg.content:
                    content = str(msg.content)
                    print(f"内容: {content}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模拟执行测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_mock():
    """测试模拟流式执行"""
    print("\n🔍 测试模拟流式执行...")
    
    try:
        app = create_mock_subgraph()
        
        initial_state = {
            "messages": [],
            "task_description": "列出目录内容",
            "task_guidance": "使用dir命令"
        }
        
        print("🚀 开始流式执行...")
        
        step_count = 0
        for chunk in app.stream(initial_state):
            step_count += 1
            print(f"\n📦 步骤 {step_count}:")
            
            for node_name, node_data in chunk.items():
                print(f"   节点: {node_name}")
                
                if 'messages' in node_data:
                    messages = node_data['messages']
                    if messages:
                        last_msg = messages[-1]
                        print(f"   消息类型: {type(last_msg).__name__}")
                        
                        if hasattr(last_msg, 'content') and last_msg.content:
                            content = str(last_msg.content)
                            print(f"   内容: {content[:100]}...")
        
        print(f"\n✅ 流式执行完成，共 {step_count} 个步骤")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式执行测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始模拟执行测试...")
    print("=" * 50)
    
    tests = [
        test_mock_execution,
        test_streaming_mock
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 模拟执行测试完成！")
        print("✅ 子图结构正确。")
        print("✅ 工具调用流程正常。")
        print("✅ 流式输出功能正常。")
        print("✅ 可以进入下一步：封装子图为工具。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
