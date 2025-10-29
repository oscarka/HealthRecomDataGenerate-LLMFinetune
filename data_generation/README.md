# 🏥 健康推荐数据生成系统

基于 P3 + PRECEDE-PROCEED 理论的自动健康管理数据生成流水线。

> 💡 **快速开始**：查看 [QUICKSTART.md](QUICKSTART.md)（5分钟上手）

## 🚀 开始之前（必读）

**第一步：配置 API Key**

打开文件 `CONFIG_API_KEY.txt`，将第 18 行附近的：

```
sk-your-deepseek-api-key-here
```

替换为你的 DeepSeek API Key。

> 获取 API Key: https://platform.deepseek.com/api_keys

**第二步：运行配置**

```bash
./quick_setup.sh
```

就这么简单！

---

## 📋 功能特点

- ✅ **五步骤完整流程**：症状标准化 → 理论框架生成 → 干预生成 → 质量检查 → 数据导出
- ✅ **质量自动评分**：5个维度评分体系，自动过滤低质量数据
- ✅ **多格式导出**：支持 JSONL、CSV、SQL 三种格式
- ✅ **Web 前端**：实时查看进度、状态、统计信息
- ✅ **断点续跑**：支持从任意步骤继续执行

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

**推荐使用 DeepSeek API**（性价比高，中文效果好）：

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件
nano .env
```

在 `.env` 文件中填入你的 DeepSeek API Key：

```env
LLM_API_KEY=sk-your-deepseek-api-key-here
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
```

> 获取 API Key: https://platform.deepseek.com/api_keys

### 3. 测试系统

在开始使用前，先运行测试确保一切正常：

```bash
python tests/test_all_steps.py
```

测试会验证：
- ✅ API 连接
- ✅ Step 1: 症状标准化
- ✅ Step 2: 理论框架生成
- ✅ Step 3: 干预生成
- ✅ Step 4: 质量检查

### 4. 准备症状文件

创建 `data/symptoms.txt`，每行一个症状：

```
疲劳
焦虑
睡眠差
注意力不集中
眼干
```

或使用 JSON 格式 `data/symptoms.json`：

```json
["疲劳", "焦虑", "睡眠差", "注意力不集中", "眼干"]
```

### 5. 启动流水线

**方式一：命令行执行**

```bash
python main_pipeline.py --symptom-file data/symptoms.txt
```

**方式二：前端界面**

```bash
# 启动 Web 服务器
python app.py

# 访问 http://localhost:5000
```

### 6. 查看结果

生成的导出文件在 `exports/` 目录：
- `health_recommendations.jsonl` - JSONL 格式
- `health_recommendations.csv` - CSV 格式
- `health_recommendations.sql` - SQL 格式

## 📁 项目结构

```
.
├── config.py                    # 配置管理
├── utils.py                      # 工具函数
├── main_pipeline.py              # 主流程控制
├── app.py                        # Web 前端
├── requirements.txt              # 依赖列表
├── steps/                        # 各步骤模块
│   ├── step1_symptom_standardization.py
│   ├── step2_theory_framework.py
│   ├── step3_intervention_generation.py
│   ├── step4_quality_check.py
│   └── step5_export.py
├── templates/                    # 前端模板
│   └── index.html
├── data/                         # 数据目录
│   ├── step1/                    # Step 1 输出
│   ├── step2/                    # Step 2 输出
│   └── ...
├── exports/                      # 导出文件
└── logs/                         # 日志文件
```

## 🔧 高级配置

### 质量阈值

在 `.env` 中配置：

```env
QUALITY_THRESHOLD=0.8    # 通过阈值（≥0.8 保留）
PREMIUM_THRESHOLD=0.9    # 优质阈值（≥0.9 标记为优质）
```

### 并发控制

```env
MAX_WORKERS=5            # 最大并发数
MAX_RETRIES=3            # 失败重试次数
```

### LLM 参数

```env
LLM_TEMPERATURE=0.3      # 温度参数（0-1）
LLM_MAX_TOKENS=2000      # 最大token数
```

## 📊 使用示例

### 单独运行某个步骤

```bash
# 运行 Step 1
python steps/step1_symptom_standardization.py

# 运行 Step 2
python steps/step2_theory_framework.py

# ... 以此类推
```

### 从指定步骤开始

```bash
python main_pipeline.py --symptom-file data/symptoms.txt --start-from 3
```

### 查看日志

```bash
tail -f logs/pipeline.log
```

## 🔍 质量评分说明

每个样本会从 5 个维度评分：

1. **结构完整性** (20%)：必要字段是否存在
2. **干预合理性** (25%)：干预是否具体可执行
3. **理论一致性** (25%)：干预是否源于 P3/PROCEED 分析
4. **评估可量化性** (20%)：评估指标是否可测量
5. **内容合规性** (10%)：无医疗诊断、宗教内容等

总分 ≥ 0.8 通过，≥ 0.9 标记为优质数据。

## ⚙️ 扩展开发

### 添加自定义 Prompt

在 `prompts/` 目录下创建模板文件：

```
prompts/
├── step2_theory_framework.txt
└── step3_intervention_generation.txt
```

### 修改质量评分规则

编辑 `utils.py` 中的 `calculate_quality_score()` 函数。

### 添加新的导出格式

在 `steps/step5_export.py` 中添加新的导出函数。

## 🐛 常见问题

**Q: 如何配置不同的 LLM？**

A: 在 `.env` 中修改 `LLM_BASE_URL` 和 `LLM_MODEL`。

**Q: 如何增加样本量？**

A: 在症状文件中添加更多症状，或使用批量生成脚本。

**Q: 质量评分太低怎么办？**

A: 
1. 检查 Prompt 模板是否合理
2. 调整 `LLM_TEMPERATURE` 降低随机性
3. 检查输入症状是否符合规范

**Q: 如何查看已生成的样本？**

A: 访问 `http://localhost:5000` 或查看 `exports/` 目录。

## 📝 许可证

MIT License

## 🙋 贡献

欢迎提交 Issue 和 Pull Request！

