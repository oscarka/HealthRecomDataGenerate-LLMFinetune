# LLM API 配置指南

本系统支持多种 LLM API，推荐使用 DeepSeek API（性价比高）。

## 📌 推荐方案：DeepSeek API

### 快速配置

1. 获取 API Key
   - 访问：https://platform.deepseek.com/api_keys
   - 登录并创建新的 API Key

2. 配置环境变量
   
   创建 `.env` 文件：
   ```bash
   cp .env.example .env
   ```
   
   编辑 `.env`，填入你的 API Key：
   ```env
   LLM_API_KEY=sk-xxxxxxxxxxxxx
   LLM_MODEL=deepseek-chat
   LLM_BASE_URL=https://api.deepseek.com
   ```

3. 运行测试
   ```bash
   python tests/test_all_steps.py
   ```

### DeepSeek 优势

- ✅ 价格便宜（GPT-4 的 1/100）
- ✅ 中文效果好
- ✅ API 兼容 OpenAI 格式
- ✅ 响应速度快

### 定价参考

- DeepSeek Chat: ¥0.14/1M 输入 tokens，¥0.28/1M 输出 tokens
- 100 个症状总成本约 **￥1.4**（vs OpenAI GPT-4 的 ￥120）

## 配置 OpenAI API

### 步骤 1: 获取 API Key

1. 访问 https://platform.openai.com/api-keys
2. 创建新的 API Key
3. 复制 API Key

### 步骤 2: 配置环境变量

编辑 `.env` 文件：

```env
LLM_API_KEY=sk-xxxxxxxxxxxxx
LLM_MODEL=gpt-4
LLM_BASE_URL=https://api.openai.com/v1
```

### 步骤 3: 修改代码

在 `utils.py` 中找到 `call_llm_api()` 函数，取消注释以下代码：

```python
def call_llm_api(prompt: str, config: Dict[str, Any]) -> Optional[str]:
    """
    调用 LLM API（OpenAI 兼容接口）
    """
    from openai import OpenAI
    
    logger.info(f"调用 LLM API，模型: {config['model']}")
    
    client = OpenAI(
        api_key=config['api_key'],
        base_url=config['base_url']
    )
    
    try:
        response = client.chat.completions.create(
            model=config['model'],
            messages=[{"role": "user", "content": prompt}],
            temperature=config['temperature'],
            max_tokens=config['max_tokens']
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"LLM API 调用失败: {e}")
        return None
```

## 配置其他 LLM 服务

### Azure OpenAI

```env
LLM_BASE_URL=https://your-resource.openai.azure.com
LLM_MODEL=gpt-4
# Azure 还需要配置 api_version
```

在代码中需要额外处理：

```python
response = client.chat.completions.create(
    model=config['model'],
    messages=[{"role": "user", "content": prompt}],
    temperature=config['temperature'],
    max_tokens=config['max_tokens'],
    api_version="2024-02-01"  # Azure 版本
)
```

### 阿里云通义千问

```env
LLM_BASE_URL=https://dashscope.aliyuncs.com/api/v1
LLM_MODEL=qwen-turbo
```

### 其他兼容 OpenAI API 的服务

只要服务提供商提供 OpenAI 兼容的 API 接口，都可以使用。

修改 `.env` 中的 `LLM_BASE_URL` 和 `LLM_MODEL` 即可。

## 本地部署模型

### 使用 Ollama

```bash
# 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 下载模型
ollama pull llama2

# 修改配置
```

```env
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=llama2
```

### 使用 vLLM

```bash
# 安装 vLLM
pip install vllm

# 启动服务
python -m vllm.entrypoints.openai.api_server \
    --model your-model \
    --port 8000
```

```env
LLM_BASE_URL=http://localhost:8000/v1
LLM_MODEL=your-model
```

## 成本估算

参考 OpenAI 定价（GPT-4）：

- 输入: $30/1M tokens
- 输出: $60/1M tokens

一个症状约需要：
- Step 2: 500 tokens 输入 + 800 tokens 输出 ≈ $0.063
- Step 3: 1500 tokens 输入 + 1000 tokens 输出 ≈ $0.105

**100 个症状总成本约 $16.8**

建议先用小批量测试（10-20 个症状）再大规模生成。

