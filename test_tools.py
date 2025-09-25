#!/usr/bin/env python3
"""
简单工具测试脚本

直接测试 execute_bash 工具的功能
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_core.tools import execute_bash_tool, ask_user_tool


def test_basic_commands():
    """测试基本命令"""
    print("🔧 测试基本命令执行")
    print("=" * 50)
    
    # 测试命令列表
    test_commands = [
        "echo Hello from Python!",
        "dir",
        "pwd",
        "whoami",
        "date /t",
        "time /t"
    ]
    
    for cmd in test_commands:
        print(f"\n📋 执行命令: {cmd}")
        print("-" * 30)
        try:
            result = execute_bash_tool(cmd)
            print(result)
        except Exception as e:
            print(f"❌ 错误: {e}")


def test_security():
    """测试安全功能"""
    print("\n\n🔒 测试安全功能")
    print("=" * 50)
    
    # 危险命令测试
    dangerous_commands = [
        "rm -rf /",
        "del /s *.*",
        "format c:",
        "shutdown -s -t 0"
    ]
    
    for cmd in dangerous_commands:
        print(f"\n📋 测试危险命令: {cmd}")
        print("-" * 30)
        result = execute_bash_tool(cmd)
        if "安全错误" in result:
            print("✅ 危险命令被正确拒绝")
        else:
            print("❌ 危险命令未被拒绝")


def test_ask_user():
    """测试 ask_user 工具"""
    print("\n\n❓ 测试 ask_user 工具")
    print("=" * 50)
    
    test_questions = [
        "请确认这个操作是否正确？",
        "您希望如何处理这个文件？",
        "请输入您的选择："
    ]
    
    for question in test_questions:
        print(f"\n📋 测试问题: {question}")
        print("-" * 30)
        result = ask_user_tool(question)
        print(result)


def interactive_test():
    """交互式测试"""
    print("\n\n🎮 交互式测试")
    print("=" * 50)
    print("输入命令进行测试（输入 'quit' 退出）")
    
    while True:
        try:
            command = input("\n🔧 请输入命令: ").strip()
            
            if command.lower() in ['quit', 'exit', 'q']:
                print("👋 退出测试")
                break
            
            if not command:
                continue
            
            print(f"\n📋 执行命令: {command}")
            print("-" * 30)
            result = execute_bash_tool(command)
            print(result)
            
        except KeyboardInterrupt:
            print("\n👋 退出测试")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


def main():
    """主函数"""
    print("🚀 工具功能测试")
    print("=" * 60)
    
    # 运行所有测试
    test_basic_commands()
    test_security()
    test_ask_user()
    
    # 询问是否进行交互式测试
    print("\n" + "=" * 60)
    choice = input("是否进行交互式测试？(y/n): ").strip().lower()
    
    if choice in ['y', 'yes', '是']:
        interactive_test()
    
    print("\n🎉 测试完成！")


if __name__ == "__main__":
    main()
