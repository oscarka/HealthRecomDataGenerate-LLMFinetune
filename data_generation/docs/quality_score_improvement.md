# 质量评分改进方案

## 问题分析

### 现状
- **大部分样本**：质量分数 = 1.0
- **个别样本**：质量分数 = 0.85（"早晨完全不想进食"）

### 扣分原因

检查源码 `steps_refined/sub_symptom_generation.py:294`：
```python
if not is_more_specific(interventions, parent_interventions):
    score -= 0.15
    logger.debug("干预不够具体")
```

**判定逻辑**（第338行）：
```python
return refined_has_detail and len(refined_text) > len(parent_text) * 0.8
```

### 数据对比

| 样本 | 文本长度 | 质量分数 | 原因 |
|------|---------|---------|------|
| 早晨起床后持续疲惫感 | 1232 字符 | 1.0 | ✓ 通过 |
| 早晨完全不想进食 | 489 字符 | 0.85 | ✗ 扣0.15（文本过短） |

### 问题根源

1. **评分标准不够明确**
   - 用户不知道扣分原因
   - 只靠文本长度判断不够客观

2. **评分逻辑单一**
   - 只看文本长度比例（80%）
   - 没有考虑内容实际质量

3. **缺少详细说明**
   - 没有解释为什么是0.85
   - 没有记录具体的扣分项

---

## 改进方案

### 方案1：增加评分详情（推荐）

**修改 `calculate_refined_quality_score` 函数**：

```python
def calculate_refined_quality_score(...) -> Tuple[float, Dict[str, Any]]:
    """
    返回评分和详细扣分原因
    """
    score = 1.0
    reasons = []  # 记录扣分原因
    
    # 1. 结构完整性 (20%)
    # ...
    if missing:
        score -= 0.2
        reasons.append({"维度": "结构完整性", "扣分": 0.2, "原因": f"缺失字段: {missing}"})
    
    # 2. 干预针对性 (25%)
    # ...
    if not is_more_specific(interventions, parent_interventions):
        score -= 0.15
        reasons.append({
            "维度": "干预针对性", 
            "扣分": 0.15, 
            "原因": f"文本长度不足（{len(refined_text)} < {len(parent_text)*0.8}）"
        })
    
    return score, {"reasons": reasons, "dimensions": {...}}
```

**输出数据结构**：
```json
{
  "quality_score": 0.85,
  "quality_details": {
    "reasons": [
      {
        "维度": "干预针对性",
        "扣分": 0.15,
        "原因": "文本长度不足（489 < 1000*0.8）"
      }
    ],
    "dimensions": {
      "结构完整性": 1.0,
      "干预针对性": 0.85,
      "理论一致性": 1.0,
      "指标可量化性": 1.0,
      "个性化程度": 1.0
    }
  }
}
```

### 方案2：调整评分逻辑

**改进 `is_more_specific` 函数**：

```python
def is_more_specific(refined: List, parent: List) -> Tuple[bool, str]:
    """检查细化干预是否比粗干预更具体，返回布尔值和说明"""
    if not parent:
        return True, "无粗数据对比"
    
    refined_text = json.dumps(refined, ensure_ascii=False)
    parent_text = json.dumps(parent, ensure_ascii=False)
    
    # 检查1：关键词
    action_keywords = ['每日', '每周', '分钟', '小时', '评分', '频率']
    refined_has_detail = any(kw in refined_text for kw in action_keywords)
    
    # 检查2：长度比例
    length_check = len(refined_text) > len(parent_text) * 0.8
    
    # 检查3：行动数量
    action_count = sum(len(inter.get('actions', [])) for inter in refined)
    avg_actions = action_count / len(refined) if refined else 0
    
    # 综合判断
    if refined_has_detail and (length_check or avg_actions >= 2.5):
        return True, "✓ 通过（关键词+长度/行动数）"
    elif refined_has_detail and not length_check:
        return False, f"文本长度不足（{len(refined_text)}/{int(len(parent_text)*0.8)}）"
    else:
        return False, "缺少具体性关键词"
```

### 方案3：统一标准文档

**创建评分标准说明文档**：

```markdown
## 质量评分标准

### 6个评分维度

| 维度 | 权重 | 评分标准 | 扣分规则 |
|------|------|---------|---------|
| 结构完整性 | 20% | 必要字段存在 | 每缺失1个字段 -0.1 |
| 干预针对性 | 25% | 比粗干预更具体 | 文本长度<80% 或 缺少关键词 -0.15 |
| 理论一致性 | 25% | 继承粗框架 | 缺少P3或PROCEED -0.25 |
| 指标可量化性 | 20% | 包含数值指标 | 指标<3条 或 无可量化关键词 -0.2 |
| 个性化程度 | 10% | 子症状更具体 | 子症状不长于粗症状 -0.1 |

### 总分计算

- 满分：1.0
- 通过标准：≥0.85
- 优质标准：≥0.95

### 常见扣分情况

1. **0.85分**：干预针对性不足（文本长度不够）
2. **0.80分**：结构不完整（缺失评估指标）
3. **0.90分**：理论框架轻微不一致

### 如何提升分数

- 确保每条干预有3+个行动
- 文本长度达到粗数据的80%
- 包含具体数值（如"每日30分钟"）
- 保持理论框架完整
```

---

## 实施建议

### 快速修复（推荐）

**修改代码，增加评分详情**：
1. 在 `calculate_refined_quality_score` 中返回扣分原因
2. 保存到数据文件的 `quality_details` 字段
3. 在分析工具中显示扣分原因

### 完整改进

1. **统一评分标准**（方案3）
   - 创建评分标准文档
   - 明确每个维度的评判规则

2. **改进评分逻辑**（方案2）
   - 不只依赖文本长度
   - 考虑行动数量、关键词密度

3. **增加评分透明度**（方案1）
   - 记录详细的扣分原因
   - 显示每维度的得分

---

## 结论

**当前问题**：
- 0.85分的原因不够明确
- 评分标准依赖单一因素（文本长度）
- 用户无法知道如何改进

**改进方向**：
1. ✅ 增加评分详情（记录扣分原因）
2. ✅ 改进评分逻辑（多维度判断）
3. ✅ 统一评分标准（明确文档）

**建议优先级**：
1. **高优先级**：方案1（增加评分详情）- 快速实现，立即生效
2. **中优先级**：方案2（改进逻辑）- 提升准确性
3. **低优先级**：方案3（统一文档）- 长期规范

