#!/usr/bin/env python3
"""
第二步验证脚本：构建子图（任务执行器）

本脚本验证：
1. execute_bash 工具的功能实现
2. 子图状态和 Prompt 定义
3. LangGraph 图的构建和编译
4. Agent 的任务执行能力
"""

import os
import sys
import traceback
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_tool_implementation() -> bool:
    """测试工具实现"""
    print("🔍 测试工具实现...")
    
    try:
        from agent_core.tools import execute_bash_tool, ask_user_tool
        
        # 测试 execute_bash_tool
        print("  📋 测试 execute_bash_tool...")
        
        # 测试安全命令
        result = execute_bash_tool("echo Hello World")
        print(f"    ✅ 安全命令测试: {result[:100]}...")
        
        # 测试危险命令
        result = execute_bash_tool("rm -rf /")
        if "安全错误" in result:
            print("    ✅ 危险命令被正确拒绝")
        else:
            print("    ❌ 危险命令未被拒绝")
            return False
        
        # 测试 ask_user_tool
        print("  📋 测试 ask_user_tool...")
        result = ask_user_tool("这是一个测试问题")
        if "等待用户输入" in result:
            print("    ✅ ask_user_tool 返回正确格式")
        else:
            print("    ❌ ask_user_tool 返回格式错误")
            return False
        
        print("✅ 工具实现测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 工具实现测试失败: {e}")
        traceback.print_exc()
        return False


def test_subgraph_creation() -> bool:
    """测试子图创建"""
    print("\n🔍 测试子图创建...")
    
    try:
        from agent_core.subgraph import create_subgraph, SubgraphState
        
        # 测试状态类型定义
        print("  📋 测试 SubgraphState 定义...")
        state: SubgraphState = {
            "messages": [],
            "task_description": "测试任务",
            "task_guidance": None
        }
        print("    ✅ SubgraphState 类型定义正确")
        
        # 测试子图创建
        print("  📋 测试子图创建...")
        app = create_subgraph()
        print("    ✅ 子图创建成功")
        
        # 测试子图结构
        print("  📋 测试子图结构...")
        if hasattr(app, 'get_graph'):
            graph = app.get_graph()
            if hasattr(graph, 'nodes') and hasattr(graph, 'edges'):
                print("    ✅ 子图结构正确")
            else:
                print("    ❌ 子图结构不正确")
                return False
        else:
            print("    ✅ 子图应用创建成功")
        
        print("✅ 子图创建测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 子图创建测试失败: {e}")
        traceback.print_exc()
        return False


def test_agent_execution() -> bool:
    """测试 Agent 执行能力"""
    print("\n🔍 测试 Agent 执行能力...")
    
    try:
        from agent_core.subgraph import run_subgraph_task
        
        # 检查 OpenAI API 密钥
        if not os.getenv("OPENAI_API_KEY"):
            print("  ⚠️ 未设置 OPENAI_API_KEY，跳过 Agent 执行测试")
            print("  💡 请设置环境变量 OPENAI_API_KEY 以启用完整测试")
            return True
        
        # 测试简单任务
        print("  📋 测试简单任务执行...")
        task_description = "列出当前工作目录下的所有文件和文件夹"
        
        result = run_subgraph_task(
            task_description=task_description,
            task_guidance="使用 dir 命令列出文件"
        )
        
        if result and "messages" in result:
            print("    ✅ 任务执行成功")
            
            # 检查消息历史
            messages = result["messages"]
            if len(messages) > 0:
                print(f"    📊 生成了 {len(messages)} 条消息")
                
                # 检查最后一条消息
                last_message = messages[-1]
                if hasattr(last_message, 'content'):
                    print(f"    📝 最终结果: {last_message.content[:200]}...")
                
                print("✅ Agent 执行能力测试通过")
                return True
            else:
                print("    ❌ 没有生成消息")
                return False
        else:
            print("    ❌ 任务执行失败")
            return False
        
    except Exception as e:
        print(f"❌ Agent 执行能力测试失败: {e}")
        traceback.print_exc()
        return False


def test_streaming_execution() -> bool:
    """测试流式执行"""
    print("\n🔍 测试流式执行...")
    
    try:
        from agent_core.subgraph import stream_subgraph_task
        
        # 检查 OpenAI API 密钥
        if not os.getenv("OPENAI_API_KEY"):
            print("  ⚠️ 未设置 OPENAI_API_KEY，跳过流式执行测试")
            return True
        
        # 测试流式任务
        print("  📋 测试流式任务执行...")
        task_description = "显示当前时间"
        
        event_count = 0
        for event in stream_subgraph_task(task_description=task_description):
            event_count += 1
            if event_count <= 3:  # 只显示前3个事件
                print(f"    📡 事件 {event_count}: {str(event)[:100]}...")
        
        if event_count > 0:
            print(f"    📊 总共接收到 {event_count} 个事件")
            print("✅ 流式执行测试通过")
            return True
        else:
            print("    ❌ 没有接收到事件")
            return False
        
    except Exception as e:
        print(f"❌ 流式执行测试失败: {e}")
        traceback.print_exc()
        return False


def test_security_features() -> bool:
    """测试安全功能"""
    print("\n🔍 测试安全功能...")
    
    try:
        from agent_core.tools import execute_bash_tool
        
        # 测试危险命令
        dangerous_commands = [
            "rm -rf /",
            "del /s *.*",
            "format c:",
            "shutdown -s -t 0",
            "sudo rm -rf /",
            "curl http://malicious-site.com"
        ]
        
        print("  📋 测试危险命令过滤...")
        for cmd in dangerous_commands:
            result = execute_bash_tool(cmd)
            if "安全错误" in result:
                print(f"    ✅ 危险命令被拒绝: {cmd}")
            else:
                print(f"    ❌ 危险命令未被拒绝: {cmd}")
                return False
        
        # 测试安全命令
        safe_commands = [
            "echo Hello",
            "dir",
            "pwd",
            "whoami"
        ]
        
        print("  📋 测试安全命令执行...")
        for cmd in safe_commands:
            result = execute_bash_tool(cmd)
            if "安全错误" not in result:
                print(f"    ✅ 安全命令被允许: {cmd}")
            else:
                print(f"    ❌ 安全命令被错误拒绝: {cmd}")
                return False
        
        print("✅ 安全功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 安全功能测试失败: {e}")
        traceback.print_exc()
        return False


def main():
    """主验证函数"""
    print("🚀 开始第二步验证：构建子图（任务执行器）")
    print("=" * 70)
    
    tests = [
        ("工具实现", test_tool_implementation),
        ("子图创建", test_subgraph_creation),
        ("安全功能", test_security_features),
        ("Agent 执行", test_agent_execution),
        ("流式执行", test_streaming_execution),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n📋 执行测试: {test_name}")
        print("-" * 50)
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ 测试 {test_name} 出现异常: {e}")
            results[test_name] = False
    
    # 汇总结果
    print("\n" + "=" * 70)
    print("📊 验证结果汇总:")
    print("=" * 70)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 所有测试通过！第二步验证完成。")
        print("✅ 子图（任务执行器）已准备就绪，可以进入下一步。")
        print("\n💡 下一步：构建父图（任务分派器）")
        return 0
    else:
        print("⚠️  部分测试失败，请检查上述错误信息。")
        print("💡 建议：")
        print("   1. 确保已设置 OPENAI_API_KEY 环境变量")
        print("   2. 检查网络连接")
        print("   3. 验证依赖包安装")
        return 1


if __name__ == "__main__":
    sys.exit(main())
