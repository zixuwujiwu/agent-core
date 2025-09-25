#!/usr/bin/env python3
"""
子图功能测试脚本

测试完整的子图（任务执行器）功能
需要设置 OPENAI_API_KEY 环境变量
"""

import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_subgraph_with_api():
    """使用 API 测试子图功能"""
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ 未设置 OPENAI_API_KEY 环境变量")
        print("💡 请设置环境变量以启用完整测试")
        return False
    
    try:
        from agent_core.subgraph import run_subgraph_task, stream_subgraph_task
        
        print("🚀 测试子图功能")
        print("=" * 50)
        
        # 测试任务
        test_tasks = [
            {
                "description": "列出当前目录下的所有文件",
                "guidance": "使用 dir 命令列出文件"
            },
            {
                "description": "显示当前时间",
                "guidance": "使用 date 和 time 命令"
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
                result = run_subgraph_task(
                    task_description=task["description"],
                    task_guidance=task["guidance"]
                )
                
                if result and "messages" in result:
                    messages = result["messages"]
                    print(f"✅ 任务完成，生成了 {len(messages)} 条消息")
                    
                    # 显示最后一条消息
                    if messages:
                        last_message = messages[-1]
                        if hasattr(last_message, 'content'):
                            print(f"📝 最终结果: {last_message.content[:200]}...")
                else:
                    print("❌ 任务执行失败")
                    
            except Exception as e:
                print(f"❌ 任务执行错误: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 子图测试失败: {e}")
        return False


def test_streaming():
    """测试流式执行"""
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ 未设置 OPENAI_API_KEY 环境变量")
        return False
    
    try:
        from agent_core.subgraph import stream_subgraph_task
        
        print("\n\n🌊 测试流式执行")
        print("=" * 50)
        
        task_description = "列出当前目录下的文件并显示文件数量"
        
        print(f"📋 流式任务: {task_description}")
        print("-" * 40)
        
        event_count = 0
        for event in stream_subgraph_task(task_description=task_description):
            event_count += 1
            print(f"📡 事件 {event_count}: {str(event)[:100]}...")
            
            if event_count >= 5:  # 限制显示数量
                print("... (更多事件)")
                break
        
        print(f"✅ 流式执行完成，共 {event_count} 个事件")
        return True
        
    except Exception as e:
        print(f"❌ 流式测试失败: {e}")
        return False


def main():
    """主函数"""
    print("🧪 子图功能测试")
    print("=" * 60)
    
    # 检查 API 密钥
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️ 未设置 OPENAI_API_KEY 环境变量")
        print("💡 要测试完整功能，请设置环境变量：")
        print("   set OPENAI_API_KEY=your_api_key_here")
        print("\n🔧 当前只能测试工具功能，无法测试 Agent 推理")
        return
    
    # 运行测试
    success = test_subgraph_with_api()
    if success:
        test_streaming()
    
    print("\n🎉 测试完成！")


if __name__ == "__main__":
    main()
