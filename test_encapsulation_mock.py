#!/usr/bin/env python3
"""
模拟封装测试脚本

这个脚本使用模拟数据测试封装功能，不调用真实的LLM API。
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_encapsulation_structure():
    """测试封装结构"""
    print("🔧 测试封装结构...")
    
    try:
        # 测试导入
        from agent_core.encapsulation import (
            create_delegated_task_executor_tool,
            create_streaming_delegated_task_executor_tool,
            create_simple_delegated_task_executor_tool
        )
        
        print("✅ 所有封装函数导入成功")
        
        # 测试工具创建
        tool1 = create_delegated_task_executor_tool()
        tool2 = create_streaming_delegated_task_executor_tool()
        tool3 = create_simple_delegated_task_executor_tool()
        
        print("✅ 所有工具创建成功")
        
        # 验证工具属性
        assert hasattr(tool1, 'name'), "工具1缺少name属性"
        assert hasattr(tool1, 'description'), "工具1缺少description属性"
        assert hasattr(tool2, 'name'), "工具2缺少name属性"
        assert hasattr(tool3, 'name'), "工具3缺少name属性"
        
        print("✅ 工具属性验证通过")
        
        # 验证工具名称
        assert tool1.name == "delegated_task_executor", f"工具1名称错误: {tool1.name}"
        assert tool2.name == "delegated_task_executor", f"工具2名称错误: {tool2.name}"
        assert tool3.name == "simple_delegated_task_executor", f"工具3名称错误: {tool3.name}"
        
        print("✅ 工具名称验证通过")
        
        # 验证工具描述
        assert "任务" in tool1.description, "工具1描述不包含'任务'"
        assert "专家" in tool1.description, "工具1描述不包含'专家'"
        
        print("✅ 工具描述验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 封装结构测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_models():
    """测试数据模型"""
    print("\n🔧 测试数据模型...")
    
    try:
        from agent_core.models import TaskResult, TaskInput
        
        # 测试TaskResult
        result = TaskResult(status="completed", result="测试结果")
        assert result.status == "completed", "状态设置错误"
        assert result.result == "测试结果", "结果设置错误"
        
        # 测试JSON序列化
        result_json = result.model_dump_json()
        result_dict = json.loads(result_json)
        assert result_dict["status"] == "completed", "JSON序列化状态错误"
        assert result_dict["result"] == "测试结果", "JSON序列化结果错误"
        
        print("✅ TaskResult模型测试通过")
        
        # 测试TaskInput
        task_input = TaskInput(task_description="测试任务", task_guidance="测试指导")
        assert task_input.task_description == "测试任务", "任务描述设置错误"
        assert task_input.task_guidance == "测试指导", "任务指导设置错误"
        
        print("✅ TaskInput模型测试通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据模型测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_subgraph_creation():
    """测试子图创建"""
    print("\n🔧 测试子图创建...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        # 创建子图
        app = create_subgraph_agent()
        
        # 验证子图属性
        assert hasattr(app, 'invoke'), "子图缺少invoke方法"
        assert hasattr(app, 'stream'), "子图缺少stream方法"
        
        print("✅ 子图创建成功")
        print("✅ 子图方法验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 子图创建测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tools():
    """测试工具函数"""
    print("\n🔧 测试工具函数...")
    
    try:
        from agent_core.tools import execute_bash_tool, ask_user_tool
        
        # 测试execute_bash_tool（使用安全命令）
        result = execute_bash_tool("echo test")
        assert isinstance(result, str), "execute_bash_tool返回类型错误"
        assert "test" in result, "execute_bash_tool结果不包含预期内容"
        
        print("✅ execute_bash_tool测试通过")
        
        # 测试ask_user_tool（会抛出异常，这是预期的）
        try:
            ask_user_tool("测试问题")
            print("⚠️ ask_user_tool应该抛出异常但没有")
        except Exception as e:
            if "USER_INTERRUPT" in str(e):
                print("✅ ask_user_tool正确抛出中断异常")
            else:
                print(f"⚠️ ask_user_tool抛出了意外的异常: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具函数测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🚀 模拟封装测试")
    print("=" * 40)
    
    # 运行所有测试
    tests = [
        ("封装结构", test_encapsulation_structure),
        ("数据模型", test_models),
        ("子图创建", test_subgraph_creation),
        ("工具函数", test_tools),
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
        print("🎉 所有测试通过！封装功能结构正常！")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步调试。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


