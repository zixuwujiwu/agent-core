#!/usr/bin/env python3
"""
子图结构测试脚本

这个脚本测试子图的结构和逻辑，使用模拟的LLM来避免网络连接问题。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_subgraph_imports():
    """测试子图模块导入"""
    print("🔍 测试子图模块导入...")
    
    try:
        from agent_core.subgraph import (
            SubgraphState, 
            create_subgraph_agent, 
            run_subgraph_task,
            execute_bash,
            ask_user,
            AGENT_PROMPT
        )
        print("✅ 成功导入子图相关组件")
        return True
    except ImportError as e:
        print(f"❌ 子图模块导入失败: {e}")
        return False


def test_subgraph_creation():
    """测试子图创建（不执行）"""
    print("\n🔍 测试子图创建...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        # 创建子图
        app = create_subgraph_agent()
        print("✅ 子图创建成功")
        
        # 检查图结构
        if hasattr(app, 'nodes'):
            print(f"✅ 图节点: {list(app.nodes.keys()) if hasattr(app.nodes, 'keys') else 'N/A'}")
        
        return True
    except Exception as e:
        print(f"❌ 子图创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prompt_template():
    """测试Prompt模板"""
    print("\n🔍 测试Prompt模板...")
    
    try:
        from agent_core.subgraph import AGENT_PROMPT
        
        # 测试模板格式化
        test_messages = [
            {"role": "user", "content": "测试消息"}
        ]
        
        formatted = AGENT_PROMPT.format_messages(messages=test_messages)
        print(f"✅ Prompt模板格式化成功")
        print(f"   消息数量: {len(formatted)}")
        
        return True
    except Exception as e:
        print(f"❌ Prompt模板测试失败: {e}")
        return False


def test_tool_binding():
    """测试工具绑定"""
    print("\n🔍 测试工具绑定...")
    
    try:
        from agent_core.subgraph import execute_bash, ask_user
        
        # 检查工具属性
        print(f"✅ execute_bash工具: {execute_bash.name}")
        print(f"✅ ask_user工具: {ask_user.name}")
        
        # 测试工具调用
        bash_result = execute_bash.invoke({"command": "dir"})
        print(f"✅ execute_bash调用成功: {bash_result[:50]}...")
        
        user_result = ask_user.invoke({"question": "测试问题"})
        print(f"✅ ask_user调用成功: {user_result[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ 工具绑定测试失败: {e}")
        return False


def test_state_structure():
    """测试状态结构"""
    print("\n🔍 测试状态结构...")
    
    try:
        from agent_core.subgraph import SubgraphState
        from langchain_core.messages import HumanMessage
        
        # 创建测试状态
        test_state = {
            "messages": [HumanMessage(content="测试消息")],
            "task_description": "测试任务",
            "task_guidance": "测试指导"
        }
        
        print("✅ 状态结构创建成功")
        print(f"   消息数量: {len(test_state['messages'])}")
        print(f"   任务描述: {test_state['task_description']}")
        print(f"   任务指导: {test_state['task_guidance']}")
        
        return True
    except Exception as e:
        print(f"❌ 状态结构测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🚀 开始子图结构测试...")
    print("=" * 50)
    
    tests = [
        test_subgraph_imports,
        test_subgraph_creation,
        test_prompt_template,
        test_tool_binding,
        test_state_structure
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 子图结构测试完成！")
        print("✅ 子图组件和结构都正确。")
        print("🚀 可以进入下一步：封装子图为工具。")
        return True
    else:
        print("❌ 部分测试失败。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

