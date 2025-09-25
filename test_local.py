#!/usr/bin/env python3
"""
本地测试脚本

使用本地 LLM 模拟器测试项目功能，无需 OpenAI API
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_core.local_llm import create_local_subgraph
from agent_core.tools import execute_bash_tool


def test_local_subgraph():
    """测试本地子图功能"""
    print("🚀 测试本地子图功能")
    print("=" * 50)
    
    # 创建本地子图
    subgraph = create_local_subgraph()
    
    # 测试任务
    test_tasks = [
        {
            "description": "列出当前目录下的所有文件",
            "guidance": "使用 dir 命令列出文件"
        },
        {
            "description": "显示当前时间",
            "guidance": "使用 date 命令"
        },
        {
            "description": "显示当前用户信息",
            "guidance": "使用 whoami 命令"
        }
    ]
    
    for i, task in enumerate(test_tasks, 1):
        print(f"\n📋 测试任务 {i}: {task['description']}")
        print("-" * 40)
        
        try:
            result = subgraph.run_task(
                task_description=task["description"],
                task_guidance=task["guidance"]
            )
            
            if result and "messages" in result:
                messages = result["messages"]
                print(f"✅ 任务完成，生成了 {len(messages)} 条消息")
                
                # 显示消息内容
                for j, msg in enumerate(messages):
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")
                    print(f"  {j+1}. [{role}]: {content[:100]}...")
                
                print()
            else:
                print("❌ 任务执行失败")
                
        except Exception as e:
            print(f"❌ 任务执行错误: {e}")
            import traceback
            traceback.print_exc()


def test_tool_integration():
    """测试工具集成"""
    print("\n\n🔧 测试工具集成")
    print("=" * 50)
    
    # 测试命令
    test_commands = [
        "echo Hello from local test!",
        "dir",
        "whoami",
        "date /t"
    ]
    
    for cmd in test_commands:
        print(f"\n📋 执行命令: {cmd}")
        print("-" * 30)
        try:
            result = execute_bash_tool(cmd)
            print(result)
        except Exception as e:
            print(f"❌ 错误: {e}")


def interactive_test():
    """交互式测试"""
    print("\n\n🎮 交互式测试")
    print("=" * 50)
    print("输入任务描述进行测试（输入 'quit' 退出）")
    
    subgraph = create_local_subgraph()
    
    while True:
        try:
            task = input("\n🔧 请输入任务描述: ").strip()
            
            if task.lower() in ['quit', 'exit', 'q']:
                print("👋 退出测试")
                break
            
            if not task:
                continue
            
            print(f"\n📋 执行任务: {task}")
            print("-" * 40)
            
            result = subgraph.run_task(task_description=task)
            
            if result and "messages" in result:
                messages = result["messages"]
                for msg in messages:
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")
                    print(f"[{role}]: {content}")
            else:
                print("❌ 任务执行失败")
            
        except KeyboardInterrupt:
            print("\n👋 退出测试")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


def main():
    """主函数"""
    print("🧪 本地功能测试（无需 API 密钥）")
    print("=" * 60)
    
    # 运行测试
    test_local_subgraph()
    test_tool_integration()
    
    # 询问是否进行交互式测试
    print("\n" + "=" * 60)
    choice = input("是否进行交互式测试？(y/n): ").strip().lower()
    
    if choice in ['y', 'yes', '是']:
        interactive_test()
    
    print("\n🎉 测试完成！")
    print("💡 这是使用本地模拟器的测试，展示了项目的基本功能")
    print("💡 要获得完整的 AI 功能，仍需要设置 OpenAI API 密钥")


if __name__ == "__main__":
    main()
