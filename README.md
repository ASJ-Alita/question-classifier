# ❓ 员工问题智能分类系统

> **Employee Question Classifier** — 基于关键词匹配的问题智能分类与FAQ知识库系统

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 项目简介

员工问题智能分类系统是一款面向企业培训管理者的问题收集与分析工具，通过：

- **智能分类**：基于关键词自动识别问题类型（技术类/流程类/咨询类/投诉类）
- **高效处理**：问题录入 → 分类 → 回复 → 解决全流程管理
- **数据分析**：分类统计/趋势分析/部门分布多维可视化
- **FAQ知识库**：自动积累高频问题与标准回复，减少重复工作

---

## 📸 功能截图

```
┌─────────────────────────────────────────────────────────────────────┐
│  ❓ 员工问题智能分类系统                                             │
├────────────────────────────────────────────────────────────────────┤
│ [📝录入] [📋列表] [📊统计] [💡FAQ]                                   │
├────────────────────────────────────────────────────────────────────┤
│  📝 录入新问题                    │  💬 回复内容                    │
│  ─────────────────               │  ┌────────────────────────────┐  │
│  问题描述:                       │  │                            │  │
│  ┌─────────────────────────────┐ │  │                            │  │
│  │                             │ │  └────────────────────────────┘  │
│  │                             │ │  快捷模板: [技术类][流程类][咨询] │
│  └─────────────────────────────┘ │  [✅ 标记已解决]                │
│  提问人: ___ 部门: [选择▼]       │                                 │
│  问题分类: [💻 技术类 ▼]         │                                 │
│  💡 输入问题后将自动分类          │                                 │
│                                  │                                 │
│  紧急程度: 🔴高  🟡中  🟢低        │                                 │
│                                  │                                 │
│         [💾 提交问题]             │                                 │
└────────────────────────────────────────────────────────────────────┘
```

---

## ✨ 核心功能

### 📝 问题录入
- 问题描述 + 提问人 + 部门
- **AI智能分类**：基于关键词自动识别问题类型
- 紧急程度标记（高/中/低）
- 状态管理（待处理/处理中/已解决/已归档）

### 📋 问题列表
- 多维度筛选（关键词/分类/状态）
- 快速编辑/删除操作
- 状态批量管理

### 📊 统计分析
- KPI卡片：总数/已解决/待处理/解决率
- 分类饼图：技术类/流程类/咨询类/投诉类
- 部门分布柱状图
- 月度趋势折线图

### 💡 FAQ知识库
- 自动积累已解决问题
- 关键词检索
- 快捷使用模板
- 一键生成FAQ报告

---

## 🏗️ 技术架构

```
question-classifier/
├── app.py              # GUI主程序（4个Tab，~550行）
├── data_manager.py     # 数据管理（CRUD/智能分类/统计，~250行）
├── charts.py           # 可视化图表（饼图/柱状图/折线图，~200行）
├── report.py           # HTML报告生成（~250行）
├── config.py           # 配置（分类定义/模板/演示数据，~200行）
├── requirements.txt    # 依赖文件
└── README.md
```

**技术栈**：
- Python 3.8+
- tkinter（GUI）
- matplotlib（可视化）
- numpy（数据处理）
- PIL/Pillow（图像处理）

---

## 🚀 快速开始

### 安装依赖

```bash
cd question-classifier
pip install matplotlib numpy Pillow
```

### 运行程序

```bash
python3 app.py
```

### 体验演示数据

1. 点击右上角 **「📊 演示数据」**
2. 自动注入 12 条模拟问题数据
3. 在 **「📋 问题列表」** 查看所有问题
4. 在 **「📊 统计分析」** 查看可视化报告
5. 在 **「💡 FAQ知识库」** 查看自动积累的知识库

---

## 📂 问题分类说明

| 分类 | 图标 | 关键词示例 |
|------|------|-----------|
| 技术类 | 💻 | 系统、软件、登录、账号、权限、密码、报错、VPN |
| 流程类 | 📋 | 报销、审批、请假、入职、离职、转正、合同 |
| 咨询类 | ❓ | 培训、课程、时间、地点、讲师、内容、报名 |
| 投诉类 | 😤 | 投诉、不满、态度、建议、反馈、改进 |
| 其他类 | 📌 | 未匹配到以上关键词的问题 |

---

## 🔗 相关项目

| 项目 | GitHub | 说明 |
|------|--------|------|
| 单词闯关游戏 | [word-game](https://github.com/ASJ-Alita/word-game) | 教学产品思维 |
| 培训需求分析器 | [training-analyzer](https://github.com/ASJ-Alita/training-analyzer) | 数据可视化 |
| 柯氏四级评估 | [kirkpatrick-eval](https://github.com/ASJ-Alita/kirkpatrick-eval) | 培训方法论 |
| AI测题生成器 | [quiz-generator](https://github.com/ASJ-Alita/quiz-generator) | 大模型API |
| RAG知识库 | [rag-knowledge-base](https://github.com/ASJ-Alita/rag-knowledge-base) | RAG技术 |
| 培训效果追踪器 | [training-tracker](https://github.com/ASJ-Alita/training-tracker) | 纵向追踪 |
| 周报/月报生成器 | [training-report-gen](https://github.com/ASJ-Alita/training-report-gen) | 报告自动化 |
| 学员画像分析仪 | [learner-profiler](https://github.com/ASJ-Alita/learner-profiler) | 多维画像 |
| **问题智能分类** | [question-classifier](https://github.com/ASJ-Alita/question-classifier) | **智能分类+FAQ** ⭐ |

---

## 📝 License

MIT License

---

**GitHub**: https://github.com/ASJ-Alita/question-classifier
