#!/usr/bin/env python3
"""
测试 GGUF 格式的模型
"""
from llama_cpp import Llama
import sys

print("="*80)
print("🧪 测试 GGUF 格式的健康干预模型")
print("="*80)

# 模型路径
model_path = "health_advisor_qwen3_4b.gguf"

print(f"\n📥 加载 GGUF 模型: {model_path}")
print("⏳ 这可能需要几分钟...")

try:
    llm = Llama(
        model_path=model_path,
        n_ctx=2048,      # 上下文长度
        n_threads=4,     # CPU 线程数
        verbose=True     # 显示详细信息
    )
    print("✅ 模型加载完成！")
except Exception as e:
    print(f"❌ 错误: {e}")
    print("\n可能的解决方案：")
    print("1. 检查 GGUF 文件是否存在")
    print("2. llama-cpp-python 可能需要重新编译")
    print("3. 尝试用 Transformers 方式测试（test_merged_model.py）")
    sys.exit(1)

# 测试问题
test_prompt = """请基于症状信息，生成个性化的健康干预方案。

粗症状：疲劳
细化症状：早晨起床后持续疲惫感"""

print("\n💬 测试输入:")
print(test_prompt)
print("\n" + "="*80)

# 生成回答
print("\n🤖 生成回答中...")
try:
    output = llm(
        test_prompt,
        max_tokens=500,
        temperature=0.3,
        top_p=0.9,
        top_k=40,
        echo=False,
    )
    
    response = output['choices'][0]['text']
    
    print("\n📝 模型回答:")
    print(response)
    print("\n" + "="*80)
    print("✅ 测试完成！")
    
except Exception as e:
    print(f"❌ 生成错误: {e}")

print("\n💡 性能对比:")
print("  - GGUF 格式: 速度快、内存占用小")
print("  - Q8_0 量化: 高质量、速度快")
print("  - 模型大小: 4.3GB（Q8_0）vs 15GB（原始）")
print("\n" + "="*80)

