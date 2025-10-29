
"""
与微调后的 4B 模型对话
"""
import torch
from transformers import AutoTokenizer, Qwen3VLForConditionalGeneration
from peft import PeftModel

print("="*60)
print("💬 健康干预方案模型对话")
print("="*60)
print("输入 'quit' 退出")
print("="*60)

# 加载模型
print("
📥 加载模型（第一次可能需要几分钟）...")
tokenizer = AutoTokenizer.from_pretrained("merged_health_advisor_4b", trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token

model = Qwen3VLForConditionalGeneration.from_pretrained(
    "merged_health_advisor_4b",
    torch_dtype=torch.float32,
    device_map="cpu",
    trust_remote_code=True
)

print("
✅ 模型已加载！")

while True:
    print("
" + "-"*60)
    user_input = input("
你: ").strip()
    
    if user_input.lower() in ['quit', 'exit', '退出']:
        print("再见！")
        break
    
    if not user_input:
        continue
    
    # 构建提示
    prompt = f"请基于症状信息，生成个性化的健康干预方案。\n\n{user_input}"
    
    # Tokenize
    inputs = tokenizer(prompt, return_tensors="pt")
    
    # 生成
    print("\n🤖 思考中...")
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=500,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    # 解码
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    response = response[len(prompt):].strip()
    
    print("\n助手:", response[:500])
