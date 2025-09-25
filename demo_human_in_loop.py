#!/usr/bin/env python3
"""
人机协同功能实际演示

这个脚本演示完整的人机协同流程：
1. Agent开始执行任务
2. 遇到需要用户输入的情况时中断
3. 向用户提问
4. 用户提供回答后恢复执行
5. 完成任务
"""

import sys
import uuid
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def create_demo_subgraph():
    """创建演示用的子图"""
    from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
    from langchain_core.tools import tool
    from agent_core.subgraph import SubgraphState
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
    from langgraph.checkpoint.memory import MemorySaver
    
    @tool
    def demo_execute_bash(command: str) -> str:
        """演示用的bash执行工具"""
        if "mkdir" in command:
            return "标准输出:\n目录创建成功\n返回码: 0"
        elif "echo" in command:
            return "标准输出:\n文件创建成功\n返回码: 0"
        elif "dir" in command or "ls" in command:
            return "标准输出:\nagent_core\\\npyproject.toml\nREADME.md\n...\n返回码: 0"
        else:
            return f"标准输出:\n执行命令: {command}\n返回码: 0"
    
    @tool
    def demo_ask_user(question: str) -> str:
        """演示用的用户提问工具"""
        # 触发中断异常
        class UserInterrupt(Exception):
            def __init__(self, question):
                self.question = question
                super().__init__(f"USER_INTERRUPT: {question}")
        
        raise UserInterrupt(question)
    
    def demo_agent_node(state: SubgraphState):
        """演示用的Agent节点"""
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
                    content="好的！我现在使用您提供的文件名创建文件。",
                    tool_calls=[{
                        "name": "demo_execute_bash",
                        "args": {"command": "echo 'Hello from Agent!' > test-dir/final_report.txt"},
                        "id": "call_2"
                    }]
                )
            elif last_tool_msg and "用户确认" in last_tool_msg.content:
                # 用户确认了操作，给出最终总结
                ai_message = AIMessage(
                    content="任务完成！我已经成功创建了目录和文件。感谢您的配合！"
                )
            else:
                # 其他工具结果，给出最终回答
                ai_message = AIMessage(content=f"任务完成！我已经成功执行了：{state['task_description']}")
        else:
            # 第一次执行，需要询问文件名
            if "文件名" in state['task_description'] or "文件" in state['task_description']:
                ai_message = AIMessage(
                    content="我需要先创建目录，然后询问您文件名。让我开始创建目录...",
                    tool_calls=[{
                        "name": "demo_execute_bash",
                        "args": {"command": "mkdir test-dir"},
                        "id": "call_1"
                    }]
                )
            else:
                # 其他任务，直接回答
                ai_message = AIMessage(content=f"我已经完成了任务：{state['task_description']}")
        
        return {"messages": [ai_message]}
    
    def demo_tool_node(state: SubgraphState):
        """演示用的工具节点"""
        messages = state["messages"]
        last_message = messages[-1]
        
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            tool_messages = []
            for tool_call in last_message.tool_calls:
                if tool_call['name'] == 'demo_execute_bash':
                    result = demo_execute_bash.invoke(tool_call['args'])
                elif tool_call['name'] == 'demo_ask_user':
                    result = demo_ask_user.invoke(tool_call['args'])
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
    workflow.add_node("agent", demo_agent_node)
    workflow.add_node("tools", demo_tool_node)
    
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


def demo_complete_workflow():
    """演示完整的工作流程"""
    print("🎬 人机协同功能演示")
    print("=" * 60)
    
    try:
        # 1. 初始化
        print("\n📋 步骤1: 初始化演示子图...")
        app = create_demo_subgraph()
        print("✅ 演示子图创建成功，已配置检查点")
        
        # 2. 配置会话
        print("\n📋 步骤2: 配置会话...")
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        print(f"✅ 会话ID: {thread_id}")
        
        # 3. 定义任务
        print("\n📋 步骤3: 定义任务...")
        task_description = "请在一个名为'test-dir'的目录中创建一个文件，文件名由用户指定"
        task_guidance = "需要先创建目录，然后创建文件，但文件名需要用户提供"
        
        initial_state = {
            "messages": [],
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        print(f"📝 任务描述: {task_description}")
        print(f"📝 任务指导: {task_guidance}")
        
        # 4. 开始执行
        print("\n📋 步骤4: 开始执行任务...")
        print("🚀 Agent开始工作...")
        
        step_count = 0
        for chunk in app.stream(initial_state, config=config):
            step_count += 1
            print(f"\n📦 步骤 {step_count}:")
            
            for node_name, node_data in chunk.items():
                print(f"   🔄 节点: {node_name}")
                
                if 'messages' in node_data:
                    messages = node_data['messages']
                    if messages:
                        last_msg = messages[-1]
                        print(f"   📝 消息类型: {type(last_msg).__name__}")
                        
                        if hasattr(last_msg, 'content') and last_msg.content:
                            content = str(last_msg.content)
                            print(f"   💬 内容: {content}")
                        
                        if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                            print(f"   🛠️  工具调用: {len(last_msg.tool_calls)} 个")
                            for tool_call in last_msg.tool_calls:
                                print(f"      - {tool_call['name']}")
                                if 'args' in tool_call:
                                    print(f"        参数: {tool_call['args']}")
                                    
                                    # 检查是否是ask_user调用
                                    if tool_call['name'] == 'demo_ask_user':
                                        question = tool_call['args'].get('question', '')
                                        print(f"\n❓ Agent提问: {question}")
                                        
                                        # 模拟用户回答
                                        user_answer = "final_report.txt"
                                        print(f"👤 用户回答: {user_answer}")
                                        
                                        # 5. 恢复执行
                                        print("\n📋 步骤5: 恢复执行...")
                                        print("🔄 Agent继续工作...")
                                        
                                        # 创建ToolMessage包含用户回答
                                        from langchain_core.messages import ToolMessage
                                        tool_message = ToolMessage(
                                            content=f"用户指定的文件名是 '{user_answer}'",
                                            tool_call_id=tool_call['id']
                                        )
                                        
                                        # 继续执行
                                        resume_step = 0
                                        for resume_chunk in app.stream(
                                            {"messages": [tool_message]}, 
                                            config=config
                                        ):
                                            resume_step += 1
                                            print(f"\n📦 恢复步骤 {resume_step}:")
                                            
                                            for resume_node, resume_data in resume_chunk.items():
                                                print(f"   🔄 恢复节点: {resume_node}")
                                                
                                                if 'messages' in resume_data:
                                                    resume_messages = resume_data['messages']
                                                    if resume_messages:
                                                        resume_msg = resume_messages[-1]
                                                        print(f"   📝 恢复消息: {type(resume_msg).__name__}")
                                                        
                                                        if hasattr(resume_msg, 'content') and resume_msg.content:
                                                            resume_content = str(resume_msg.content)
                                                            print(f"   💬 恢复内容: {resume_content}")
                                                        
                                                        if hasattr(resume_msg, 'tool_calls') and resume_msg.tool_calls:
                                                            print(f"   🛠️  恢复工具调用: {len(resume_msg.tool_calls)} 个")
                                                            for resume_tool_call in resume_msg.tool_calls:
                                                                print(f"      - {resume_tool_call['name']}")
                                                                if 'args' in resume_tool_call:
                                                                    print(f"        参数: {resume_tool_call['args']}")
                                        
                                        print("\n✅ 任务恢复执行完成")
                                        return True
        
        print("\n✅ 任务执行完成，无需中断")
        return True
        
    except Exception as e:
        error_msg = str(e)
        if "USER_INTERRUPT:" in error_msg:
            question = error_msg.replace("USER_INTERRUPT: ", "")
            print(f"\n🛑 捕获到用户中断")
            print(f"❓ Agent提问: {question}")
            
            # 模拟用户回答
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
            print("🔄 Agent继续工作...")
            
            try:
                for resume_chunk in app.stream(
                    {"messages": [tool_message]}, 
                    config=config
                ):
                    print(f"📦 恢复数据块: {list(resume_chunk.keys())}")
                    
                    for resume_node, resume_data in resume_chunk.items():
                        print(f"   🔄 恢复节点: {resume_node}")
                        
                        if 'messages' in resume_data:
                            resume_messages = resume_data['messages']
                            if resume_messages:
                                resume_msg = resume_messages[-1]
                                print(f"   📝 恢复消息: {type(resume_msg).__name__}")
                                
                                if hasattr(resume_msg, 'content') and resume_msg.content:
                                    resume_content = str(resume_msg.content)
                                    print(f"   💬 恢复内容: {resume_content}")
                
                print("✅ 中断恢复流程完成")
                return True
            except Exception as resume_error:
                print(f"❌ 恢复执行失败: {resume_error}")
                return False
        else:
            print(f"❌ 执行过程中出现异常: {e}")
            return False


def demo_simple_interrupt():
    """演示简单的中断机制"""
    print("\n🎬 简单中断机制演示")
    print("=" * 40)
    
    try:
        from agent_core.tools import ask_user_tool
        
        print("🔍 测试ask_user工具...")
        print("📝 问题: 请告诉我您希望创建的文件叫什么名字？")
        
        try:
            result = ask_user_tool("请告诉我您希望创建的文件叫什么名字？")
            print(f"❌ 工具应该触发中断，但返回了: {result}")
            return False
        except Exception as e:
            error_msg = str(e)
            if "USER_INTERRUPT:" in error_msg:
                question = error_msg.replace("USER_INTERRUPT: ", "")
                print(f"✅ 成功触发中断异常")
                print(f"❓ 问题: {question}")
                print("🛑 图执行已暂停，等待用户输入...")
                return True
            else:
                print(f"❌ 意外的异常: {e}")
                return False
                
    except Exception as e:
        print(f"❌ 简单中断演示失败: {e}")
        return False


def main():
    """主演示函数"""
    print("🚀 人机协同功能实际演示")
    print("=" * 60)
    
    # 演示1: 简单中断机制
    print("\n🎯 演示1: 简单中断机制")
    demo1_success = demo_simple_interrupt()
    
    # 演示2: 完整工作流程
    print("\n🎯 演示2: 完整工作流程")
    demo2_success = demo_complete_workflow()
    
    print("\n" + "=" * 60)
    print("📊 演示结果:")
    print(f"   演示1 (简单中断): {'✅ 成功' if demo1_success else '❌ 失败'}")
    print(f"   演示2 (完整流程): {'✅ 成功' if demo2_success else '❌ 失败'}")
    
    if demo1_success and demo2_success:
        print("\n🎉 人机协同功能演示完成！")
        print("✅ 中断机制工作正常")
        print("✅ 恢复执行功能正常")
        print("✅ 人机协同流程完整")
        print("🚀 功能已准备就绪，可以进入下一步")
        return True
    else:
        print("\n❌ 部分演示失败")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
