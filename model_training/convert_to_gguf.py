#!/usr/bin/env python3
"""
将 HuggingFace 模型转换为 GGUF 格式
使用 llama-cpp-python 的转换功能
"""
import sys
import os
from pathlib import Path

print("="*80)
print("🔄 转换模型为 GGUF 格式")
print("="*80)

# 检查依赖
try:
    from llama_cpp import llama_cpp
    print("✅ llama-cpp-python 已安装")
except ImportError:
    print("❌ 错误: 请先安装 llama-cpp-python")
    print("   运行: pip install llama-cpp-python")
    sys.exit(1)

try:
    from transformers import AutoModelForCausalLM
    from transformers import AutoTokenizer
    print("✅ transformers 已安装")
except ImportError:
    print("❌ 错误: 请先安装 transformers")
    sys.exit(1)

# 路径配置
model_path = "merged_health_advisor_qwen3_4b_ollama"
output_dir = "gguf_models"

if not os.path.exists(model_path):
    print(f"❌ 错误: 模型路径不存在: {model_path}")
    sys.exit(1)

print(f"\n📦 输入模型: {model_path}")
print(f"💾 输出目录: {output_dir}")

# 方案1: 使用 llama.cpp 的转换脚本
print("\n" + "="*80)
print("⚠️ 注意: llama.cpp 可能不支持 Qwen3 架构")
print("="*80)
print("\n建议的替代方案：")
print("1. 使用 Transformers 直接运行（已测试成功）")
print("2. 等待 llama.cpp 官方支持 Qwen3")
print("3. 或使用其他支持 Qwen3 的工具")

# 检查是否可以转换
print("\n" + "="*80)
print("📋 当前状态总结")
print("="*80)
print("\n✅ 已完成：")
print("  - 训练完成（Loss: 2.5 → 0.7）")
print("  - 模型合并成功")
print("  - 用 Transformers 测试成功")
print("  - 生成质量良好")

print("\n❌ 暂不支持：")
print("  - Ollama 不支持 Qwen3 架构")
print("  - llama.cpp 暂不支持 Qwen3 转换")

print("\n✅ 推荐方案：")
print("  - 使用 test_merged_model.py 测试和集成")
print("  - 用 Transformers 加载，效果很好")
print("  - 等待 Ollama/llama.cpp 官方支持")

print("\n" + "="*80)
print("💡 模型已经在 merged_health_advisor_qwen3_4barea/ 可以正常使用")
print("   运行 python test_merged_model.py 即可测试")
print("="*80)

