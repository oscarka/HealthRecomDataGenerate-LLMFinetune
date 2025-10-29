# 并行数据扩增 - 使用指南

## 🚀 快速开始（3步）

### 步骤1: 配置API Keys

在 `.env` 文件末尾添加（在现有配置下方）：

```env
# 多API Key配置（并行处理用）
LLM_API_KEY_2=你的第二个API Key
LLM_API_KEY_3=你的第三个API Key
LLM_API_KEY_4=你的第四个API Key
```

### 步骤2: 验证配置

```bash
python -c "from config import Config; print(f'当前有 {len(Config.get_all_api_keys())} 个API Key')"
```

应该输出：`当前有 4 个API Key`

### 步骤3: 运行并行生成

```bash
# 默认目标150个样本
python parallel_generation_runner.py

# 或指定目标
python parallel_generation_runner.py --target-count 200
```

---

## 📊 预期结果

- **现有样本**: 58个（保留）
- **新增样本**: 90-120个
- **总计样本**: 150-180个
- **处理时间**: 15-20分钟
- **质量分数**: 平均≥0.95

---

## 🎯 功能特点

✅ **并行处理**: 4个API Key同时工作  
✅ **数据安全**: 保留原有58个样本  
✅ **智能去重**: 避免重复数据  
✅ **追加模式**: 新数据追加到文件  

---

## 📞 问题排查

**问题**: 找不到API Key  
**解决**: 确保 `.env` 文件中有 `LLM_API_KEY_2` 等配置

**问题**: 生成失败  
**解决**: 查看 `logs/parallel_refined_generation.log`

---

更多详情见：`并行数据扩增说明.md`
