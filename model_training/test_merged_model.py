#!/usr/bin/env python3
"""
测试合并后的模型 - 直接用Transformers加载
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

print("="*80)
print("🧪 测试合并后的健康干预模型")
print("="*80)

# 加载模型
model_path = "merged_health_advisor_qwen3_4b_ollama"

print("\n📥 加载模型...")
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float32,
    device_map="cpu",  # macOS MPS 暂时有问题，用 CPU
    trust_remote_code=True
)

print("✅ 模型加载完成！")

# 测试问题
test_prompt = """请基于症状信息，生成个性化的健康干预方案。

粗症状：疲劳
细化症状：早晨起床后持续疲惫感"""

print("\n💬 测试输入:")
print(test_prompt)
print("\n" + "="*80)

# 生成回答
inputs = tokenizer(test_prompt, return_tensors="pt")

print("\n🤖 生成回答中...")
with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=500,
        temperature=0.3,
        top_p=0.9,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )

response = tokenizer.decode(outputs[0], skip_special_tokens=True)
response = response[len(test_prompt):].strip()

print("\n📝 模型回答:")
print(response)
print("\n" + "="*80)
print("✅ 测试完成！")

