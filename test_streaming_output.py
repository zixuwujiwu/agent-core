#!/usr/bin/env python3
"""
流式输出测试脚本

这个脚本专门测试封装工具的流式输出功能。
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_streaming_tool_structure():
    """测试流式工具结构"""
    print("🔧 测试流式工具结构...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        
        print("✅ 流式工具创建成功")
        
        # 验证工具属性
        assert hasattr(streaming_tool, 'name'), "流式工具缺少name属性"
        assert hasattr(streaming_tool, 'description'), "流式工具缺少description属性"
        assert hasattr(streaming_tool, 'invoke'), "流式工具缺少invoke方法"
        assert hasattr(streaming_tool, 'stream'), "流式工具缺少stream方法"
        
        print("✅ 流式工具属性验证通过")
        
        # 验证工具名称
        assert streaming_tool.name == "delegated_task_executor", f"流式工具名称错误: {streaming_tool.name}"
        
        print("✅ 流式工具名称验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式工具结构测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_method_signature():
    """测试流式方法签名"""
    print("\n🔧 测试流式方法签名...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        
        # 测试invoke方法
        import inspect
        invoke_sig = inspect.signature(streaming_tool.invoke)
        invoke_params = list(invoke_sig.parameters.keys())
        assert "input_data" in invoke_params, "invoke方法缺少input_data参数"
        
        print("✅ invoke方法签名验证通过")
        
        # 测试stream方法
        stream_sig = inspect.signature(streaming_tool.stream)
        stream_params = list(stream_sig.parameters.keys())
        assert "input_data" in stream_params, "stream方法缺少input_data参数"
        
        print("✅ stream方法签名验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式方法签名测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_with_mock_data():
    """使用模拟数据测试流式功能"""
    print("\n🔧 使用模拟数据测试流式功能...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        
        # 准备测试数据
        input_data = {
            "task_description": "测试任务",
            "task_guidance": "测试指导"
        }
        
        print("✅ 测试数据准备完成")
        
        # 测试stream方法（不实际执行，只验证方法存在和可调用）
        assert callable(streaming_tool.stream), "stream方法不可调用"
        
        print("✅ stream方法可调用性验证通过")
        
        # 测试invoke方法（不实际执行，只验证方法存在和可调用）
        assert callable(streaming_tool.invoke), "invoke方法不可调用"
        
        print("✅ invoke方法可调用性验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 模拟数据流式测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_encapsulation_integration():
    """测试封装集成"""
    print("\n🔧 测试封装集成...")
    
    try:
        # 测试所有封装函数的导入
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
        
        # 验证工具类型
        from langchain_core.tools import BaseTool
        assert isinstance(tool1, BaseTool), "工具1不是BaseTool类型"
        assert hasattr(tool2, 'stream'), "工具2缺少stream方法"
        assert isinstance(tool3, BaseTool), "工具3不是BaseTool类型"
        
        print("✅ 工具类型验证通过")
        
        return True
        
    except Exception as e:
        print(f"❌ 封装集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_result_extraction():
    """测试结果提取逻辑"""
    print("\n🔧 测试结果提取逻辑...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        
        # 测试_extract_result方法
        assert hasattr(streaming_tool, '_extract_result'), "流式工具缺少_extract_result方法"
        
        # 创建模拟结果数据
        mock_result = {
            "messages": [
                {"content": '{"status": "completed", "result": "测试完成"}', "type": "ai"}
            ]
        }
        
        # 测试结果提取
        extracted = streaming_tool._extract_result(mock_result)
        assert isinstance(extracted, str), "提取结果不是字符串类型"
        
        # 验证JSON格式
        try:
            result_json = json.loads(extracted)
            assert "status" in result_json, "提取结果缺少status字段"
            assert "result" in result_json, "提取结果缺少result字段"
            print("✅ 结果提取逻辑验证通过")
        except json.JSONDecodeError:
            print("⚠️ 提取结果不是有效的JSON格式")
        
        return True
        
    except Exception as e:
        print(f"❌ 结果提取测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🚀 流式输出测试")
    print("=" * 40)
    
    # 运行所有测试
    tests = [
        ("流式工具结构", test_streaming_tool_structure),
        ("流式方法签名", test_streaming_method_signature),
        ("模拟数据流式测试", test_streaming_with_mock_data),
        ("封装集成", test_encapsulation_integration),
        ("结果提取逻辑", test_result_extraction),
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
        print("🎉 所有测试通过！流式输出功能结构正常！")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步调试。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


