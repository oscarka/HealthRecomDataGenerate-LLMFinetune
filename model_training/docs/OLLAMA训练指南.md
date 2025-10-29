# Ollama 本地模型训练指南

## 📊 训练数据

- **样本数**: 126 条
- **格式**: instruction-following（指令跟随）
- **文件**: `data/training_data.json`

---

## 🚀 训练方法

### 方法1：使用 Axolotl（推荐）

#### 安装

```bash
# 1. 克隆 Axolotl
git clone https://github.com/OpenAccess-AI-Collective/axolotl.git
cd axolotl

# 2. 安装依赖
pip install -e .
pip install flash-attn --no-build-isolation  # GPU优化
```

#### 配置训练

创建配置文件 `configs/qlora.yml`:

```yaml
base_model: Qwen/Qwen2.5-0.5B-Instruct  # 或者您选择的基模型
model_type: LlamaForCausalLM
tokenizer_type: AutoTokenizer

load_in_8bit: false
load_in_4bit: true  # 使用 4-bit 量化

adapter: qlora
lora_target_modules:
  - q_proj
  - k_proj
  - v_proj
  - o_proj

lora_r: 8
lora_alpha: 16
lora_dropout: 0.05

dataset: health_data  # 自己定义
datasets:
  - path: data/training_data.json
    type: json

# 训练配置
output_dir: ./output
num_epochs: 3
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 2.0e-4

# 数据格式
template: chat_template  # 或 custom
```

#### 转换数据集格式

```bash
# 转换为 Axolotl 格式
python convert_dataset.py data/training_data.json
```

#### 运行训练

```bash
# 训练
accelerate launch -m axolotl.cli.train configs/qlora.yml

# 导出模型
python -m axolotl.cli.export configs/qlora.yml --output ./my_model
```

#### 转换为 Ollama 格式

```bash
# 安装 ollama-parse
pip install ollama

# 转换
python -m ollama.parser convert ./my_model ./ollama_model
```

---

### 方法2：使用 Unsloth（更简单）

#### 安装

```bash
pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
pip install --no-deps "xformers<0.0.27" "trl<0.9.0" peft accelerate bitsandbytes
```

#### 训练脚本

创建 `train.py`:

```python
from unsloth import FastLanguageModel
import torch

max_seq_length = 2048  # 可调整
dtype = None
load_in_4bit = True

# 加载模型
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/Qwen2.5-0.5B-Instruct-bnb-4bit",  # 替换为您的模型
    max_seq_length = max_seq_length,
    dtype = dtype,
    load_in_4bit = load_in_4bit,
)

# LoRA 配置
from peft import LoraConfig, get_peft_model
model = FastLanguageModel.get_peft_model(
    model,
    r = 16,  # 可调整
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj",
                      "gate_proj", "up_proj", "down_proj",],
    lora_alpha = 16,
    lora_dropout = 0,
    bias = "none",
    use_gradient_checkpointing = "unsloth",
    random_state = 3407,
    use_rslora = False,
    loftq_config = None,
)

# 训练配置
from trl import TrainingArguments
import json

# 加载数据
with open('data/training_data.json', 'r') as f:
    train_data = json.load(f)

trainer = SFTTrainer(
    model = model,
    train_dataset = train_data,
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 100,
        max_steps = 1000,  # 可调整
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
    ),
)

# 训练
trainer_stats = trainer.train()

# 保存模型
model.save_pretrained("lora_model")
```

#### 运行

```bash
python train.py
```

---

### 方法3：转换为 Ollama ModelFile

#### 创建 Modelfile

创建 `Modelfile`:

```dockerfile
FROM qwen2.5:0.5b-instruct

TEMPLATE """{{ .System }}
{{ range .Messages }}{{ if eq .Role "user" }}
Human: {{ .Content }}{{ else }}
Assistant: {{ .Content }}{{ end }}{{ end }}
""""

SYSTEM """你是一个专业的健康管理助手，擅长基于P3理论和PRECEDE-PROCEED模型提供个性化的健康干预方案。"""

# 加载 LoRA 权重
ADAPTER ./lora_model
```

#### 创建 Ollama 模型

```bash
# 导入自定义模型
ollama create health-advisor -f Modelfile

# 测试
ollama run health-advisor "粗症状：疲劳\n细化症状：早晨起床后持续疲惫感"
```

---

## 📝 完整流程

### Step 1: 准备数据

```bash
# 数据已在 data/training_data.json
# 共 126 条样本
```

### Step 2: 选择训练方法

**选项A - Axolotl（GPU强）**:
```bash
# 适合: 高端GPU, 精确控制
cd axolotl
python train configs/qlora.yml
```

**选项B - Unsloth（简单快速）**:
```bash
# 适合: 入门, 快速实验
python train.py
```

**选项C - Ollama Fine-tune（直接）**:
```bash
# 适合: 已有Ollama模型, 微调
ollama fine-tune health-advisor -t data/training_data.json
```

### Step 3: 训练参数建议

| 参数 | 建议值 | 说明 |
|------|--------|------|
| batch_size | 2-4 | 避免OOM |
| learning_rate | 2e-4 | 标准学习率 |
| epochs | 3-5 | 避免过拟合 |
| LoRA r | 16 | 平衡效果和速度 |
| max_length | 2048 | 适合长文本 |

### Step 4: 监控训练

```bash
# 安装 wandb
pip install wandb

# 查看训练进度
watch -n 1 tail -f outputs/training.log
```

### Step 5: 导出模型

```bash
# Axolotl
python -m axolotl.cli.export configs/qlora.yml

# Unsloth
model.save_pretrained_gguf("my_model.gguf")
```

---

## 🎯 推理使用

### 方法1: Ollama API

```bash
# 启动服务
ollama serve

# Python 调用
import requests
response = requests.post('http://localhost:11434/api/generate',
    json={
        'model': 'health-advisor',
        'prompt': '粗症状：疲劳\n细化症状：早晨起床后持续疲惫感',
        'stream': False
    })
print(response.json()['response'])
```

### 方法2: 直接使用

```bash
ollama run health-advisor
```

---

## ⚠️ 注意事项

1. **GPU 要求**: 
   - 最少: 8GB VRAM (4-bit)
   - 推荐: 16GB+ VRAM

2. **内存要求**:
   - 系统内存: 16GB+
   - 虚拟内存: 允许交换

3. **训练时间**:
   - 126 样本 ≈ 10-30 分钟（取决于GPU）

4. **模型选择**:
   - **轻量**: Qwen2.5-0.5B (推荐入门)
   - **平衡**: Qwen2.5-1.5B
   - **高质量**: Qwen2.5-3B (需要24GB+ VRAM)

---

## 📊 训练数据详情

```json
{
  "total_samples": 126,
  "quality_avg": 0.995,
  "structure": "instruction + input + output",
  "coverage": "15个粗症状，细化到126个子症状"
}
```

---

## 🔗 参考资源

- [Axolotl 文档](https://github.com/OpenAccess-AI-Collective/axolotl)
- [Unsloth 文档](https://github.com/unslothai/unsloth)
- [Ollama Modelfile](https://github.com/ollama/ollama/blob/main/docs/modelfile.md)
- [QLoRA 论文](https://arxiv.org/abs/2305.14314)

---

## ✅ 训练完成后的验证

```python
# 测试脚本
import ollama

prompt = """粗症状：疲劳
细化症状：早晨起床后持续疲惫感"""

response = ollama.chat(
    model='health-advisor',
    messages=[{
        'role': 'user',
        'content': prompt
    }]
)

print(response['message']['content'])

# 检查是否包含：
# ✅ 生活方式干预
# ✅ 心理干预  
# ✅ 环境干预
# ✅ 评估指标
```

