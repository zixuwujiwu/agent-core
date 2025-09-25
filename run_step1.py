#!/usr/bin/env python3
"""
步骤1验证脚本

这个脚本验证：
1. 项目环境和依赖已正确安装
2. 可以成功从 agent_core.tools 导入 ExecuteBash 和 AskUser 模型
3. 可以创建这些 Pydantic 模型的实例并访问其字段
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """测试工具模型的导入"""
    print("🔍 测试工具模型导入...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser, execute_bash_tool, ask_user_tool
        print("✅ 成功导入 ExecuteBash 和 AskUser 模型")
        print("✅ 成功导入工具函数")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False

def test_model_creation():
    """测试Pydantic模型的创建和字段访问"""
    print("\n🔍 测试模型创建和字段访问...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser
        
        # 测试 ExecuteBash 模型
        bash_cmd = ExecuteBash(command="ls -la")
        print(f"✅ ExecuteBash 模型创建成功: {bash_cmd.command}")
        
        # 测试 AskUser 模型
        user_question = AskUser(question="请确认您要执行这个操作吗？")
        print(f"✅ AskUser 模型创建成功: {user_question.question}")
        
        return True
    except Exception as e:
        print(f"❌ 模型创建失败: {e}")
        return False

def test_tool_functions():
    """测试工具函数的基本调用"""
    print("\n🔍 测试工具函数调用...")
    
    try:
        from agent_core.tools import execute_bash_tool, ask_user_tool
        
        # 测试 bash 工具函数
        bash_result = execute_bash_tool("echo 'Hello World'")
        print(f"✅ execute_bash_tool 调用成功: {bash_result}")
        
        # 测试用户提问工具函数
        question_result = ask_user_tool("这是一个测试问题")
        print(f"✅ ask_user_tool 调用成功: {question_result}")
        
        return True
    except Exception as e:
        print(f"❌ 工具函数调用失败: {e}")
        return False

def main():
    """主验证函数"""
    print("🚀 开始步骤1验证...")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        test_imports,
        test_model_creation,
        test_tool_functions
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 验证结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 步骤1验证完成！所有测试都通过了。")
        print("✅ 项目基础设置成功，可以进入下一步。")
        return True
    else:
        print("❌ 部分测试失败，请检查项目设置。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

