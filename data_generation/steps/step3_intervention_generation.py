"""
Step 3: 干预建议与评估指标生成
"""
import json
import logging
from typing import List, Dict, Any, Optional
from config import Config
from utils import (
    load_json_file, save_json_file, call_llm_api, parse_json_response,
    get_llm_config
)

logger = logging.getLogger(__name__)


def build_step3_prompt(symptom: str, possible_causes: List[str], 
                      p3_framework: Dict, proceed_framework: Dict) -> str:
    """构建 Step 3 的 Prompt"""
    
    template = """根据以下完整分析，生成面向职场人群的个性化健康干预建议。

症状：{symptom}
可能原因：{possible_causes}
P3框架分析：{p3_framework}
PROCEED框架分析：{proceed_framework}

要求：
1. interventions字段分为 生活方式、心理、环境 三类，每类至少2-3条具体行动
2. evaluation_metrics 字段包含至少3项可量化指标（如"HRV提升10%"、"睡眠时长增加至7小时"、"主观疲劳评分下降30%"）
3. 所有干预建议必须能与p3_framework和proceed_framework形成明确的理论对应关系
4. 禁止生成超出亚健康范畴的医疗性干预
5. JSON格式输出

输出结构：
{{
  "recommended_interventions": [
    {{"type": "生活方式", "actions": [...]}},
    {{"type": "心理", "actions": [...]}},
    {{"type": "环境", "actions": [...]}}
  ],
  "evaluation_metrics": [...],
  "theoretical_correspondence": "每条干预对应的理论来源说明"
}}

请生成完整的JSON结构。"""
    
    return template.format(
        symptom=symptom,
        possible_causes=json.dumps(possible_causes, ensure_ascii=False),
        p3_framework=json.dumps(p3_framework, ensure_ascii=False),
        proceed_framework=json.dumps(proceed_framework, ensure_ascii=False)
    )


def generate_interventions(symptom_data: Dict[str, Any], config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """生成干预建议"""
    symptom = symptom_data['symptom']
    possible_causes = symptom_data.get('possible_causes', [])
    p3_framework = symptom_data.get('p3_framework', {})
    proceed_framework = symptom_data.get('proceed_framework', {})
    
    logger.info(f"正在生成干预建议: {symptom}")
    
    # 检查必要数据
    if not possible_causes or not p3_framework or not proceed_framework:
        logger.error(f"缺少必要数据: {symptom}")
        return None
    
    # 构建 Prompt
    prompt = build_step3_prompt(symptom, possible_causes, p3_framework, proceed_framework)
    
    # 调用 LLM
    response = call_llm_api(prompt, config)
    if not response:
        return None
    
    # 解析响应
    result = parse_json_response(response)
    if not result:
        return None
    
    # 验证必要字段
    if 'recommended_interventions' not in result:
        result['recommended_interventions'] = []
    if 'evaluation_metrics' not in result:
        result['evaluation_metrics'] = []
    
    return result


def process_symptoms(symptoms: List[Dict[str, Any]], config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """批量处理症状生成干预建议"""
    total = len(symptoms)
    completed = 0
    failed = 0
    
    for idx, symptom_data in enumerate(symptoms, 1):
        symptom = symptom_data['symptom']
        
        # 跳过已完成的
        if symptom_data.get('recommended_interventions'):
            completed += 1
            continue
        
        logger.info(f"处理进度: {idx}/{total} - {symptom}")
        
        try:
            result = generate_interventions(symptom_data, config)
            if result:
                symptom_data['recommended_interventions'] = result.get('recommended_interventions', [])
                symptom_data['evaluation_metrics'] = result.get('evaluation_metrics', [])
                symptom_data['theoretical_correspondence'] = result.get('theoretical_correspondence', '')
                completed += 1
            else:
                failed += 1
                symptom_data['error_message'] = "干预生成失败"
        except Exception as e:
            logger.error(f"处理异常: {symptom} - {e}")
            failed += 1
    
    logger.info(f"处理完成: 总计={total}, 完成={completed}, 失败={failed}")
    return symptoms


def run_step3(input_file: str, output_file: str = None):
    """运行 Step 3"""
    logger.info("="*60)
    logger.info("开始执行 Step 3: 干预生成")
    logger.info("="*60)
    
    data = load_json_file(input_file)
    if not data:
        return None
    
    symptoms = data.get('symptoms', []) if isinstance(data, dict) else data
    logger.info(f"加载了 {len(symptoms)} 个症状")
    
    llm_config = get_llm_config()
    symptoms_processed = process_symptoms(symptoms, llm_config)
    
    if output_file is None:
        output_file = f"{Config.DATA_DIR}/step3_interventions.json"
    
    result = {
        "total": len(symptoms_processed),
        "completed": len([s for s in symptoms_processed if s.get('recommended_interventions')]),
        "failed": len([s for s in symptoms_processed if not s.get('recommended_interventions')]),
        "symptoms": symptoms_processed
    }
    
    if save_json_file(result, output_file):
        logger.info(f"✓ Step 3 完成！已保存到: {output_file}")
        return output_file
    else:
        return None


if __name__ == "__main__":
    from config import Config
    Config.ensure_dirs()
    run_step3(f"{Config.DATA_DIR}/step2_theory_framework.json")

