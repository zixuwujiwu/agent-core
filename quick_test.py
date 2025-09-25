#!/usr/bin/env python3
"""
快速测试脚本

这个脚本进行一个快速的端到端测试。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def quick_test():
    """快速测试"""
    print("🚀 快速测试开始...")
    
    try:
        from agent_core.subgraph import run_subgraph_task
        
        # 非常简单的任务
        task_description = "显示当前目录"
        task_guidance = "使用dir命令"
        
        print(f"📋 任务: {task_description}")
        print("🚀 执行中...")
        
        # 执行任务
        result = run_subgraph_task(task_description, task_guidance)
        
        print("✅ 执行完成！")
        
        # 显示结果
        if isinstance(result, dict) and 'messages' in result:
            messages = result['messages']
            print(f"📊 共 {len(messages)} 条消息")
            
            for i, msg in enumerate(messages, 1):
                print(f"\n消息 {i}: {type(msg).__name__}")
                if hasattr(msg, 'content') and msg.content:
                    content = str(msg.content)
                    print(f"内容: {content}")
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    print(f"工具调用: {len(msg.tool_calls)} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n🎉 快速测试成功！子图工作正常。")
    else:
        print("\n❌ 快速测试失败。")
    sys.exit(0 if success else 1)

