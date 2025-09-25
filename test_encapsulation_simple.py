#!/usr/bin/env python3
"""
简单的封装测试脚本

这个脚本进行一个快速的封装功能测试。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_simple_encapsulation():
    """测试简单封装功能"""
    print("🔧 测试简单封装功能...")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建简单工具
        tool = create_simple_delegated_task_executor_tool()
        
        print(f"✅ 工具创建成功")
        print(f"   名称: {tool.name}")
        
        # 测试简单调用
        task_description = "显示当前时间"
        task_guidance = "使用date命令"
        
        print(f"\n📋 测试任务: {task_description}")
        print("🚀 执行中...")
        
        # 调用工具
        result = tool.invoke({
            "task_description": task_description,
            "task_guidance": task_guidance
        })
        
        print("✅ 简单工具调用成功！")
        print(f"📄 返回结果: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 简单封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_basic_encapsulation():
    """测试基本封装功能"""
    print("\n🔧 测试基本封装功能...")
    
    try:
        from agent_core.encapsulation import create_delegated_task_executor_tool
        
        # 创建封装工具
        tool = create_delegated_task_executor_tool()
        
        print(f"✅ 工具创建成功")
        print(f"   名称: {tool.name}")
        
        # 测试工具调用
        task_description = "显示当前目录的内容"
        task_guidance = "使用dir命令"
        
        print(f"\n📋 测试任务: {task_description}")
        print("🚀 执行中...")
        
        # 调用工具
        result = tool.invoke({
            "task_description": task_description,
            "task_guidance": task_guidance
        })
        
        print("✅ 工具调用成功！")
        print(f"📄 返回结果: {result}")
        
        # 验证结果格式
        import json
        try:
            result_json = json.loads(result)
            if "status" in result_json and "result" in result_json:
                print("✅ 结果格式验证通过")
                print(f"   状态: {result_json['status']}")
                print(f"   结果: {result_json['result'][:100]}...")
            else:
                print("⚠️ 结果格式不符合预期")
        except json.JSONDecodeError:
            print("⚠️ 结果不是有效的JSON格式")
        
        return True
        
    except Exception as e:
        print(f"❌ 基本封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🚀 简单封装测试")
    print("=" * 40)
    
    # 运行测试
    tests = [
        ("简单封装功能", test_simple_encapsulation),
        ("基本封装功能", test_basic_encapsulation),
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
        print("🎉 所有测试通过！封装功能正常！")
    else:
        print("⚠️ 部分测试失败，需要进一步调试。")
    
    sys.exit(0 if passed == total else 1)