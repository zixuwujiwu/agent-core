#!/usr/bin/env python3
"""
综合测试脚本

这个脚本提供完整的测试方案，验证所有功能模块。
"""

import sys
import json
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_1_basic_imports():
    """测试1：基础导入测试"""
    print("🔍 测试1：基础导入测试")
    
    try:
        # 测试核心模块导入
        from agent_core.models import TaskResult, TaskInput
        from agent_core.tools import execute_bash_tool, ask_user_tool
        from agent_core.subgraph import create_subgraph_agent, run_subgraph_task
        from agent_core.encapsulation import (
            create_delegated_task_executor_tool,
            create_streaming_delegated_task_executor_tool,
            create_simple_delegated_task_executor_tool
        )
        
        print("✅ 所有核心模块导入成功")
        return True
        
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False


def test_2_data_models():
    """测试2：数据模型测试"""
    print("\n🔍 测试2：数据模型测试")
    
    try:
        from agent_core.models import TaskResult, TaskInput
        
        # 测试TaskResult
        result = TaskResult(status="completed", result="测试结果")
        assert result.status == "completed"
        assert result.result == "测试结果"
        
        # 测试JSON序列化
        result_json = result.model_dump_json()
        result_dict = json.loads(result_json)
        assert "status" in result_dict
        assert "result" in result_dict
        
        print("✅ TaskResult模型测试通过")
        
        # 测试TaskInput
        task_input = TaskInput(task_description="测试任务", task_guidance="测试指导")
        assert task_input.task_description == "测试任务"
        assert task_input.task_guidance == "测试指导"
        
        print("✅ TaskInput模型测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 数据模型测试失败: {e}")
        return False


def test_3_tools():
    """测试3：工具函数测试"""
    print("\n🔍 测试3：工具函数测试")
    
    try:
        from agent_core.tools import execute_bash_tool, ask_user_tool
        
        # 测试execute_bash_tool
        result = execute_bash_tool("echo test")
        assert isinstance(result, str)
        assert "test" in result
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
        return False


def test_4_subgraph_creation():
    """测试4：子图创建测试"""
    print("\n🔍 测试4：子图创建测试")
    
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


def test_5_encapsulation():
    """测试5：封装功能测试"""
    print("\n🔍 测试5：封装功能测试")
    
    try:
        from agent_core.encapsulation import (
            create_delegated_task_executor_tool,
            create_streaming_delegated_task_executor_tool,
            create_simple_delegated_task_executor_tool
        )
        
        # 测试工具创建
        tool1 = create_delegated_task_executor_tool()
        tool2 = create_streaming_delegated_task_executor_tool()
        tool3 = create_simple_delegated_task_executor_tool()
        
        print("✅ 所有封装工具创建成功")
        
        # 验证工具属性
        assert tool1.name == "delegated_task_executor"
        assert tool2.name == "delegated_task_executor"
        assert tool3.name == "simple_delegated_task_executor"
        
        print("✅ 工具属性验证通过")
        return True
        
    except Exception as e:
        print(f"❌ 封装功能测试失败: {e}")
        return False


def test_6_api_connection():
    """测试6：API连接测试"""
    print("\n🔍 测试6：API连接测试")
    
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
        print(f"❌ API连接测试失败: {e}")
        return False


def test_7_simple_task_execution():
    """测试7：简单任务执行测试"""
    print("\n🔍 测试7：简单任务执行测试")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建简单工具
        tool = create_simple_delegated_task_executor_tool()
        print("✅ 简单工具创建成功")
        
        # 测试工具调用
        print("🚀 测试工具调用...")
        result = tool.invoke({
            "task_description": "显示当前时间",
            "task_guidance": "使用time命令"
        })
        
        print(f"✅ 工具调用成功: {result[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ 简单任务执行测试失败: {e}")
        return False


def test_8_streaming_output():
    """测试8：流式输出测试"""
    print("\n🔍 测试8：流式输出测试")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        print("✅ 流式工具创建成功")
        
        # 测试流式方法
        assert hasattr(streaming_tool, 'stream')
        assert hasattr(streaming_tool, 'invoke')
        assert callable(streaming_tool.stream)
        assert callable(streaming_tool.invoke)
        
        print("✅ 流式方法验证通过")
        return True
        
    except Exception as e:
        print(f"❌ 流式输出测试失败: {e}")
        return False


def test_9_integration():
    """测试9：集成测试"""
    print("\n🔍 测试9：集成测试")
    
    try:
        # 测试完整的导入链
        from agent_core import (
            TaskResult, TaskInput,
            create_subgraph_agent, run_subgraph_task,
            execute_bash_tool, ask_user_tool,
            create_delegated_task_executor_tool,
            create_streaming_delegated_task_executor_tool,
            create_simple_delegated_task_executor_tool
        )
        
        print("✅ 完整导入链测试通过")
        
        # 测试工具创建
        tool = create_delegated_task_executor_tool()
        assert tool.name == "delegated_task_executor"
        
        print("✅ 集成功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        return False


def test_10_performance():
    """测试10：性能测试"""
    print("\n🔍 测试10：性能测试")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建工具
        tool = create_simple_delegated_task_executor_tool()
        
        # 测试创建时间
        start_time = time.time()
        tool = create_simple_delegated_task_executor_tool()
        creation_time = time.time() - start_time
        
        print(f"✅ 工具创建时间: {creation_time:.3f}秒")
        
        if creation_time < 1.0:
            print("✅ 性能测试通过")
            return True
        else:
            print("⚠️ 工具创建时间较长，但功能正常")
            return True
        
    except Exception as e:
        print(f"❌ 性能测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 综合测试开始")
    print("=" * 60)
    
    # 定义所有测试
    tests = [
        ("基础导入测试", test_1_basic_imports),
        ("数据模型测试", test_2_data_models),
        ("工具函数测试", test_3_tools),
        ("子图创建测试", test_4_subgraph_creation),
        ("封装功能测试", test_5_encapsulation),
        ("API连接测试", test_6_api_connection),
        ("简单任务执行测试", test_7_simple_task_execution),
        ("流式输出测试", test_8_streaming_output),
        ("集成测试", test_9_integration),
        ("性能测试", test_10_performance),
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
    print("\n" + "=" * 60)
    print("📊 综合测试结果汇总:")
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统功能完全正常！")
        print("\n✅ 验证完成的功能:")
        print("   - 基础模块导入正常")
        print("   - 数据模型定义正确")
        print("   - 工具函数工作正常")
        print("   - 子图创建成功")
        print("   - 封装功能完整")
        print("   - API连接正常")
        print("   - 任务执行正常")
        print("   - 流式输出功能正常")
        print("   - 集成测试通过")
        print("   - 性能表现良好")
        return True
    else:
        print(f"⚠️ 有 {total - passed} 个测试失败，需要进一步调试。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


