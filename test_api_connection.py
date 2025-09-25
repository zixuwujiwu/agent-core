#!/usr/bin/env python3
"""
API连接测试脚本

这个脚本快速测试LLM API连接是否正常。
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
        import traceback
        traceback.print_exc()
        return False


def test_encapsulation_with_api():
    """测试封装工具是否能正常调用API"""
    print("\n🔍 测试封装工具API调用...")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建简单工具
        tool = create_simple_delegated_task_executor_tool()
        print("✅ 封装工具创建成功")
        
        # 测试工具调用（这会调用API）
        print("🚀 测试工具调用...")
        result = tool.invoke({
            "task_description": "显示当前时间",
            "task_guidance": "使用time命令"
        })
        
        print(f"✅ 工具调用成功: {result[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ 封装工具API调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🚀 API连接测试")
    print("=" * 40)
    
    # 运行测试
    tests = [
        ("API连接", test_api_connection),
        ("封装工具API调用", test_encapsulation_with_api),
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
        print("🎉 API连接正常！可以正常调用LLM API。")
    else:
        print("⚠️ 部分测试失败，API可能有问题。")
    
    sys.exit(0 if passed == total else 1)


