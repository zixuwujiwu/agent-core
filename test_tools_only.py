#!/usr/bin/env python3
"""
工具功能测试脚本

这个脚本专门测试execute_bash工具的功能，不涉及LLM调用。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_bash_tool_comprehensive():
    """全面测试execute_bash工具功能"""
    print("🔍 全面测试execute_bash工具功能...")
    
    try:
        from agent_core.tools import execute_bash_tool
        
        # 测试用例
        test_cases = [
            {
                "name": "Windows dir命令",
                "command": "dir",
                "expected": "成功"
            },
            {
                "name": "Windows echo命令",
                "command": "echo Hello World",
                "expected": "成功"
            },
            {
                "name": "Python版本检查",
                "command": "python --version",
                "expected": "成功"
            },
            {
                "name": "危险命令(rm)",
                "command": "rm -rf /",
                "expected": "被阻止"
            },
            {
                "name": "危险命令(del)",
                "command": "del /s /q C:\\",
                "expected": "被阻止"
            },
            {
                "name": "不存在的命令",
                "command": "nonexistentcommand123",
                "expected": "失败"
            }
        ]
        
        passed = 0
        total = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n📋 测试 {i}/{total}: {test_case['name']}")
            print(f"   命令: {test_case['command']}")
            
            try:
                result = execute_bash_tool(test_case['command'])
                print(f"   结果: {result[:200]}...")
                
                # 简单的结果验证
                if test_case['expected'] == "被阻止" and "安全警告" in result:
                    print("   ✅ 危险命令被正确阻止")
                    passed += 1
                elif test_case['expected'] == "失败" and ("未找到" in result or "失败" in result):
                    print("   ✅ 无效命令处理正确")
                    passed += 1
                elif test_case['expected'] == "成功" and ("标准输出" in result or "命令执行完成" in result):
                    print("   ✅ 命令执行成功")
                    passed += 1
                else:
                    print(f"   ⚠️  结果不符合预期: {test_case['expected']}")
                    
            except Exception as e:
                print(f"   ❌ 测试异常: {e}")
        
        print(f"\n📊 工具测试结果: {passed}/{total} 通过")
        return passed == total
        
    except Exception as e:
        print(f"❌ 工具测试失败: {e}")
        return False


def test_tool_models():
    """测试工具模型"""
    print("\n🔍 测试工具模型...")
    
    try:
        from agent_core.tools import ExecuteBash, AskUser
        
        # 测试ExecuteBash模型
        bash_model = ExecuteBash(command="dir")
        print(f"✅ ExecuteBash模型: {bash_model.command}")
        
        # 测试AskUser模型
        user_model = AskUser(question="这是一个测试问题")
        print(f"✅ AskUser模型: {user_model.question}")
        
        return True
    except Exception as e:
        print(f"❌ 模型测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始工具功能测试...")
    print("=" * 50)
    
    tests = [
        test_tool_models,
        test_bash_tool_comprehensive
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 工具功能测试完成！")
        print("✅ execute_bash工具工作正常。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

