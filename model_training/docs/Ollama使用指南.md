# 🎯 Ollama 健康干预模型使用指南

## ✅ 已解决的问题

**问题**: 无限输出/卡住不输出  
**原因**: Modelfile 格式不正确  
**解决**: 添加明确的 stop token 和正确的模板格式

---

## 📋 快速使用

### 方法1: 命令行

```bash
ollama run health-advisor "请基于症状信息，生成个性化的健康干预方案。粗症状：头痛"
```

### 方法2: Ollama 应用

1. 打开 Ollama 应用
2. 选择模型：`health-advisor`
3. 直接对话

---

## ⚙️ 模型配置

### 已配置的参数

- ✅ Stop tokens: `<|im_end|>`, `</s>`
- ✅ Temperature: 0.3（降低随机性）
- ✅ 最大输出: 1000 tokens（防止无限输出）
- ✅ Top-p: 0.9（控制生成质量）
- ✅ Top-k: 40

### Modelfile 内容

```bash
FROM /Users/cc/HealthRecommendationDataGenerate/health_advisor_qwen3_4b.gguf

SYSTEM """你是一个专业的健康干预方案生成助手。请基于用户提供的症状信息，生成个性化的健康干预方案。"""

TEMPLATE """<|im_start|>system
{{ .System }}<|im_end|>
<|im_start|>user
{{ .Prompt }}<|im_end|>
<|im_start|>assistant
"""

PARAMETER stop "<|im_end|>"
PARAMETER stop "</s>"
PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_predict 1000
```

---

## 🔄 如果需要重新创建模型

```bash
cd /Users/cc/HealthRecommendationDataGenerate
ollama rm health-advisor
ollama create health-advisor -f HealthAdvisorModelfile
```

---

## 💡 使用建议

1. **清晰的问题格式**：
   ```
   请基于症状信息，生成个性化的健康干预方案。
   
   粗症状：[你的症状]
   细化症状：[更具体的描述]
   ```

2. **如果还是无限输出**：
   - 尝试先用简单问题测试："头痛"
   - 检查模型：`ollama show health-advisor`
   - 重新加载模型

3. **性能提示**：
   - 首次运行需要加载模型（约1-2秒）
   - 后续对话会更快
   - 如遇卡顿，等待 10-15 秒

---

## 📊 模型信息

- **名称**: health-advisor
- **大小**: 4.0GB
- **格式**: GGUF (Q8_0)
- **架构**: Qwen3-4B
- **状态**: 可用

---

当前已在 `HealthAdvisorModelfile` 中配置了正确的格式。

