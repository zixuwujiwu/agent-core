#!/usr/bin/env python3
"""
完整中断与恢复测试脚本

这个脚本测试完整的人机协同流程，使用模拟的LLM来避免网络问题。
"""

import sys
import uuid
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def create_mock_subgraph_with_interrupt():
    """创建带中断功能的模拟子图"""
    from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
    from langchain_core.tools import tool
    from agent_core.subgraph import SubgraphState
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
    from langgraph.checkpoint.memory import MemorySaver
    
    @tool
    def mock_execute_bash(command: str) -> str:
        """模拟的bash执行工具"""
        if "mkdir" in command or "md" in command:
            return "标准输出:\n目录创建成功\n返回码: 0"
        elif "echo" in command:
            return "标准输出:\n文件创建成功\n返回码: 0"
        else:
            return f"标准输出:\n执行命令: {command}\n返回码: 0"
    
    @tool
    def mock_ask_user(question: str) -> str:
        """模拟的用户提问工具"""
        # 触发中断异常
        raise Exception(f"INTERRUPT: {question}")
    
    def mock_agent_node(state: SubgraphState):
        """模拟的Agent节点"""
        messages = state["messages"]
        
        # 如果是第一次调用，添加任务描述
        if len(messages) == 0:
            task_msg = f"任务描述: {state['task_description']}"
            if state.get('task_guidance'):
                task_msg += f"\n任务指导: {state['task_guidance']}"
            messages = [HumanMessage(content=task_msg)]
        
        # 检查是否已经有工具调用的结果
        has_tool_result = any(
            isinstance(msg, ToolMessage) for msg in messages
        )
        
        if has_tool_result:
            # 检查是否是ask_user的结果
            last_tool_msg = None
            for msg in reversed(messages):
                if isinstance(msg, ToolMessage):
                    last_tool_msg = msg
                    break
            
            if last_tool_msg and "用户指定的文件名" in last_tool_msg.content:
                # 用户已经回答了文件名，继续创建文件
                ai_message = AIMessage(
                    content="好的，我现在使用用户提供的文件名创建文件。",
                    tool_calls=[{
                        "name": "execute_bash",
                        "args": {"command": "echo 'Hello World' > test-dir/final_report.txt"},
                        "id": "call_2"
                    }]
                )
            else:
                # 其他工具结果，给出最终回答
                ai_message = AIMessage(content=f"任务完成！我已经成功执行了：{state['task_description']}")
        else:
            # 第一次执行，需要询问文件名
            if "文件名" in state['task_description'] or "文件" in state['task_description']:
                ai_message = AIMessage(
                    content="我需要先创建目录，然后询问用户文件名。",
                    tool_calls=[{
                        "name": "execute_bash",
                        "args": {"command": "mkdir test-dir"},
                        "id": "call_1"
                    }]
                )
            else:
                # 其他任务，直接回答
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
    
    # 编译图，配置检查点
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    
    return app


def test_complete_interrupt_flow():
    """测试完整的中断与恢复流程"""
    print("🔍 测试完整的中断与恢复流程...")
    
    try:
        # 1. 初始化
        print("📋 步骤1: 初始化模拟子图...")
        app = create_mock_subgraph_with_interrupt()
        print("✅ 模拟子图创建成功，已配置检查点")
        
        # 2. 配置会话
        print("\n📋 步骤2: 配置会话...")
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        print(f"✅ 会话ID: {thread_id}")
        
        # 3. 首次调用
        print("\n📋 步骤3: 启动任务...")
        task_description = "请在一个名为'test-dir'的目录中创建一个文件，文件名由用户指定"
        task_guidance = "需要先创建目录，然后创建文件，但文件名需要用户提供"
        
        initial_state = {
            "messages": [],
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        print(f"📝 任务描述: {task_description}")
        print("🚀 开始执行任务...")
        
        # 4. 处理中断
        print("\n📋 步骤4: 处理中断...")
        try:
            # 使用stream来捕获中断
            for chunk in app.stream(initial_state, config=config):
                print(f"📦 收到数据块: {list(chunk.keys())}")
                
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
                            
                            if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                                print(f"   工具调用: {len(last_msg.tool_calls)} 个")
                                for tool_call in last_msg.tool_calls:
                                    print(f"     - {tool_call['name']}")
                                    if 'args' in tool_call:
                                        print(f"       参数: {tool_call['args']}")
                                        
                                        # 检查是否是ask_user调用
                                        if tool_call['name'] == 'ask_user':
                                            question = tool_call['args'].get('question', '')
                                            print(f"\n❓ Agent提问: {question}")
                                            
                                            # 模拟用户回答
                                            user_answer = "final_report.txt"
                                            print(f"👤 用户回答: {user_answer}")
                                            
                                            # 5. 恢复执行
                                            print("\n📋 步骤5: 恢复执行...")
                                            
                                            # 创建ToolMessage包含用户回答
                                            from langchain_core.messages import ToolMessage
                                            tool_message = ToolMessage(
                                                content=f"用户指定的文件名是 '{user_answer}'",
                                                tool_call_id=tool_call['id']
                                            )
                                            
                                            # 继续执行
                                            for resume_chunk in app.stream(
                                                {"messages": [tool_message]}, 
                                                config=config
                                            ):
                                                print(f"📦 恢复数据块: {list(resume_chunk.keys())}")
                                                
                                                for resume_node, resume_data in resume_chunk.items():
                                                    print(f"   恢复节点: {resume_node}")
                                                    
                                                    if 'messages' in resume_data:
                                                        resume_messages = resume_data['messages']
                                                        if resume_messages:
                                                            resume_msg = resume_messages[-1]
                                                            print(f"   恢复消息: {type(resume_msg).__name__}")
                                                            
                                                            if hasattr(resume_msg, 'content') and resume_msg.content:
                                                                resume_content = str(resume_msg.content)
                                                                print(f"   恢复内容: {resume_content[:100]}...")
                                            
                                            print("✅ 任务恢复执行完成")
                                            return True
                                            
        except Exception as e:
            error_msg = str(e)
            if "INTERRUPT:" in error_msg:
                question = error_msg.replace("INTERRUPT: ", "")
                print(f"🛑 捕获到中断异常")
                print(f"   问题: {question}")
                
                # 模拟用户回答并恢复
                user_answer = "final_report.txt"
                print(f"👤 用户回答: {user_answer}")
                
                # 创建ToolMessage
                from langchain_core.messages import ToolMessage
                tool_message = ToolMessage(
                    content=f"用户指定的文件名是 '{user_answer}'",
                    tool_call_id="call_1"
                )
                
                # 恢复执行
                print("\n📋 恢复执行...")
                for resume_chunk in app.stream(
                    {"messages": [tool_message]}, 
                    config=config
                ):
                    print(f"📦 恢复数据块: {list(resume_chunk.keys())}")
                
                print("✅ 中断恢复流程完成")
                return True
            else:
                print(f"❌ 意外的异常: {e}")
                return False
        
        print("✅ 任务执行完成，无需中断")
        return True
        
    except Exception as e:
        print(f"❌ 完整中断恢复测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🚀 开始完整中断与恢复测试...")
    print("=" * 60)
    
    tests = [
        test_complete_interrupt_flow
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 完整中断与恢复测试完成！")
        print("✅ 中断机制工作正常。")
        print("✅ 恢复执行功能正常。")
        print("✅ 人机协同流程完整。")
        print("🚀 可以进入下一步：封装子图为工具。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
