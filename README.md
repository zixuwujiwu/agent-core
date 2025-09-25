# Agent Core - LangGraph 子图即工具技术验证

## 项目概述

这是一个技术验证项目，旨在实现LangGraph的核心能力之一："子图即工具"（Subgraph as Tool）。我们将构建一个父子图结构，其中父图将子图作为黑盒工具来调用。

## 项目结构

```
agent-core/
├── agent_core/
│   ├── __init__.py
│   └── tools.py          # 子图内部工具定义
├── pyproject.toml        # 项目依赖配置
├── run_step1.py         # 步骤1验证脚本
└── README.md
```

## 核心概念

### 父图 (Parent Graph)
- **角色**: 任务分派器
- **职责**: 将用户高级目标转化为具体任务描述，并调用子图工具

### 子图 (Subgraph as Tool)
- **角色**: 通用任务执行器
- **工具**: 
  - `execute_bash`: 执行bash命令
  - `ask_user`: 向用户提问并等待输入

## 当前进度

### ✅ 步骤1: 项目设置与工具定义
- [x] 项目结构创建
- [x] 依赖管理配置
- [x] 内部工具模型定义
- [x] 验证脚本创建

### ✅ 步骤2: 构建子图（任务执行器）
- [x] 实现execute_bash工具的安全执行逻辑
- [x] 定义子图状态(SubgraphState)
- [x] 设计Agent的Prompt模板
- [x] 构建LangGraph图和节点
- [x] 创建验证脚本

### ✅ 步骤3: 实现人机协同（中断与恢复）
- [x] 实现ask_user工具，触发Interrupt异常
- [x] 配置MemorySaver检查点
- [x] 更新Agent的Prompt，包含ask_user使用指南
- [x] 创建中断与恢复验证脚本

## 运行验证

```bash
# 安装依赖
poetry install

# 运行步骤1验证
python run_step1.py

# 运行工具功能测试
python test_tools_only.py

# 运行子图结构测试
python test_subgraph_structure.py

# 运行人机协同测试
python test_simple_interrupt.py
python test_complete_interrupt.py
```

## 项目结构

```
agent-core/
├── agent_core/
│   ├── __init__.py
│   ├── tools.py          # 子图内部工具定义和实现
│   └── subgraph.py       # 子图Agent实现
├── pyproject.toml        # 项目依赖配置
├── run_step1.py         # 步骤1验证脚本
├── test_tools_only.py   # 工具功能测试
├── test_subgraph_structure.py  # 子图结构测试
├── test_simple_interrupt.py    # 简单中断测试
├── test_complete_interrupt.py  # 完整中断恢复测试
└── README.md
```

## 下一步计划

- 步骤4: 封装子图为工具
- 步骤5: 构建父图
- 步骤6: 实现流式输出和完整集成
