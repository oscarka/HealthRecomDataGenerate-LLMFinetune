# ⚡ 快速开始

## 5 分钟快速上手

### 1. 运行快速配置脚本

```bash
./quick_setup.sh
```

按提示输入你的 DeepSeek API Key。

> 获取 API Key: https://platform.deepseek.com/api_keys

### 2. 查看测试结果

配置完成后会自动运行测试，你会看到：

```
🧪 健康推荐数据生成系统 - 测试套件
============================================================

[1/5] 测试 API 连接
✅ API 连接成功

[2/5] 测试 Step 1
✅ 成功加载 15 个症状
✅ 标准化完成，共 15 个

[3/5] 测试 Step 2
✅ API 调用成功
✅ JSON 解析成功

[4/5] 测试 Step 3
✅ 干预生成成功

[5/5] 测试 Step 4
✅ 样本通过质量检查

🎉 所有测试通过！系统可以正常使用
```

### 3. 启动系统

**方式一：Web 界面（推荐）**

```bash
python app.py
```

访问 http://localhost:5000 查看进度和结果。

**方式二：命令行**

```bash
python main_pipeline.py --symptom-file data/symptoms.txt
```

### 4. 查看结果

生成的数据在 `exports/` 目录：

- `health_recommendations.jsonl` - 每行一条 JSON 数据
- `health_recommendations.csv` - Excel 可打开
- `health_recommendations.sql` - 直接导入数据库

## 📋 示例输出

每个样本包含：

```json
{
  "symptom": "疲劳",
  "possible_causes": ["睡眠不足", "缺乏运动", "工作压力大"],
  "p3_framework": {
    "predisposing_factors": ["健康意识不足", "时间管理能力弱"],
    "enabling_factors": ["缺乏运动场所", "工作繁忙"],
    "reinforcing_factors": ["同事加班文化", "家庭支持不足"]
  },
  "proceed_framework": {
    "behavioral_assessment": ["晚睡", "久坐"],
    "environmental_assessment": ["工作压力大", "缺乏休息时间"],
    "policy_support": ["缺少健康激励机制"]
  },
  "recommended_interventions": [
    {"type": "生活方式", "actions": ["每周3次30分钟中等强度运动", "22:30前关闭电子设备"]},
    {"type": "心理", "actions": ["每日5分钟呼吸放松训练", "周末参与社交活动"]},
    {"type": "环境", "actions": ["设置午休区", "提供可调节照明灯具"]}
  ],
  "evaluation_metrics": [
    "主观疲劳评分下降≥30%",
    "睡眠时长≥7小时",
    "HRV提升10%",
    "工作专注时长延长"
  ],
  "quality_score": 0.95
}
```

## 💰 成本估算

使用 DeepSeek API：

- **15 个症状** ≈ ¥0.2
- **100 个症状** ≈ ¥1.4
- **1000 个症状** ≈ ¥14

非常经济实惠！

## ❓ 遇到问题？

### API 调用失败

1. 检查 `.env` 文件中的 API Key 是否正确
2. 确认网络连接正常
3. 运行 `python tests/test_all_steps.py` 查看详细错误

### 导入错误

确保激活了虚拟环境：

```bash
source venv/bin/activate
```

### 质量分太低

这是正常的！系统会自动过滤低质量样本。调整方法：

1. 修改 `config.py` 中的 `QUALITY_THRESHOLD`
2. 或调整 Prompt 模板

## 🎯 下一步

- 阅读 [完整文档](README.md)
- 查看 [API 配置指南](LLM_API_SETUP.md)
- 查看 [解决方案文档](solution.md) 了解理论框架

