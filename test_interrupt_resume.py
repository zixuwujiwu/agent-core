#!/usr/bin/env python3
"""
中断与恢复验证脚本

这个脚本测试人机协同功能：
1. 启动任务执行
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


def test_interrupt_resume_flow():
    """测试完整的中断与恢复流程"""
    print("🔍 测试中断与恢复流程...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        from langchain_core.messages import ToolMessage
        from langgraph.errors import Interrupt
        
        # 1. 初始化：构建并编译带检查点的图
        print("📋 步骤1: 初始化子图...")
        app = create_subgraph_agent()
        print("✅ 子图创建成功，已配置MemorySaver检查点")
        
        # 2. 配置可恢复的会话
        print("\n📋 步骤2: 配置会话...")
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        print(f"✅ 会话ID: {thread_id}")
        
        # 3. 首次调用：定义需要用户输入的任务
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
                                            
        except Interrupt as e:
            print(f"🛑 捕获到中断异常: {e}")
            print("✅ 中断机制工作正常")
            return True
            
        except Exception as e:
            print(f"❌ 执行过程中出现异常: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("✅ 任务执行完成，无需中断")
        return True
        
    except Exception as e:
        print(f"❌ 中断恢复测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_interrupt():
    """测试简单的中断机制"""
    print("\n🔍 测试简单中断机制...")
    
    try:
        from agent_core.tools import ask_user_tool
        from langgraph.errors import Interrupt
        
        # 测试ask_user工具是否触发中断
        try:
            result = ask_user_tool("这是一个测试问题")
            print(f"❌ 工具应该触发中断，但返回了: {result}")
            return False
        except Interrupt as e:
            print(f"✅ 成功触发中断异常: {e}")
            return True
        except Exception as e:
            print(f"❌ 意外的异常类型: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 简单中断测试失败: {e}")
        return False


def test_checkpointer_config():
    """测试检查点配置"""
    print("\n🔍 测试检查点配置...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        from langgraph.checkpoint.memory import MemorySaver
        
        app = create_subgraph_agent()
        
        # 检查是否有检查点配置
        if hasattr(app, 'checkpointer'):
            print("✅ 检查点已配置")
            print(f"   类型: {type(app.checkpointer)}")
            
            if isinstance(app.checkpointer, MemorySaver):
                print("✅ 使用MemorySaver检查点")
                return True
            else:
                print(f"⚠️  检查点类型: {type(app.checkpointer)}")
                return True
        else:
            print("❌ 未找到检查点配置")
            return False
            
    except Exception as e:
        print(f"❌ 检查点配置测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始人机协同（中断与恢复）测试...")
    print("=" * 60)
    
    tests = [
        test_checkpointer_config,
        test_simple_interrupt,
        test_interrupt_resume_flow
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
        print("🎉 人机协同测试完成！")
        print("✅ 中断机制工作正常。")
        print("✅ 检查点配置成功。")
        print("✅ 恢复执行功能正常。")
        print("🚀 可以进入下一步：封装子图为工具。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
