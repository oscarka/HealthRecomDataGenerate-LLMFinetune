"""
细化症状生成模块（方案B验证）
从粗症状生成子症状和细化干预方案
"""
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from config import Config
from utils import (
    load_json_file, save_json_file, call_llm_api, 
    parse_json_response, get_llm_config
)

logger = logging.getLogger(__name__)


# 子症状分类体系定义
SUBSYMPTOM_DIMENSIONS = {
    "时机维度": ["餐前", "用餐时", "餐后"],
    "量级维度": ["完全无食欲", "轻度下降", "间歇性波动"],
    "时段维度": ["早晨", "午后", "傍晚/夜间"],
    "生理维度": ["厌食感", "腹胀感", "味觉异常", "吞咽困难"]
}


def build_sub_symptom_prompt(parent_symptom: str, possible_causes: List[str]) -> str:
    """
    构建子症状生成的Prompt
    要求生成3-5个子症状，覆盖不同维度
    """
    template = f"""请基于以下粗症状"**{parent_symptom}**"，生成3-5个细化的子症状。

原始粗症状：{parent_symptom}
可能原因：{json.dumps(possible_causes, ensure_ascii=False)}

要求：
1. 子症状必须从以下维度中选择，**每个子症状明确标注属于哪一类**：
   - 时机维度：餐前/用餐时/餐后
   - 量级维度：完全无食欲/轻度下降/间歇性波动
   - 时段维度：早晨/午后/傍晚或夜间
   - 生理维度：厌食感/腹胀感/味觉异常/吞咽困难

2. 每个子症状应描述清晰、可观察
3. 子症状之间应互补，**不能相互重叠**
4. 保留原始粗症状的核心理念，但更具体化

**重要：只输出JSON数组，不要任何额外的文字说明。**

输出格式示例：
[
  {{
    "sub_symptom": "具体子症状描述",
    "dimension": "所属维度（如：时机维度/量级维度）",
    "dimension_type": "具体类型（如：餐前/轻度下降）",
    "observable_indicators": ["可观察的表现1", "可观察的表现2"],
    "parent_symptom": "{parent_symptom}"
  }}
]

请开始生成（确保至少3个子症状）："""

    return template


def generate_sub_symptoms(parent_symptom: str, possible_causes: List[str], 
                         config: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
    """
    生成子症状列表
    
    参数:
        parent_symptom: 粗症状
        possible_causes: 可能原因列表
        config: LLM配置
    
    返回:
        子症状列表
    """
    logger.info(f"正在为粗症状'{parent_symptom}'生成子症状")
    
    prompt = build_sub_symptom_prompt(parent_symptom, possible_causes)
    
    # 调用LLM
    response = call_llm_api(prompt, config)
    if not response:
        logger.error("LLM生成失败")
        return None
    
    # 解析响应
    try:
        # 尝试直接解析
        result = json.loads(response.strip())
    except json.JSONDecodeError:
        # 尝试查找第一个[和最后一个]
        start = response.find('[')
        end = response.rfind(']')
        if start >= 0 and end > start:
            try:
                result = json.loads(response[start:end+1])
            except:
                result = parse_json_response(response)
        else:
            result = parse_json_response(response)
    except Exception as e:
        logger.warning(f"直接解析失败: {e}")
        result = parse_json_response(response)
    
    if not result:
        logger.error("无法解析LLM响应")
        return None
    
    # 验证是数组
    if not isinstance(result, list):
        # 如果不是数组，尝试从对象中提取
        if isinstance(result, dict):
            # 可能是包装在单个对象中
            if 'sub_symptoms' in result:
                result = result['sub_symptoms']
            else:
                logger.error("响应不是数组格式")
                return None
        else:
            logger.error("响应不是数组格式")
            return None
    
    # 验证每个子症状的必要字段
    valid_subs = []
    for idx, sub in enumerate(result, 1):
        if not isinstance(sub, dict):
            logger.warning(f"子症状 {idx} 不是字典格式，跳过")
            continue
        
        required_fields = ['sub_symptom', 'dimension', 'dimension_type', 'observable_indicators']
        missing = [f for f in required_fields if f not in sub]
        if missing:
            logger.warning(f"子症状 {idx} 缺少字段: {missing}，跳过")
            continue
        
        # 确保parent_symptom字段存在
        if 'parent_symptom' not in sub:
            sub['parent_symptom'] = parent_symptom
        
        valid_subs.append(sub)
    
    if len(valid_subs) < 2:
        logger.warning(f"生成的子症状数量不足（要求≥2，实际{len(valid_subs)}）")
    
    logger.info(f"成功生成 {len(valid_subs)} 个子症状")
    return valid_subs


def build_refined_intervention_prompt(
    sub_symptom: str,
    parent_symptom_data: Dict[str, Any]
) -> str:
    """
    构建细化干预生成的Prompt
    基于粗症状的理论框架，为子症状生成更具体的干预
    """
    parent_p3 = parent_symptom_data.get('p3_framework', {})
    parent_proceed = parent_symptom_data.get('proceed_framework', {})
    parent_interventions = parent_symptom_data.get('recommended_interventions', [])
    parent_metrics = parent_symptom_data.get('evaluation_metrics', [])
    
    template = f"""请基于以下信息，为细化症状生成个性化健康干预方案。

**粗症状**：{parent_symptom_data.get('symptom', '')}
**细化子症状**：{sub_symptom}

粗症状的P3框架：
{json.dumps(parent_p3, ensure_ascii=False, indent=2)}

粗症状的PROCEED框架：
{json.dumps(parent_proceed, ensure_ascii=False, indent=2)}

粗症状的干预基础（供参考，但需要更针对性）：
{json.dumps(parent_interventions, ensure_ascii=False, indent=2)}

要求：
1. **继承粗症状的理论框架**（P3和PROCEED），但针对子症状"**{sub_symptom}**"微调
2. **干预必须更具体、更有针对性**：
   - 生活方式干预：针对子症状的具体行动（如"餐前10分钟散步"而非泛泛的"规律进餐"）
   - 心理干预：针对子症状的认知调整（如"记录餐前心情与食欲关系"）
   - 环境干预：针对子症状的环境改造（如"关闭电子设备营造安静用餐环境"）
3. **评估指标必须可量化且与子症状直接相关**：
   - 例如"餐前食欲评分提升≥2分"而非"食欲改善"
4. **保持理论一致性**：所有干预都能追溯到P3/PROCEED框架

输出格式（纯JSON）：
{{
  "sub_symptom": "{sub_symptom}",
  "parent_symptom": "{parent_symptom_data.get('symptom', '')}",
  "p3_framework": {{}},
  "proceed_framework": {{}},
  "recommended_interventions": [
    {{"type": "生活方式", "actions": [...]}},
    {{"type": "心理", "actions": [...]}},
    {{"type": "环境", "actions": [...]}}
  ],
  "evaluation_metrics": [...],
  "theoretical_correspondence": "说明如何继承并微调粗症状框架"
}}

请生成完整的JSON，确保理论与粗症状一致但干预更具体。"""
    
    return template


def generate_refined_interventions(
    sub_symptom_data: Dict[str, Any],
    parent_symptom_data: Dict[str, Any],
    config: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    为子症状生成细化干预方案
    
    参数:
        sub_symptom_data: 子症状数据
        parent_symptom_data: 粗症状数据
        config: LLM配置
    
    返回:
        完整的细化样本
    """
    sub_symptom = sub_symptom_data.get('sub_symptom', '')
    logger.info(f"正在为子症状'{sub_symptom}'生成细化干预")
    
    prompt = build_refined_intervention_prompt(sub_symptom, parent_symptom_data)
    
    # 调用LLM
    response = call_llm_api(prompt, config)
    if not response:
        logger.error("LLM生成失败")
        return None
    
    # 解析响应
    result = parse_json_response(response)
    if not result:
        logger.error("无法解析LLM响应")
        return None
    
    # 验证必要字段
    required_fields = ['sub_symptom', 'recommended_interventions', 'evaluation_metrics']
    missing = [f for f in required_fields if f not in result]
    if missing:
        logger.error(f"响应缺少必要字段: {missing}")
        return None
    
    # 补充子症状的元信息
    result['sub_symptom_meta'] = {
        'dimension': sub_symptom_data.get('dimension'),
        'dimension_type': sub_symptom_data.get('dimension_type'),
        'observable_indicators': sub_symptom_data.get('observable_indicators', [])
    }
    
    # 计算质量分数（详细版）
    quality_score, quality_details = calculate_refined_quality_score(result, parent_symptom_data)
    result['quality_score'] = quality_score
    result['quality_details'] = quality_details
    
    logger.info(f"成功为子症状'{sub_symptom}'生成细化干预，质量分数: {quality_score}")
    if quality_details.get('reasons'):
        for reason in quality_details['reasons']:
            logger.debug(f"  扣分: {reason['dimension']} - {reason['details']}")
    
    return result


def calculate_refined_quality_score(
    refined_data: Dict[str, Any],
    parent_data: Dict[str, Any]
) -> tuple[float, Dict[str, Any]]:
    """
    计算细化数据的质量分数（6维评分）
    
    参数:
        refined_data: 细化数据
        parent_data: 粗症状数据
    
    返回:
        (质量分数, 评分详情)
    """
    score = 1.0
    details = {
        "dimension_scores": {},
        "reasons": []
    }
    
    # 1. 结构完整性 (20%)
    required_fields = ['sub_symptom', 'parent_symptom', 'recommended_interventions', 'evaluation_metrics']
    missing = [f for f in required_fields if f not in refined_data or not refined_data[f]]
    dim_score = 1.0
    if missing:
        dim_score -= 0.2
        score -= 0.2
        details["reasons"].append({
            "dimension": "结构完整性",
            "score": dim_score,
            "details": f"缺失字段: {missing}"
        })
    details["dimension_scores"]["结构完整性"] = dim_score
    
    # 2. 干预针对性 (25%)
    interventions = refined_data.get('recommended_interventions', [])
    dim_score = 1.0
    
    if len(interventions) < 3:
        dim_score -= 0.25
        score -= 0.25
        details["reasons"].append({
            "dimension": "干预针对性",
            "score": dim_score,
            "details": f"干预类型不足（只有{len(interventions)}类，需要3类）"
        })
    else:
        # 检查是否比粗数据更具体
        parent_interventions = parent_data.get('recommended_interventions', [])
        is_specific, reason = is_more_specific_with_reason(interventions, parent_interventions)
        if not is_specific:
            dim_score -= 0.15
            score -= 0.15
            details["reasons"].append({
                "dimension": "干预针对性",
                "score": dim_score,
                "details": reason
            })
    
    details["dimension_scores"]["干预针对性"] = dim_score
    
    # 3. 理论一致性 (25%)
    dim_score = 1.0
    
    if not refined_data.get('p3_framework') or not refined_data.get('proceed_framework'):
        dim_score -= 0.25
        score -= 0.25
        details["reasons"].append({
            "dimension": "理论一致性",
            "score": dim_score,
            "details": "缺少P3或PROCEED框架"
        })
    else:
        # 检查是否与粗症状逻辑一致
        if not validate_theory_consistency(refined_data, parent_data):
            dim_score -= 0.15
            score -= 0.15
            details["reasons"].append({
                "dimension": "理论一致性",
                "score": dim_score,
                "details": "框架子字段不完整"
            })
    
    details["dimension_scores"]["理论一致性"] = dim_score
    
    # 4. 指标可量化性 (20%)
    metrics = refined_data.get('evaluation_metrics', [])
    dim_score = 1.0
    
    if len(metrics) < 3:
        dim_score -= 0.2
        score -= 0.2
        details["reasons"].append({
            "dimension": "指标可量化性",
            "score": dim_score,
            "details": f"评估指标不足（只有{len(metrics)}条，需要≥3条）"
        })
    else:
        # 检查是否比粗指标更具体
        parent_metrics = parent_data.get('evaluation_metrics', [])
        is_quantifiable, reason = is_more_quantifiable_with_reason(metrics, parent_metrics)
        if not is_quantifiable:
            dim_score -= 0.1
            score -= 0.1
            details["reasons"].append({
                "dimension": "指标可量化性",
                "score": dim_score,
                "details": reason
            })
    
    details["dimension_scores"]["指标可量化性"] = dim_score
    
    # 5. 个性化程度 (10%) - 新增
    sub_symptom = refined_data.get('sub_symptom', '')
    parent_symptom = refined_data.get('parent_symptom', '')
    dim_score = 1.0
    
    if not is_personalized(sub_symptom, parent_symptom):
        dim_score -= 0.1
        score -= 0.1
        details["reasons"].append({
            "dimension": "个性化程度",
            "score": dim_score,
            "details": f"子症状长度不足（{len(sub_symptom)} ≤ {len(parent_symptom)}）"
        })
    
    details["dimension_scores"]["个性化程度"] = dim_score
    
    final_score = max(0.0, min(1.0, score))
    details["final_score"] = final_score
    
    return final_score, details


def is_more_specific(refined: List, parent: List) -> bool:
    """检查细化干预是否比粗干预更具体"""
    if not parent:
        return True
    
    # 简单的字符串长度和具体性检查
    refined_text = json.dumps(refined, ensure_ascii=False)
    parent_text = json.dumps(parent, ensure_ascii=False)
    
    # 细化应该包含更多动作细节
    action_keywords = ['每日', '每周', '分钟', '小时', '评分', '频率']
    refined_has_detail = any(kw in refined_text for kw in action_keywords)
    
    return refined_has_detail and len(refined_text) > len(parent_text) * 0.8


def is_more_specific_with_reason(refined: List, parent: List) -> tuple[bool, str]:
    """检查细化干预是否比粗干预更具体，返回结果和原因"""
    if not parent:
        return True, "无粗数据对比，通过"
    
    refined_text = json.dumps(refined, ensure_ascii=False)
    parent_text = json.dumps(parent, ensure_ascii=False)
    
    # 检查关键词
    action_keywords = ['每日', '每周', '分钟', '小时', '评分', '频率']
    refined_has_detail = any(kw in refined_text for kw in action_keywords)
    
    # 检查长度
    min_length = len(parent_text) * 0.8
    is_long_enough = len(refined_text) > min_length
    
    if not refined_has_detail:
        return False, f"缺少具体性关键词（{len([k for k in action_keywords if k in refined_text])}/{len(action_keywords)}）"
    elif not is_long_enough:
        return False, f"文本长度不足（{len(refined_text)} < {int(min_length)}）"
    else:
        return True, f"通过（文本长度: {len(refined_text)}）"


def is_more_quantifiable(refined: List, parent: List) -> bool:
    """检查细化指标是否比粗指标更可量化"""
    if not parent:
        return True
    
    # 检查是否包含数字、百分比等
    refined_text = json.dumps(refined, ensure_ascii=False)
    quantifiable_keywords = ['≥', '≤', '>', '<', '%', '分', '次', '小时', '分钟', '天']
    
    return any(kw in refined_text for kw in quantifiable_keywords)


def is_more_quantifiable_with_reason(refined: List, parent: List) -> tuple[bool, str]:
    """检查细化指标是否比粗指标更可量化，返回结果和原因"""
    if not parent:
        return True, "无粗数据对比，通过"
    
    refined_text = json.dumps(refined, ensure_ascii=False)
    quantifiable_keywords = ['≥', '≤', '>', '<', '%', '分', '次', '小时', '分钟', '天']
    
    found_keywords = [k for k in quantifiable_keywords if k in refined_text]
    
    if found_keywords:
        return True, f"包含可量化关键词: {found_keywords[:3]}"
    else:
        return False, "缺少可量化关键词（如≥, ≤, %, 分, 次等）"


def is_personalized(sub_symptom: str, parent_symptom: str) -> bool:
    """检查子症状是否比粗症状更个性化"""
    # 子症状应该更长、更具体
    return len(sub_symptom) > len(parent_symptom) and sub_symptom != parent_symptom


def validate_theory_consistency(refined_data: Dict, parent_data: Dict) -> bool:
    """验证理论一致性"""
    refined_p3 = refined_data.get('p3_framework', {})
    parent_p3 = parent_data.get('p3_framework', {})
    
    # 检查关键子字段
    required_fields = ['predisposing_factors', 'enabling_factors', 'reinforcing_factors']
    for field in required_fields:
        if field not in refined_p3 or not refined_p3[field]:
            return False
    
    # 检查是否与粗框架逻辑相关（简单版）
    return True


def process_refined_generation(
    parent_symptoms: List[Dict[str, Any]],
    config: Dict[str, Any],
    target_parent_symptoms: List[str] = None
) -> List[Dict[str, Any]]:
    """
    处理细化数据生成
    
    参数:
        parent_symptoms: 粗症状列表
        config: LLM配置
        target_parent_symptoms: 目标粗症状列表（用于快速验证）
    
    返回:
        细化数据列表
    """
    # 如果指定了目标症状，只处理那些
    if target_parent_symptoms:
        parent_symptoms = [s for s in parent_symptoms 
                          if s.get('symptom') in target_parent_symptoms]
    
    refined_results = []
    
    for idx, parent_symptom_data in enumerate(parent_symptoms, 1):
        parent_symptom = parent_symptom_data.get('symptom', '')
        logger.info(f"\n{'='*60}")
        logger.info(f"处理粗症状 {idx}/{len(parent_symptoms)}: {parent_symptom}")
        logger.info('='*60)
        
        # 第一步：生成子症状
        possible_causes = parent_symptom_data.get('possible_causes', [])
        sub_symptoms = generate_sub_symptoms(parent_symptom, possible_causes, config)
        
        if not sub_symptoms or len(sub_symptoms) == 0:
            logger.warning(f"粗症状'{parent_symptom}'未生成子症状，跳过")
            continue
        
        # 第二步：为每个子症状生成细化干预
        for sub_idx, sub_symptom_data in enumerate(sub_symptoms, 1):
            logger.info(f"  子症状 {sub_idx}/{len(sub_symptoms)}: {sub_symptom_data.get('sub_symptom')}")
            
            refined_interventions = generate_refined_interventions(
                sub_symptom_data, 
                parent_symptom_data, 
                config
            )
            
            if refined_interventions:
                refined_results.append(refined_interventions)
                logger.info(f"  ✓ 质量分数: {refined_interventions.get('quality_score', 0)}")
            else:
                logger.warning(f"  ✗ 生成失败")
        
        logger.info(f"完成粗症状'{parent_symptom}'，生成 {len([r for r in refined_results if parent_symptom in json.dumps(r)])} 个细化样本")
    
    return refined_results


def run_refined_generation(input_file: str, output_file: str = None, 
                          target_symptoms: List[str] = None):
    """
    运行细化数据生成（方案B验证）
    
    参数:
        input_file: 输入的粗症状文件（step4质量检查后的数据）
        output_file: 输出文件
        target_symptoms: 目标粗症状列表（快速验证用）
    """
    logger.info("="*80)
    logger.info("开始细化症状生成（方案B验证）")
    logger.info("="*80)
    
    # 加载粗症状数据
    data = load_json_file(input_file)
    if not data:
        logger.error(f"无法加载输入文件: {input_file}")
        return None
    
    passed_samples = data.get('passed_samples', [])
    if not passed_samples:
        logger.error("没有通过质量检查的粗症状数据")
        return None
    
    logger.info(f"加载了 {len(passed_samples)} 个粗症状样本")
    
    # 如果指定目标症状（快速验证）
    if target_symptoms:
        logger.info(f"快速验证模式：只处理症状 {target_symptoms}")
        passed_samples = [s for s in passed_samples if s.get('symptom') in target_symptoms]
    
    # 获取LLM配置
    llm_config = get_llm_config()
    
    # 生成细化数据
    refined_results = process_refined_generation(passed_samples, llm_config, target_symptoms)
    
    # 保存结果
    if output_file is None:
        output_file = f"{Config.DATA_DIR}/refined_symptoms.json"
    
    result = {
        "total": len(refined_results),
        "generated_at": None,
        "source_file": input_file,
        "target_parent_symptoms": target_symptoms or [s.get('symptom') for s in passed_samples],
        "refined_samples": refined_results
    }
    
    if save_json_file(result, output_file):
        logger.info(f"\n{'='*80}")
        logger.info(f"✓ 细化数据生成完成！")
        logger.info(f"生成数量: {len(refined_results)} 个细化样本")
        logger.info(f"输出文件: {output_file}")
        
        # 统计质量分数
        scores = [r.get('quality_score', 0) for r in refined_results]
        if scores:
            logger.info(f"质量分数: 平均={sum(scores)/len(scores):.3f}, 最低={min(scores):.3f}, 最高={max(scores):.3f}")
        
        logger.info('='*80)
        return output_file
    else:
        logger.error("保存失败")
        return None


if __name__ == "__main__":
    # 示例：快速验证（只生成"食欲不振"和"疲劳"的细化数据）
    from config import Config
    Config.ensure_dirs()
    
    import logging
    logging.basicConfig(level=logging.INFO)
    
    run_refined_generation(
        input_file=f"{Config.DATA_DIR}/step4_quality_checked.json",
        target_symptoms=["食欲不振", "疲劳"]  # 快速验证
    )

