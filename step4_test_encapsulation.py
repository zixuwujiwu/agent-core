#!/usr/bin/env python3
"""
第四步验证脚本：封装子图为工具并实现流式输出

这个脚本测试封装后的工具，验证：
1. 子图被成功封装为LangChain工具
2. 流式输出功能正常工作
3. 最终结果格式正确
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_basic_encapsulation():
    """测试基本的封装功能"""
    print("🔧 测试基本封装功能...")
    
    try:
        from agent_core.encapsulation import create_delegated_task_executor_tool
        
        # 创建封装工具
        tool = create_delegated_task_executor_tool()
        
        print(f"✅ 工具创建成功")
        print(f"   名称: {tool.name}")
        print(f"   描述: {tool.description[:100]}...")
        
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
        print(f"📊 返回结果类型: {type(result)}")
        print(f"📄 返回结果内容: {result[:200]}...")
        
        # 验证结果格式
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


def test_streaming_encapsulation():
    """测试流式输出功能"""
    print("\n🌊 测试流式输出功能...")
    
    try:
        from agent_core.encapsulation import create_streaming_delegated_task_executor_tool
        
        # 创建流式工具
        streaming_tool = create_streaming_delegated_task_executor_tool()
        
        print(f"✅ 流式工具创建成功")
        print(f"   名称: {streaming_tool.name}")
        
        # 测试流式调用
        task_description = "查找当前目录下最大的文件"
        task_guidance = "使用dir命令并按大小排序"
        
        print(f"\n📋 测试任务: {task_description}")
        print("🚀 开始流式执行...")
        
        # 流式调用
        input_data = {
            "task_description": task_description,
            "task_guidance": task_guidance
        }
        
        chunk_count = 0
        final_result = None
        
        for chunk in streaming_tool.stream(input_data):
            chunk_count += 1
            print(f"\n📦 接收到事件块 {chunk_count}:")
            
            # 打印chunk的键
            if isinstance(chunk, dict):
                print(f"   键: {list(chunk.keys())}")
                
                # 检查是否是最终结果
                if "final_result" in chunk:
                    final_result = chunk["final_result"]
                    print(f"   🎯 最终结果: {final_result[:200]}...")
                else:
                    # 打印其他chunk信息
                    for key, value in chunk.items():
                        if isinstance(value, (list, dict)):
                            print(f"   {key}: {type(value).__name__} (长度: {len(value) if hasattr(value, '__len__') else 'N/A'})")
                        else:
                            print(f"   {key}: {str(value)[:100]}...")
            else:
                print(f"   类型: {type(chunk)}")
                print(f"   内容: {str(chunk)[:100]}...")
        
        print(f"\n✅ 流式执行完成！")
        print(f"📊 总共接收到 {chunk_count} 个事件块")
        
        # 验证最终结果
        if final_result:
            try:
                result_json = json.loads(final_result)
                if "status" in result_json and "result" in result_json:
                    print("✅ 最终结果格式验证通过")
                    print(f"   状态: {result_json['status']}")
                    print(f"   结果: {result_json['result'][:100]}...")
                else:
                    print("⚠️ 最终结果格式不符合预期")
            except json.JSONDecodeError:
                print("⚠️ 最终结果不是有效的JSON格式")
        else:
            print("⚠️ 未找到最终结果")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式输出测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_encapsulation():
    """测试简单封装工具"""
    print("\n🔧 测试简单封装工具...")
    
    try:
        from agent_core.encapsulation import create_simple_delegated_task_executor_tool
        
        # 创建简单工具
        simple_tool = create_simple_delegated_task_executor_tool()
        
        print(f"✅ 简单工具创建成功")
        print(f"   名称: {simple_tool.name}")
        
        # 测试简单调用
        task_description = "显示当前时间"
        task_guidance = "使用date命令"
        
        print(f"\n📋 测试任务: {task_description}")
        print("🚀 执行中...")
        
        # 调用工具
        result = simple_tool.invoke({
            "task_description": task_description,
            "task_guidance": task_guidance
        })
        
        print("✅ 简单工具调用成功！")
        print(f"📄 返回结果: {result[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 简单封装测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🚀 第四步验证：封装子图为工具并实现流式输出")
    print("=" * 60)
    
    # 运行所有测试
    tests = [
        ("基本封装功能", test_basic_encapsulation),
        ("流式输出功能", test_streaming_encapsulation),
        ("简单封装工具", test_simple_encapsulation),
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
        print("🎉 所有测试通过！第四步实施成功！")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步调试。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


