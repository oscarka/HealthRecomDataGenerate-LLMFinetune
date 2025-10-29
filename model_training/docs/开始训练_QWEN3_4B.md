# 🚀 开始训练 Qwen3-4B 模型

## 准备工作已完成 ✅

我已经为您配置好了 Qwen3-4B-Instruct-2507 模型的微调训练环境：

### 📁 已创建的文件

1. **train_qwen3_4b.py** - 训练脚本（使用 Unsloth）
2. **requirements_training.txt** - 训练依赖
3. **TRAIN_QWEN3_GUIDE.md** - 详细训练指南
4. **开始训练_QWEN3_4B.md** - 本文件（快速启动）

### 🎯 模型信息

- **基础模型**: Qwen3-4B-Instruct-2507
- **路径**: `/Users/cc/LLM_Models/Qwen3-4B-Instruct-2507`
- **参数量**: 4B
- **训练数据**: 126条样本（已准备）
- **输出目录**: `health_advisor_model_qwen3_4b/`

---

## 🚀 开始训练（3步）

### 第1步：安装依赖

```bash
cd /Users/cc/HealthRecommendationDataGenerate

# 安装 Unsloth 和训练依赖
pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
pip install "unsloth-4bit"
pip install bitsandbytes peft accelerate trl einops
```

**或者使用 requirements 文件：**
```bash
pip install -r requirements_training.txt
```

⏱️ **预计时间**: 5-10分钟

---

### 第2步：运行训练

```bash
python train_qwen3_4b.py
```

**训练配置：**
- ✅ 使用 4-bit 量化（节省内存）
- ✅ LoRA 适配器（高效微调）
- ✅ 自动数据格式转换
- ✅ 批次大小: 1
- ✅ 梯度累积: 8步
- ✅ 最大步数: 200步
- ✅ 学习率: 2e-4

⏱️ **预计时间**: 2-4小时（取决于您的硬件）

---

### 第3步：验证训练结果

训练完成后，模型将保存在 `health_advisor_model_qwen3_4b/` 目录中。

您可以创建测试脚本验证模型效果。

---

## 📊 系统要求

### 最低要求
- **内存**: 16GB RAM
- **磁盘**: 20GB 可用空间
- **Python**: 3.8+

### 推荐配置
- **内存**: 32GB+ RAM
- **磁盘**: 30GB+ 可用空间
- **M系列芯片**: 支持 Metal 加速

---

## 💡 训练参数说明

### 当前配置（已优化）

```python
BASE_MODEL_PATH = "/Users/cc/LLM_Models/Qwen3-4B-Instruct-2507"
OUTPUT_DIR = "health_advisor_model_qwen3_4b"
max_seq_length = 2048
load_in_4bit = True
per_device_train_batch_size = 1
gradient_accumulation_steps = 8
max_steps = 200
learning_rate = 2e-4
```

### 自定义训练参数

如果需要调整，编辑 `train_qwen3_4b.py`：

**增加训练步数**（更多epoch）:
```python
max_steps=500  # 改为500步
```

**调整学习率**:
```python
learning_rate=1e-4  # 降低学习率，更稳定的训练
```

**增加批次大小**（如果内存充足）:
```python
per_device_train_batch_size=2
gradient_accumulation_steps=4  # 相应地降低梯度累积
```

---

## ⚠️ 注意事项

1. **首次运行会下载模型**（如果未下载）- 需要几分钟
2. **内存使用**: 4B模型在4-bit量化下需要约8-12GB RAM
3. **训练时间**: 
   - M系列芯片: 2-4小时
   - CPU训练: 可能需要12-24小时（不推荐）
4. **训练日志**: 每10步会打印一次进度
5. **自动保存**: 每50步自动保存checkpoint

---

## 🎯 预期结果

训练完成后，您将得到：

```
health_advisor_model_qwen3_4b/
├── adapter_config.json      # LoRA配置文件
├── adapter_model.safetensors # 训练后的适配器权重
├── tokenizer.json           # Tokenizer
└── ...
```

---

## 📚 更多信息

详细的使用指南和配置说明请查看：
- `TRAIN_QWEN3_GUIDE.md` - 完整训练指南
- `train_qwen3_4b.py` - 训练脚本源码

---

## 🚀 现在就启动训练！

```bash
# 第1步：安装依赖
pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git" bitsandbytes peft accelerate trl

# 第2步：开始训练
python train_qwen3_4b.py
```

祝您训练顺利！🎉

---

**问题？** 查看 `TRAIN_QWEN3_GUIDE.md` 中的常见问题部分。

