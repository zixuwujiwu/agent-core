#!/usr/bin/env python3
"""
只测试数据模型

这个脚本只测试数据模型，避免复杂的导入问题。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_models():
    """测试数据模型"""
    print("🔍 测试数据模型...")
    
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


def main():
    """主测试函数"""
    print("🚀 数据模型测试")
    print("=" * 40)
    
    if test_models():
        print("\n🎉 数据模型测试完成！")
        print("✅ 所有模型都正常工作")
        return True
    else:
        print("\n❌ 数据模型测试失败")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
