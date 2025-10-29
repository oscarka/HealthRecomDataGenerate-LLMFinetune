#!/usr/bin/env python3
"""
将训练好的 LoRA 模型转换为 Ollama 可用的完整模型
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import os
import shutil

print("="*80)
print("🔄 开始转换为 Ollama 格式")
print("="*80)

# 路径配置
BASE_MODEL_PATH = "/Users/cc/LLM_Models/Qwen3-4B-Instruct-2507"
LORA_MODEL_PATH = "health_advisor_model_qwen3_4b"
MERGED_MODEL_PATH = "merged_health_advisor_qwen3_4b_ollama"

print(f"\n📦 基础模型: {BASE_MODEL_PATH}")
print(f"🔗 LoRA适配器: {LORA_MODEL_PATH}")
print(f"💾 输出目录: {MERGED_MODEL_PATH}")
print("="*80)

# 检查文件是否存在
if not os.path.exists(BASE_MODEL_PATH):
    print(f"❌ 错误: 基础模型不存在: {BASE_MODEL_PATH}")
    exit(1)

if not os.path.exists(LORA_MODEL_PATH):
    print(f"❌ 错误: LoRA模型不存在: {LORA_MODEL_PATH}")
    exit(1)

# 加载基础模型
print("\n📥 加载基础模型...")
base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL_PATH,
    torch_dtype=torch.float32,
    device_map="auto",
    trust_remote_code=True
)

tokenizer = AutoTokenizer.from_pretrained(
    BASE_MODEL_PATH,
    trust_remote_code=True
)

print("✅ 基础模型加载完成")

# 加载 LoRA 适配器
print("\n🔗 加载 LoRA 适配器...")
lora_model = PeftModel.from_pretrained(base_model, LORA_MODEL_PATH)
print("✅ LoRA 适配器加载完成")

# 合并模型
print("\n🔀 合并模型（LoRA → 完整模型）...")
merged_model = lora_model.merge_and_unload()
print("✅ 模型合并完成")

# 保存合并后的模型
print(f"\n💾 保存完整模型到: {MERGED_MODEL_PATH}...")
merged_model.save_pretrained(
    MERGED_MODEL_PATH,
    safe_serialization=True
)

tokenizer.save_pretrained(MERGED_MODEL_PATH)

print("✅ 模型保存完成")

# 创建 Modelfile for Ollama
print("\n📝 创建 Ollama Modelfile...")
modelfile_content = f'''FROM {MERGED_MODEL_PATH}

# 设置系统提示词
SYSTEM \"\"\"你是一个专业的健康干预方案生成助手。

请基于用户提供的症状信息，生成个性化的健康干预方案。

【输出格式要求】
1. 必须包含【推荐干预】部分，分为三个维度：
   - 生活方式：具体的行动建议
   - 心理：心理认知层面的干预
   - 环境：环境改造建议

2. 每个建议必须包含：
   - action: 具体的行动方案
   - theory_basis: 理论依据（基于P3或PRECEDE-PROCEED框架）

3. 最后提供【评估指标】，指标必须可量化测量

【重要原则】
- 只提供生活干预建议，不做医疗诊断
- 干预方案必须具体、可执行
- 理论依据必须与P3或PROCEED框架对应
- 评估指标必须量化（包含数字、百分比等）
\"\"\"

# 设置参数
PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_predict 2048
'''

modelfile_path = f"{MERGED_MODEL_PATH}/Modelfile"
with open(modelfile_path, 'w', encoding='utf-8') as f:
    f.write(modelfile_content)

print(f"✅ Modelfile 已创建: {modelfile_path}")

# 创建使用说明
print("\n📋 生成使用说明...")
usage_content = f'''# Ollama 模型导入指南

## 📦 已准备好的文件

1. **完整模型**: `{MERGED_MODEL_PATH}/`
2. **Modelfile**: `{MERGED_MODEL_PATH}/Modelfile`

## 🚀 导入到 Ollama

### 方法1: 直接创建（推荐）

```bash
cd {MERGED_MODEL_PATH}
ollama create health-advisor-qwen3-4b -f Modelfile
```

### 方法2: 手动指定路径

```bash
ollama create health-advisor-qwen3-4b -f {MERGED_MODEL_PATH}/Modelfile
```

## 💬 使用模型

```bash
ollama run health-advisor-qwen3-4b
```

或通过API调用：

```bash
curl http://localhost:11434/api/generate -d '{{
  "model": "health-advisor-qwen3-4b",
  "prompt": "请基于症状信息，生成个性化的健康干预方案。\\n\\n粗症状：疲劳\\n细化症状：早晨起床后持续疲惫感"
}}'
```

## 📊 模型信息

- **基础模型**: Qwen3-4B-Instruct-2507
- **训练数据**: 126条健康干预样本
- **训练方法**: LoRA微调
- **模型大小**: ~8GB（FP32）
- **训练时长**: 约1.7小时

## 🎯 预期效果

模型会根据症状生成包含以下结构的干预方案：
1. 【推荐干预】
   - 生活方式（具体行动）
   - 心理（认知干预）
   - 环境（环境改造）
2. 【评估指标】（可量化测量）

每个建议都包含理论依据（P3或PROCEED框架）。

## ⚠️ 注意事项

- 这是 LoRA 微调后的完整模型（已合并）
- 保留了原始基础模型的所有功能
- 增加了健康干预领域的专业知识
- 建议配合适当的提示词使用

## 📁 文件结构

```
{os.getcwd()}
├── {MERGED_MODEL_PATH}/
│   ├── config.json
│   ├── model-*.safetensors
│   ├── tokenizer*
│   └── Modelfile
├── health_advisor_model_qwen3_4b/  (LoRA适配器，保留)
└── convert_to_ollama.py  (本脚本)
```
'''

usage_path = f"{MERGED_MODEL_PATH}/OLLAMA_USAGE.md"
with open(usage_path, 'w', encoding='utf-8') as f:
    f.write(usage_content)

print(f"✅ 使用说明已创建: {usage_path}")

print("\n" + "="*80)
print("🎉 转换完成！")
print("="*80)
print(f"\n📁 完整模型: {MERGED_MODEL_PATH}")
print(f"📋 Modelfile: {MERGED_MODEL_PATH}/Modelfile")
print(f"📖 使用说明: {MERGED_MODEL_PATH}/OLLAMA_USAGE.md")
print("\n🚀 下一步：运行以下命令导入到 Ollama")
print(f"\n    cd {MERGED_MODEL_PATH}")
print("    ollama create health-advisor-qwen3-4b -f Modelfile")
print("="*80)

