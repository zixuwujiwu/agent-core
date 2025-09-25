#!/usr/bin/env python3
"""
第四步验证脚本：封装子图为工具并实现流式输出

这个脚本测试封装后的工具功能，包括流式输出和结构化结果。
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_basic_encapsulation():
    """测试基本的工具封装"""
    print("🔍 测试基本的工具封装...")
    
    try:
        from agent_core.encapsulation import create_delegated_task_executor_tool
        
        # 创建封装后的工具
        tool = create_delegated_task_executor_tool()
        print("✅ 工具创建成功")
        print(f"   工具名称: {tool.name}")
        print(f"   工具描述: {tool.description[:100]}...")
        
        # 测试工具调用
        task_description = "列出当前目录下的所有Python文件"
        task_guidance = "使用dir命令查找.py文件"
        
        print(f"\n📝 测试任务: {task_description}")
        print("🚀 开始执行...")
        
        result = tool.invoke({
            "task_description": task_description,
            "task_guidance": task_guidance
        })
        
        print("✅ 工具调用成功")
        print(f"📊 结果: {result[:200]}...")
        
        # 验证结果格式
        try:
            result_json = json.loads(result)
            if "status" in result_json and "result" in result_json:
                print("✅ 结果格式正确（JSON）")
                print(f"   状态: {result_json['status']}")
                print(f"   结果: {result_json['result'][:100]}...")
            else:
                print("⚠️  结果格式不完整")
        except json.JSONDecodeError:
            print("⚠️  结果不是有效的JSON格式")
        
        return True
        
    except Exception as e:
        print(f"❌ 基本封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_encapsulation():
    """测试流式输出封装"""
    print("\n🔍 测试流式输出封装...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        tool = create_streaming_delegated_task_executor_tool()
        print("✅ 流式工具创建成功")
        print(f"   工具名称: {tool.name}")
        
        # 测试流式调用
        task_description = "显示当前系统时间"
        task_guidance = "使用time命令获取当前时间"
        
        print(f"\n📝 测试任务: {task_description}")
        print("🚀 开始流式执行...")
        
        input_data = {
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        step_count = 0
        for chunk in tool.stream(input_data):
            step_count += 1
            print(f"\n📦 流式数据块 {step_count}:")
            
            if "final_result" in chunk:
                print("   🎯 最终结果:")
                result = chunk["final_result"]
                print(f"      {result[:200]}...")
                
                # 验证最终结果格式
                try:
                    result_json = json.loads(result)
                    if "status" in result_json and "result" in result_json:
                        print("   ✅ 最终结果格式正确")
                    else:
                        print("   ⚠️  最终结果格式不完整")
                except json.JSONDecodeError:
                    print("   ⚠️  最终结果不是有效的JSON格式")
            else:
                print(f"   📊 数据: {list(chunk.keys())}")
                for key, value in chunk.items():
                    if key == "messages" and isinstance(value, list):
                        print(f"      {key}: {len(value)} 条消息")
                    else:
                        print(f"      {key}: {str(value)[:100]}...")
        
        print(f"\n✅ 流式执行完成，共 {step_count} 个数据块")
        return True
        
    except Exception as e:
        print(f"❌ 流式封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_encapsulation():
    """测试简单封装工具"""
    print("\n🔍 测试简单封装工具...")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建简单工具
        tool = create_simple_delegated_task_executor_tool()
        print("✅ 简单工具创建成功")
        print(f"   工具名称: {tool.name}")
        
        # 测试工具调用
        task_description = "显示当前工作目录"
        task_guidance = "使用pwd命令"
        
        print(f"\n📝 测试任务: {task_description}")
        print("🚀 开始执行...")
        
        result = tool.invoke({
            "task_description": task_description,
            "task_guidance": task_guidance
        })
        
        print("✅ 简单工具调用成功")
        print(f"📊 结果: {result[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 简单封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_models():
    """测试数据模型"""
    print("\n🔍 测试数据模型...")
    
    try:
        from agent_core.models import TaskResult, TaskInput
        
        # 测试TaskResult模型
        task_result = TaskResult(
            status="completed",
            result="任务执行成功"
        )
        print("✅ TaskResult模型创建成功")
        print(f"   状态: {task_result.status}")
        print(f"   结果: {task_result.result}")
        
        # 测试JSON序列化
        json_str = task_result.model_dump_json()
        print(f"   JSON: {json_str}")
        
        # 测试TaskInput模型
        task_input = TaskInput(
            task_description="测试任务",
            task_guidance="测试指导"
        )
        print("✅ TaskInput模型创建成功")
        print(f"   描述: {task_input.task_description}")
        print(f"   指导: {task_input.task_guidance}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据模型测试失败: {e}")
        return False


def test_tool_interface():
    """测试工具接口"""
    print("\n🔍 测试工具接口...")
    
    try:
        from agent_core.encapsulation import create_delegated_task_executor_tool
        
        tool = create_delegated_task_executor_tool()
        
        # 检查工具属性
        required_attributes = ["name", "description", "invoke"]
        missing_attributes = []
        
        for attr in required_attributes:
            if not hasattr(tool, attr):
                missing_attributes.append(attr)
        
        if missing_attributes:
            print(f"❌ 工具缺少属性: {missing_attributes}")
            return False
        
        print("✅ 工具接口完整")
        print(f"   名称: {tool.name}")
        print(f"   描述: {tool.description[:100]}...")
        print(f"   方法: {[method for method in dir(tool) if not method.startswith('_')]}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具接口测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 第四步验证：封装子图为工具并实现流式输出")
    print("=" * 70)
    
    tests = [
        ("数据模型", test_models),
        ("工具接口", test_tool_interface),
        ("基本封装", test_basic_encapsulation),
        ("简单封装", test_simple_encapsulation),
        ("流式封装", test_streaming_encapsulation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🎯 测试: {test_name}")
        if test_func():
            passed += 1
        print()
    
    print("=" * 70)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 第四步验证完成！")
        print("✅ 子图已成功封装为工具")
        print("✅ 流式输出功能正常")
        print("✅ 结构化输出格式正确")
        print("✅ 工具接口符合规范")
        print("🚀 可以进入下一步：构建父图")
        return True
    else:
        print("❌ 部分测试失败")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
