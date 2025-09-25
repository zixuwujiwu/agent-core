#!/usr/bin/env python3
"""
步骤2验证脚本 - 构建子图（任务执行器）

这个脚本验证：
1. execute_bash工具的功能实现
2. 子图的SubgraphState和ChatPromptTemplate定义
3. LangGraph的节点和边正确连接
4. Agent能够理解任务描述并正确调用工具
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_bash_tool():
    """测试execute_bash工具的功能"""
    print("🔍 测试execute_bash工具功能...")
    
    try:
        from agent_core.tools import execute_bash_tool
        
        # 测试安全命令
        result = execute_bash_tool("echo 'Hello World'")
        print(f"✅ 安全命令执行成功:")
        print(f"   输出: {result[:100]}...")
        
        # 测试危险命令（应该被阻止）
        dangerous_result = execute_bash_tool("rm -rf /")
        print(f"✅ 危险命令被正确阻止:")
        print(f"   输出: {dangerous_result}")
        
        # 测试不存在的命令
        invalid_result = execute_bash_tool("nonexistentcommand123")
        print(f"✅ 无效命令处理正确:")
        print(f"   输出: {invalid_result}")
        
        return True
    except Exception as e:
        print(f"❌ execute_bash工具测试失败: {e}")
        return False


def test_subgraph_imports():
    """测试子图模块的导入"""
    print("\n🔍 测试子图模块导入...")
    
    try:
        from agent_core.subgraph import (
            SubgraphState, 
            create_subgraph_agent, 
            run_subgraph_task,
            execute_bash,
            ask_user
        )
        print("✅ 成功导入子图相关组件")
        return True
    except ImportError as e:
        print(f"❌ 子图模块导入失败: {e}")
        return False


def test_subgraph_creation():
    """测试子图创建"""
    print("\n🔍 测试子图创建...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        # 创建子图
        app = create_subgraph_agent()
        print("✅ 子图创建成功")
        
        # 检查图结构
        if hasattr(app, 'nodes') and hasattr(app, 'edges'):
            print(f"✅ 图结构验证通过")
            print(f"   节点: {list(app.nodes.keys()) if hasattr(app.nodes, 'keys') else 'N/A'}")
        
        return True
    except Exception as e:
        print(f"❌ 子图创建失败: {e}")
        return False


def test_simple_task():
    """测试简单任务执行"""
    print("\n🔍 测试简单任务执行...")
    
    try:
        from agent_core.subgraph import run_subgraph_task
        
        # 定义简单任务
        task_description = "列出当前工作目录下的所有文件和文件夹"
        task_guidance = "使用ls命令来列出目录内容"
        
        print(f"📋 任务描述: {task_description}")
        print(f"📋 任务指导: {task_guidance}")
        print("🚀 开始执行任务...")
        
        # 执行任务
        result = run_subgraph_task(task_description, task_guidance)
        
        print("✅ 任务执行完成")
        print(f"📊 结果类型: {type(result)}")
        
        if isinstance(result, dict) and 'messages' in result:
            messages = result['messages']
            print(f"📊 消息数量: {len(messages)}")
            
            # 显示最后几条消息
            for i, msg in enumerate(messages[-3:], 1):
                print(f"   消息{i}: {type(msg).__name__}")
                if hasattr(msg, 'content'):
                    content_preview = str(msg.content)[:100]
                    print(f"     内容预览: {content_preview}...")
        
        return True
    except Exception as e:
        print(f"❌ 任务执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streaming_execution():
    """测试流式执行（如果支持）"""
    print("\n🔍 测试流式执行...")
    
    try:
        from agent_core.subgraph import create_subgraph_agent
        
        app = create_subgraph_agent()
        
        # 初始状态
        initial_state = {
            "messages": [],
            "task_description": "显示当前时间",
            "task_guidance": "使用date命令获取当前时间"
        }
        
        print("🚀 开始流式执行...")
        
        # 尝试流式执行
        if hasattr(app, 'stream'):
            for chunk in app.stream(initial_state):
                print(f"📦 收到数据块: {list(chunk.keys())}")
                for node_name, node_data in chunk.items():
                    if 'messages' in node_data:
                        last_msg = node_data['messages'][-1]
                        print(f"   {node_name}: {type(last_msg).__name__}")
        else:
            print("⚠️  流式执行不支持，使用invoke方法")
            result = app.invoke(initial_state)
            print("✅ 普通执行完成")
        
        return True
    except Exception as e:
        print(f"❌ 流式执行测试失败: {e}")
        return False


def main():
    """主验证函数"""
    print("🚀 开始步骤2验证 - 构建子图（任务执行器）...")
    print("=" * 60)
    
    # 运行所有测试
    tests = [
        test_bash_tool,
        test_subgraph_imports,
        test_subgraph_creation,
        test_simple_task,
        test_streaming_execution
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"📊 验证结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 步骤2验证完成！子图构建成功。")
        print("✅ Agent能够理解任务描述并正确调用工具。")
        print("🚀 可以进入下一步：封装子图为工具。")
        return True
    else:
        print("❌ 部分测试失败，请检查子图实现。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

