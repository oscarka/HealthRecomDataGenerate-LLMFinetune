# Qwen3-4B 模型微调指南

## 📋 概述

本指南用于使用您的健康推荐数据微调 Qwen3-4B-Instruct-2507 模型。

### 模型信息
- **模型**: Qwen3-4B-Instruct-2507
- **路径**: `/Users/cc/LLM_Models/Qwen3-4B-Instruct-2507`
- **参数量**: 4B (非嵌入参数量: 3.6B)
- **上下文长度**: 262,144 tokens
- **模型类型**: Qwen3ForCausalLM

---

## 🚀 快速开始

### 第一步：安装依赖

```bash
# 激活虚拟环境（如果使用）
cd /Users/cc/HealthRecommendationDataGenerate

# 安装 Unsloth 和相关依赖
pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
pip install "unsloth-4bit" "unsloth-gptq"
pip install bitsandbytes peft accelerate trl einops
```

或使用 requirements 文件：
```bash
pip install -r requirements_training.txt
```

### 第二步：运行训练

```bash
python train_qwen3_4b.py
```

**训练配置：**
- 批次大小: 1 (4B模型内存消耗较大)
- 梯度累积: 8步
- 学习率: 2e-4
- 最大步数: 200步
- 序列长度: 2048 tokens
- 输出目录: `health_advisor_model_qwen3_4b/`

### 第三步：查看训练结果

训练完成后，模型将保存在：
```
health_advisor_model_qwen3_4b/
├── adapter_config.json
├── adapter_model.safetensors
└── ...
```

---

## ⚙️ 训练配置说明

### 内存优化
- 使用 4-bit 量化 (BNB)
- 使用 gradient checkpointing 以节省内存
- batch size 设置为 1，通过梯度累积达到等效的 batch size 8

### LoRA 配置
- **rank**: 16
- **alpha**: 16
- **target modules**: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj

### 数据格式
训练脚本会自动转换 `data/training_data.json` 中的数据格式：
- 输入: `instruction + input`
- 输出: `output`
- 训练文本: `instruction + input\n\noutput`

---

## 📊 预期训练时间

### macOS (M系列芯片)
- **M1 Max (32GB)**: 约 2-4 小时
- **M2 Pro (16GB)**: 约 3-5 小时
- **M2 Max (32GB)**: 约 2-4 小时

### CPU 训练 (非推荐)
- **Intel i7/i9**: 约 12-24 小时
- 建议使用 GPU 或 Apple Silicon

---

## ⚠️ 注意事项

1. **内存要求**: 至少 16GB RAM (推荐 32GB+)
2. **磁盘空间**: 训练需要约 10-15GB 额外空间
3. **Python 版本**: Python 3.8+ (推荐 3.10+)
4. **Transformers 版本**: 需要 4.51.0+ 以支持 Qwen3

---

## 🔧 自定义训练参数

如果需要调整训练参数，编辑 `train_qwen3_4b.py`：

```python
# 修改最大步数
max_steps=500

# 修改学习率
learning_rate=1e-4

# 修改批次大小（如果有更多内存）
per_device_train_batch_size=2
gradient_accumulation_steps=4

# 修改序列长度
max_seq_length=4096
```

---

## 📁 文件结构

```
.
├── train_qwen3_4b.py           # 训练脚本
├── requirements_training.txt    # 训练依赖
├── TRAIN_QWEN3_GUIDE.md         # 本指南
├── data/
│   └── training_data.json       # 训练数据（126条）
└── health_advisor_model_qwen3_4b/  # 训练输出（生成后）
    ├── adapter_config.json
    ├── adapter_model.safetensors
    └── ...
```

---

## 🎯 下一步：测试训练后的模型

训练完成后，可以创建测试脚本验证模型效果：

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import torch

# 加载基础模型
base_model_path = "/Users/cc/LLM_Models/Qwen3-4B-Instruct-2507"
adapter_path = "health_advisor_model_qwen3_4b"

model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    torch_dtype=torch.float16,
    device_map="auto"
)
model = PeftModel.from_pretrained(model, adapter_path)

tokenizer = AutoTokenizer.from_pretrained(base_model_path)

# 测试
prompt = "请基于症状信息，生成个性化的健康干预方案。\n\n粗症状：疲劳\n细化症状：早晨起床后持续疲惫感"
messages = [{"role": "user", "content": prompt}]
text = tokenizer.apply_chat_template(messages, tokenize=False)
inputs = tokenizer([text], return_tensors="pt")

outputs = model.generate(**inputs, max_new_tokens=512)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

---

## 📚 参考资源

- [Qwen3 模型文档](https://qwen.readthedocs.io/en/latest/)
- [Unsloth 文档](https://github.com/unslothai/unsloth)
- [Qwen3-4B-Instruct HuggingFace](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)

---

## ❓ 常见问题

**Q: 训练时遇到内存不足错误？**
A: 尝试减少 batch size 或增加 gradient_accumulation_steps，或使用更小的 max_seq_length。

**Q: 如何查看训练进度？**
A: 查看终端输出，每 10 步会打印一次日志。

**Q: 训练中断了怎么办？**
A: Unsloth 支持断点续训，只需重新运行脚本即可。

**Q: 需要多少数据？**
A: 当前有 126 条样本，对 4B 模型来说足够进行有效的微调。

---

祝你训练顺利！🎉

