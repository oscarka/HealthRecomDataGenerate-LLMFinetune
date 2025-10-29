# Health Recommendation Data Generation & Model Training

这是一个包含两个核心模块的项目：
1. **数据生成模块** (`data_generation/`) - 生成健康干预方案训练数据
2. **模型训练模块** (`model_training/`) - 微调大语言模型用于健康干预方案生成

## 📁 项目结构

```
HealthRecommendationDataGenerate/
├── 📂 data_generation/          # 数据生成模块
│   ├── main_pipeline.py        # 主流程控制器
│   ├── app.py                   # Web界面
│   ├── config.py                # 配置管理
│   ├── utils.py                 # 工具函数
│   ├── steps/                   # 5步处理流程
│   ├── steps_refined/           # 细化生成步骤
│   ├── data/                    # 数据目录（包括训练数据）
│   ├── exports/                 # 导出文件
│   ├── prompts/                 # Prompt模板
│   ├── templates/               # Web界面模板
│   ├── tests/                   # 测试脚本
│   ├── logs/                    # 日志文件
│   ├── docs/                    # 文档
│   ├── parallel_generation_runner.py  # 并行生成
│   ├── refined_data_analyzer.py       # 数据分析
│   ├── refined_generation_runner.py   # 细化生成
│   └── requirements_data.txt    # 依赖列表
│
├── 📂 model_training/           # 模型训练模块
│   ├── train_qwen3_4b_standard.py  # 训练脚本
│   ├── convert_to_ollama.py     # 转换为Ollama格式
│   ├── convert_to_gguf.py       # 转换为GGUF格式
│   ├── monitor_training.py      # 训练监控
│   ├── test_merged_model.py     # 测试合并模型
│   ├── test_gguf_model.py       # 测试GGUF模型
│   ├── chat_with_model.py       # 对话测试
│   ├── HealthAdvisorModelfile   # Ollama配置文件
│   ├── health_advisor_qwen3_4b.gguf  # GGUF模型文件
│   ├── health_advisor_model_qwen3_4b/  # LoRA适配器（最新）
│   ├── health_advisor_model/    # 旧模型适配器
│   ├── health_advisor_model_4b/ # 旧模型适配器
│   ├── outputs_4b/              # 训练checkpoint
│   ├── outputs/                 # 旧训练输出
│   ├── docs/                    # 文档
│   ├── requirements_training.txt # 依赖列表
│   └── TRAIN_QWEN3_GUIDE.md    # 训练指南
│
├── 📄 .env, .env.example        # 环境变量配置（两个模块共用）
├── 📂 blobs/, manifests/        # Git LFS存储（大文件）
└── 📄 README.md                 # 项目总说明（本文件）
```

## 🚀 快速开始

### 数据生成模块

```bash
cd data_generation
python main_pipeline.py
```

详细文档：`data_generation/docs/`

### 模型训练模块

```bash
cd model_training
python train_qwen3_4b_standard.py
```

详细文档：`model_training/docs/`

## 📋 依赖安装

### 数据生成依赖
```bash
cd data_generation
pip install -r requirements_data.txt
```

### 模型训练依赖
```bash
cd model_training
pip install -r requirements_training.txt
```

## 📖 文档

- **数据生成文档**: `data_generation/README.md` 或 `data_generation/docs/`
- **模型训练文档**: `model_training/TRAIN_QWEN3_GUIDE.md` 或 `model_training/docs/`

## 🔧 配置

两个模块的配置互不干扰：
- **数据生成配置**: `data_generation/config.py`
- **模型训练配置**: 在训练脚本中直接设置

环境变量请参考 `.env.example`

## 📝 许可证

[添加许可证信息]

## 🤝 贡献

欢迎提交Issue和Pull Request！


ollama run health-advisor "42岁男性，在北京程序员工作，公司离家远，症状：经常疲劳+压力大。给我健康干预管理方案"