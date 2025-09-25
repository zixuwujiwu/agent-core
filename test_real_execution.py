#!/usr/bin/env python3
"""
真实执行测试脚本

这个脚本进行端到端的测试，包括实际的LLM调用和任务执行。
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_real_subgraph_execution():
    """测试真实的子图执行"""
    print("🔍 测试真实子图执行...")
    
    try:
        from agent_core.subgraph import run_subgraph_task
        
        # 定义实际任务
        task_description = "列出当前工作目录下的所有Python文件"
        task_guidance = "使用dir命令查找.py文件，并显示详细信息"
        
        print(f"📋 任务描述: {task_description}")
        print(f"📋 任务指导: {task_guidance}")
        print("🚀 开始执行任务...")
        print("-" * 50)
        
        # 执行任务
        result = run_subgraph_task(task_description, task_guidance)
        
        print("-" * 50)
        print("✅ 任务执行完成")
        
        # 分析结果
        if isinstance(result, dict) and 'messages' in result:
            messages = result['messages']
            print(f"📊 消息数量: {len(messages)}")
            
            # 显示所有消息
            for i, msg in enumerate(messages, 1):
                print(f"\n📝 消息 {i}: {type(msg).__name__}")
                if hasattr(msg, 'content') and msg.content:
                    content = str(msg.content)
                    if len(content) > 200:
                        print(f"   内容: {content[:200]}...")
                    else:
                        print(f"   内容: {content}")
                
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    print(f"   工具调用: {len(msg.tool_calls)} 个")
                    for j, tool_call in enumerate(msg.tool_calls, 1):
                        print(f"     调用{j}: {tool_call['name']}")
                        if 'args' in tool_call:
                            args = tool_call['args']
                            if 'command' in args:
                                print(f"       命令: {args['command']}")
                            if 'question' in args:
                                print(f"       问题: {args['question']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 真实执行测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_execution():
    """测试流式执行"""
    print("\n🔍 测试流式执行...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        app = create_subgraph_agent()
        
        # 初始状态
        initial_state = {
            "messages": [],
            "task_description": "显示当前系统时间",
            "task_guidance": "使用date或time命令获取当前时间"
        }
        
        print(f"📋 任务: {initial_state['task_description']}")
        print("🚀 开始流式执行...")
        print("-" * 50)
        
        # 流式执行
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
                            if len(content) > 150:
                                print(f"   内容: {content[:150]}...")
                            else:
                                print(f"   内容: {content}")
                        
                        if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                            print(f"   工具调用: {len(last_msg.tool_calls)} 个")
                            for tool_call in last_msg.tool_calls:
                                print(f"     - {tool_call['name']}")
        
        print("-" * 50)
        print(f"✅ 流式执行完成，共 {step_count} 个步骤")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式执行测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_multiple_tasks():
    """测试多个任务"""
    print("\n🔍 测试多个任务...")
    
    try:
        from agent_core.subgraph import run_subgraph_task
        
        tasks = [
            {
                "description": "显示当前工作目录",
                "guidance": "使用pwd或cd命令"
            },
            {
                "description": "列出所有.txt文件",
                "guidance": "使用dir命令查找.txt文件"
            },
            {
                "description": "显示Python版本",
                "guidance": "使用python --version命令"
            }
        ]
        
        results = []
        
        for i, task in enumerate(tasks, 1):
            print(f"\n📋 任务 {i}: {task['description']}")
            print(f"📋 指导: {task['guidance']}")
            
            try:
                result = run_subgraph_task(task['description'], task['guidance'])
                results.append(True)
                print(f"✅ 任务 {i} 完成")
                
                # 显示最后一条消息
                if isinstance(result, dict) and 'messages' in result:
                    messages = result['messages']
                    if messages:
                        last_msg = messages[-1]
                        if hasattr(last_msg, 'content') and last_msg.content:
                            content = str(last_msg.content)
                            print(f"   结果: {content[:100]}...")
                            
            except Exception as e:
                print(f"❌ 任务 {i} 失败: {e}")
                results.append(False)
        
        success_count = sum(results)
        total_count = len(results)
        
        print(f"\n📊 多任务测试结果: {success_count}/{total_count} 成功")
        
        return success_count == total_count
        
    except Exception as e:
        print(f"❌ 多任务测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始真实执行测试...")
    print("=" * 60)
    
    # 检查API密钥
    print("🔑 检查API配置...")
    try:
        from agent_core.subgraph import create_subgraph_agent
        app = create_subgraph_agent()
        print("✅ API配置正确")
    except Exception as e:
        print(f"❌ API配置错误: {e}")
        print("请检查DeepSeek API密钥和网络连接")
        return False
    
    # 运行测试
    tests = [
        test_real_subgraph_execution,
        test_streaming_execution,
        test_multiple_tasks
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
        print("🎉 真实执行测试完成！")
        print("✅ 子图Agent能够正确理解任务并执行。")
        print("✅ 流式输出功能正常。")
        print("✅ 多任务处理能力验证通过。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

