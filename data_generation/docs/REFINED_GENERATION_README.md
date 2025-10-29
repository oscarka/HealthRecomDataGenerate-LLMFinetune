# 细化数据生成模块说明（方案B验证）

本模块在**不修改原有代码**的基础上，实现了从粗症状到细化症状的数据生成功能，用于验证个性化健康方案数据集的有效性。

---

## 📁 文件结构

```
.
├── steps_refined/                    # 细化生成模块（独立）
│   ├── __init__.py
│   └── sub_symptom_generation.py    # 核心生成逻辑
├── refined_generation_runner.py      # 运行脚本
├── refined_data_analyzer.py         # 数据分析工具
└── REFINED_GENERATION_README.md      # 本文档
```

---

## 🎯 功能说明

### 核心功能

1. **子症状生成**：将粗症状拆解为多个细化的子症状
2. **针对性干预生成**：基于粗症状框架生成更具体的干预方案
3. **质量评分**：评估细化数据的个性化程度
4. **理论一致性检查**：确保细化数据继承粗数据的理论框架

### 生成策略

#### 子症状分类体系（4维度）

- **时机维度**：餐前 / 用餐时 / 餐后
- **量级维度**：完全无食欲 / 轻度下降 / 间歇性波动
- **时段维度**：早晨 / 午后 / 傍晚或夜间
- **生理维度**：厌食感 / 腹胀感 / 味觉异常 / 吞咽困难

#### 质量评分维度（6维）

1. **结构完整性** (20%)
2. **干预针对性** (25%) - 新增
3. **理论一致性** (25%)
4. **指标可量化性** (20%)
5. **个性化程度** (10%) - 新增

---

## 🚀 快速开始

### 1. 生成细化数据

**快速验证（推荐）**：
```bash
python refined_generation_runner.py
```

默认只生成"食欲不振"和"疲劳"两个粗症状的细化数据。

**自定义目标症状**：
```bash
python refined_generation_runner.py -t "食欲不振" "睡眠差" "焦虑"
```

**生成所有粗症状的细化数据**：
```bash
python refined_generation_runner.py --all
```

**指定输入输出文件**：
```bash
python refined_generation_runner.py \
  --input data/step4_quality_checked.json \
  --output data/my_refined_symptoms.json \
  --target-symptoms "食欲不振" "疲劳"
```

### 2. 分析细化数据

对比粗数据和细化数据的差异：
```bash
python refined_data_analyzer.py
```

自定义文件路径：
```bash
python refined_data_analyzer.py \
  --coarse data/step4_quality_checked.json \
  --refined data/refined_symptoms.json
```

---

## 📊 输出说明

### 细化数据文件

生成的文件：`data/refined_symptoms.json`

结构：
```json
{
  "total": 6,
  "generated_at": null,
  "source_file": "data/step4_quality_checked.json",
  "target_parent_symptoms": ["食欲不振", "疲劳"],
  "refined_samples": [
    {
      "sub_symptom": "餐前食欲明显降低",
      "parent_symptom": "食欲不振",
      "sub_symptom_meta": {
        "dimension": "时机维度",
        "dimension_type": "餐前",
        "observable_indicators": [...]
      },
      "p3_framework": {...},
      "proceed_framework": {...},
      "recommended_interventions": [...],
      "evaluation_metrics": [...],
      "theoretical_correspondence": "...",
      "quality_score": 0.95
    },
    ...
  ]
}
```

### 关键字段说明

- `sub_symptom`：细化的子症状描述
- `parent_symptom`：原始粗症状
- `sub_symptom_meta`：子症状的元信息（维度、类型）
- `quality_score`：质量分数（0-1）

---

## 🔍 验证步骤

### Step 1: 检查子症状生成质量

查看输出的 `refined_symptoms.json`，验证：
- ✅ 子症状是否互补（不重叠）
- ✅ 子症状是否更具体（比粗症状描述更详细）
- ✅ 是否覆盖不同维度

### Step 2: 检查干预针对性

使用分析工具：
```bash
python refined_data_analyzer.py
```

关注：
- 干预方案对比（粗 vs 细）
- 文本长度变化（应该更长更具体）
- 理论一致性检查

### Step 3: 质量分数验证

- **预期质量分数**: ≥ 0.85
- **粗数据质量分数**: 0.9-1.0
- **细化数据质量分数**: 可能略低，但应≥ 0.85

---

## 📈 预期效果

### 1. 数据量
- 从15个粗症状 → 约45-60个细化样本（每个粗症状3-4个子症状）

### 2. 干预差异化
- **粗干预**：`"规律进餐，每日3次正餐"`
- **细化干预**：`"餐前10分钟散步或做轻运动，每餐前设置闹钟提醒，餐前关闭电子设备"`

### 3. 指标具体化
- **粗指标**：`"规律进餐天数提升至80%"`
- **细化指标**：`"每日餐前食欲评分提升≥2分（采用5分制）"`

---

## ⚠️ 注意事项

1. **必须先运行主流水线**生成粗症状数据
   ```bash
   python main_pipeline.py
   ```

2. **需要配置LLM API Key**
   查看 `CONFIG_API_KEY.txt` 或 `.env` 文件

3. **首次运行建议使用默认参数**（只生成2个症状）
   
4. **数据质量可能因LLM输出波动**，如发现质量下降可重试

---

## 🧪 方案B验证总结

### 已实现功能

✅ 子症状生成（基于4维度体系）  
✅ 针对性干预生成（继承粗框架但更具体）  
✅ 理论一致性检查  
✅ 6维度质量评分  
✅ 数据分析工具  

### 验证目标

- [ ] 子症状是否比粗症状更具体？
- [ ] 干预是否比粗干预更有针对性？
- [ ] 指标是否更可量化？
- [ ] 理论框架是否保持一致？
- [ ] 质量分数是否达标（≥0.85）？

---

## 🎯 下一步计划

如果方案B验证成功，可以考虑：

1. **扩展到所有粗症状**（15个）
2. **增加人群场景标签**（职场/学生/产后等）
3. **添加时间阶梯计划**（分阶段干预）
4. **完善质量评估体系**（更细化的评分维度）

---

## 📝 相关文档

- 主项目文档：`README.md`
- 细化任务说明：`细化任务.md`
- 解决方案文档：`solution.md`

