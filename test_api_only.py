#!/usr/bin/env python3
"""
API专用测试脚本

这个脚本专门测试API调用功能，不执行复杂任务。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_api_connection():
    """测试API连接"""
    print("🔍 测试API连接...")
    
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
        print("🚀 发送测试请求...")
        response = model.invoke("你好，请简单回复'API连接成功'")
        
        print(f"✅ API响应成功: {response.content}")
        return True
        
    except Exception as e:
        print(f"❌ API连接失败: {e}")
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
        messages = [HumanMessage(content="请使用execute_bash工具执行'echo hello'命令")]
        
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
        return False


def test_subgraph_creation():
    """测试子图创建"""
    print("\n🔍 测试子图创建...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        # 创建子图
        app = create_subgraph_agent()
        
        # 验证子图属性
        assert hasattr(app, 'invoke')
        assert hasattr(app, 'stream')
        
        print("✅ 子图创建成功")
        print("✅ 子图方法验证通过")
        return True
        
    except Exception as e:
        print(f"❌ 子图创建测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 API专用测试")
    print("=" * 40)
    
    # 运行测试
    tests = [
        ("API连接", test_api_connection),
        ("工具绑定", test_tool_binding),
        ("子图创建", test_subgraph_creation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 汇总结果
    print("\n" + "=" * 40)
    print("📊 测试结果汇总:")
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 API测试成功！系统API功能正常！")
    else:
        print("⚠️ 部分测试失败，需要进一步调试。")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


