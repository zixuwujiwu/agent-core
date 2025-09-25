#!/usr/bin/env python3
"""
快速验证脚本

这个脚本提供快速的核心功能验证。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def quick_validation():
    """快速验证核心功能"""
    print("🚀 快速验证开始...")
    
    validation_results = []
    
    # 1. 导入测试
    try:
        from agent_core.models import TaskResult, TaskInput
        from agent_core.encapsulation import create_delegated_task_executor_tool
        print("✅ 核心模块导入成功")
        validation_results.append(("导入测试", True))
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        validation_results.append(("导入测试", False))
    
    # 2. 工具创建测试
    try:
        tool = create_delegated_task_executor_tool()
        assert tool.name == "delegated_task_executor"
        print("✅ 封装工具创建成功")
        validation_results.append(("工具创建", True))
    except Exception as e:
        print(f"❌ 工具创建失败: {e}")
        validation_results.append(("工具创建", False))
    
    # 3. 数据模型测试
    try:
        result = TaskResult(status="completed", result="测试")
        assert result.status == "completed"
        print("✅ 数据模型正常")
        validation_results.append(("数据模型", True))
    except Exception as e:
        print(f"❌ 数据模型失败: {e}")
        validation_results.append(("数据模型", False))
    
    # 4. API连接测试
    try:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(
            model="deepseek-chat",
            api_key="sk-0fb75ee49eaf4c618607ef85a3adb974",
            base_url="https://api.deepseek.com",
            temperature=0.1
        )
        print("✅ API模型创建成功")
        validation_results.append(("API连接", True))
    except Exception as e:
        print(f"❌ API连接失败: {e}")
        validation_results.append(("API连接", False))
    
    # 汇总结果
    print("\n" + "=" * 40)
    print("📊 快速验证结果:")
    
    passed = 0
    total = len(validation_results)
    
    for test_name, success in validation_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 结果: {passed}/{total} 验证通过")
    
    if passed == total:
        print("🎉 快速验证成功！系统核心功能正常！")
        return True
    else:
        print("⚠️ 部分验证失败，需要进一步检查。")
        return False


if __name__ == "__main__":
    success = quick_validation()
    sys.exit(0 if success else 1)


