#!/usr/bin/env python3
"""
第一步验证脚本：项目设置与工具定义

本脚本验证：
1. 项目环境和依赖已正确安装
2. 可以成功从 agent_core.tools 导入 ExecuteBash 和 AskUser 模型
3. 可以创建这些 Pydantic 模型的实例并访问其字段
"""

import sys
import traceback
from typing import Dict, Any


def test_imports() -> bool:
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser
        print("✅ 成功导入 ExecuteBash 和 AskUser 模型")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 意外错误: {e}")
        return False


def test_model_creation() -> bool:
    """测试模型实例创建"""
    print("\n🔍 测试模型实例创建...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser
        
        # 测试 ExecuteBash 模型
        bash_tool = ExecuteBash(command="ls -la")
        print(f"✅ ExecuteBash 实例创建成功: {bash_tool.command}")
        
        # 测试 AskUser 模型
        ask_tool = AskUser(question="请确认这个操作是否正确？")
        print(f"✅ AskUser 实例创建成功: {ask_tool.question}")
        
        return True
    except Exception as e:
        print(f"❌ 模型创建失败: {e}")
        traceback.print_exc()
        return False


def test_model_validation() -> bool:
    """测试模型验证功能"""
    print("\n🔍 测试模型验证功能...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser
        from pydantic import ValidationError
        
        # 测试有效输入
        valid_bash = ExecuteBash(command="echo 'Hello World'")
        valid_ask = AskUser(question="这是一个有效的问题吗？")
        print("✅ 有效输入验证通过")
        
        # 测试无效输入（空字符串）
        try:
            invalid_bash = ExecuteBash(command="")
            print("❌ 空命令应该被拒绝")
            return False
        except ValidationError:
            print("✅ 空命令正确被拒绝")
        
        try:
            invalid_ask = AskUser(question="")
            print("❌ 空问题应该被拒绝")
            return False
        except ValidationError:
            print("✅ 空问题正确被拒绝")
        
        # 测试过长输入
        try:
            long_command = ExecuteBash(command="x" * 1001)  # 超过1000字符限制
            print("❌ 过长命令应该被拒绝")
            return False
        except ValidationError:
            print("✅ 过长命令正确被拒绝")
        
        try:
            long_question = AskUser(question="x" * 501)  # 超过500字符限制
            print("❌ 过长问题应该被拒绝")
            return False
        except ValidationError:
            print("✅ 过长问题正确被拒绝")
        
        return True
    except Exception as e:
        print(f"❌ 模型验证测试失败: {e}")
        traceback.print_exc()
        return False


def test_dependencies() -> bool:
    """测试核心依赖是否可用"""
    print("\n🔍 测试核心依赖...")
    
    dependencies = [
        ("pydantic", "Pydantic 数据验证库"),
        ("langchain", "LangChain 核心库"),
        ("langgraph", "LangGraph 图执行库"),
        ("langchain_openai", "LangChain OpenAI 集成"),
        ("langchain_core", "LangChain 核心组件"),
    ]
    
    available_count = 0
    total_count = len(dependencies)
    
    for module_name, description in dependencies:
        try:
            __import__(module_name)
            print(f"✅ {description} ({module_name}) 可用")
            available_count += 1
        except ImportError:
            print(f"❌ {description} ({module_name}) 不可用")
    
    # 如果至少 3 个核心依赖可用，认为基本满足要求
    print(f"\n📊 依赖可用性: {available_count}/{total_count}")
    return available_count >= 3


def main():
    """主验证函数"""
    print("🚀 开始第一步验证：项目设置与工具定义")
    print("=" * 60)
    
    tests = [
        ("依赖检查", test_dependencies),
        ("模块导入", test_imports),
        ("模型创建", test_model_creation),
        ("模型验证", test_model_validation),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n📋 执行测试: {test_name}")
        print("-" * 40)
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ 测试 {test_name} 出现异常: {e}")
            results[test_name] = False
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 验证结果汇总:")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！第一步验证完成。")
        print("✅ 项目环境和工具模型已准备就绪，可以进入下一步。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查上述错误信息。")
        print("💡 建议：")
        print("   1. 确保已运行 'poetry install' 安装依赖")
        print("   2. 检查 Python 版本是否 >= 3.9")
        print("   3. 验证项目结构是否正确")
        return 1


if __name__ == "__main__":
    sys.exit(main())