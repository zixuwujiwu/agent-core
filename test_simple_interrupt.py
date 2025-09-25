#!/usr/bin/env python3
"""
简单中断测试脚本

这个脚本专门测试ask_user工具的中断机制。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_ask_user_interrupt():
    """测试ask_user工具的中断机制"""
    print("🔍 测试ask_user工具中断机制...")
    
    try:
        from agent_core.tools import ask_user_tool
        
        # 测试ask_user工具是否触发中断
        try:
            result = ask_user_tool("这是一个测试问题")
            print(f"❌ 工具应该触发中断，但返回了: {result}")
            return False
        except Exception as e:
            error_msg = str(e)
            if "INTERRUPT:" in error_msg:
                question = error_msg.replace("INTERRUPT: ", "")
                print(f"✅ 成功触发中断异常")
                print(f"   问题: {question}")
                return True
            else:
                print(f"❌ 意外的异常: {e}")
                return False
                
    except Exception as e:
        print(f"❌ ask_user中断测试失败: {e}")
        return False


def test_checkpointer():
    """测试检查点配置"""
    print("\n🔍 测试检查点配置...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        app = create_subgraph_agent()
        
        # 检查是否有检查点配置
        if hasattr(app, 'checkpointer'):
            print("✅ 检查点已配置")
            print(f"   类型: {type(app.checkpointer)}")
            return True
        else:
            print("❌ 未找到检查点配置")
            return False
            
    except Exception as e:
        print(f"❌ 检查点配置测试失败: {e}")
        return False


def test_prompt_update():
    """测试Prompt更新"""
    print("\n🔍 测试Prompt更新...")
    
    try:
        from agent_core.subgraph import AGENT_PROMPT
        
        # 检查Prompt是否包含ask_user相关指导
        formatted = AGENT_PROMPT.format_messages(messages=[{"role": "user", "content": "test"}])
        system_message = formatted[0].content
        
        required_elements = [
            "ask_user",
            "人机协同",
            "信息不明确",
            "暂停执行"
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in system_message:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Prompt缺少元素: {missing_elements}")
            return False
        else:
            print("✅ Prompt包含所有必需的人机协同指导")
            return True
        
    except Exception as e:
        print(f"❌ Prompt更新测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始简单中断测试...")
    print("=" * 50)
    
    tests = [
        test_checkpointer,
        test_prompt_update,
        test_ask_user_interrupt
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
        print("🎉 简单中断测试完成！")
        print("✅ 检查点配置成功。")
        print("✅ Prompt更新成功。")
        print("✅ ask_user中断机制工作正常。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
