#!/usr/bin/env python3
"""
简单LLM测试脚本

这个脚本测试基本的LLM连接和响应。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_llm_connection():
    """测试LLM连接"""
    print("🔍 测试LLM连接...")
    
    try:
        from langchain_openai import ChatOpenAI
        
        # 创建模型实例
        model = ChatOpenAI(
            model="deepseek-chat",
            api_key="sk-0fb75ee49eaf4c618607ef85a3adb974",
            base_url="https://api.deepseek.com",
            temperature=0.1
        )
        
        print("✅ 模型创建成功")
        
        # 简单测试
        response = model.invoke("你好，请简单回复'连接成功'")
        print(f"✅ LLM响应: {response.content}")
        
        return True
        
    except Exception as e:
        print(f"❌ LLM连接失败: {e}")
        return False


def test_tool_binding():
    """测试工具绑定"""
    print("\n🔍 测试工具绑定...")
    
    try:
        from langchain_openai import ChatOpenAI
        from agent_core.subgraph import execute_bash, ask_user
        
        # 创建模型并绑定工具
        model = ChatOpenAI(
            model="deepseek-chat",
            api_key="sk-0fb75ee49eaf4c618607ef85a3adb974",
            base_url="https://api.deepseek.com",
            temperature=0.1
        )
        
        tools = [execute_bash, ask_user]
        model_with_tools = model.bind_tools(tools)
        
        print("✅ 工具绑定成功")
        
        # 测试工具调用
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="请使用execute_bash工具执行'dir'命令")]
        
        response = model_with_tools.invoke(messages)
        print(f"✅ 工具调用响应: {type(response).__name__}")
        
        if hasattr(response, 'tool_calls') and response.tool_calls:
            print(f"   工具调用数量: {len(response.tool_calls)}")
            for tool_call in response.tool_calls:
                print(f"   工具: {tool_call['name']}")
                if 'args' in tool_call:
                    print(f"   参数: {tool_call['args']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具绑定测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_task():
    """测试简单任务"""
    print("\n🔍 测试简单任务...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        # 创建子图
        app = create_subgraph_agent()
        print("✅ 子图创建成功")
        
        # 简单任务
        initial_state = {
            "messages": [],
            "task_description": "显示当前时间",
            "task_guidance": "使用time命令"
        }
        
        print("🚀 开始执行简单任务...")
        
        # 执行任务（限制时间）
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("任务执行超时")
        
        # 设置30秒超时
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(30)
        
        try:
            result = app.invoke(initial_state)
            signal.alarm(0)  # 取消超时
            
            print("✅ 任务执行完成")
            
            if isinstance(result, dict) and 'messages' in result:
                messages = result['messages']
                print(f"📊 消息数量: {len(messages)}")
                
                # 显示最后一条消息
                if messages:
                    last_msg = messages[-1]
                    print(f"📝 最后消息类型: {type(last_msg).__name__}")
                    if hasattr(last_msg, 'content') and last_msg.content:
                        content = str(last_msg.content)
                        print(f"📝 内容: {content[:200]}...")
            
            return True
            
        except TimeoutError:
            signal.alarm(0)
            print("⏰ 任务执行超时（30秒）")
            return False
            
    except Exception as e:
        print(f"❌ 简单任务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🚀 开始简单LLM测试...")
    print("=" * 50)
    
    tests = [
        test_llm_connection,
        test_tool_binding,
        test_simple_task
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
        print("🎉 简单LLM测试完成！")
        print("✅ LLM连接正常。")
        print("✅ 工具绑定成功。")
        print("✅ 简单任务执行正常。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

