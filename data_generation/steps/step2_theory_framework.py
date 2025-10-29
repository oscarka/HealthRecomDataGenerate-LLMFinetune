"""
Step 2: 理论框架生成（P3 + PRECEDE-PROCEED）
"""
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from config import Config
from utils import (
    save_json_file, load_json_file, load_prompt, format_prompt,
    call_llm_api, parse_json_response, save_progress,
    get_llm_config
)

logger = logging.getLogger(__name__)


def build_step2_prompt(symptom: str) -> str:
    """构建 Step 2 的 Prompt"""
    template = load_prompt("step2_theory_framework")
    
    # 如果模板不存在，使用内嵌模板
    if not template:
        template = """请基于 P3（Predisposing, Enabling, Reinforcing）与 PRECEDE-PROCEED 健康教育理论，
对症状"{symptom}"进行结构化健康管理推理。

要求：
1. **possible_causes**：列举3-5项可直接导致该症状的行为或环境因素，必须为可观察、可改变的因素
2. **p3_framework** 必须包含三个子字段：
   - predisposing_factors（倾向性因素）：影响健康认知/态度/价值观的因素，至少2条
   - enabling_factors（促成性因素）：影响健康行为的资源/技能/环境因素，至少2条
   - reinforcing_factors（强化性因素）：影响行为持续性的反馈/激励因素，至少2条
3. **proceed_framework** 必须包含：
   - behavioral_assessment（行为评估）：可观察的不健康行为，至少2条
   - environmental_assessment（环境评估）：物理/社会环境影响，至少2条
   - policy_support（政策支持现状）：现有或缺失的制度保障，1条即可
4. 所有因素必须与 possible_causes 存在逻辑关联
5. 禁止出现中医、宗教、玄学内容
6. 严格限制在亚健康范畴，禁止涉及器质性疾病

输出格式：纯JSON，不要额外文字说明。

请生成完整的JSON结构，包含 symptom、possible_causes、p3_framework、proceed_framework 字段。
"""
    
    return format_prompt(template, symptom=symptom)


def generate_theory_framework(symptom: str, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    生成理论框架（P3 + PROCEED）
    
    参数:
        symptom: 症状描述
        config: LLM 配置
    
    返回:
        包含理论框架的字典，如果失败返回 None
    """
    logger.info(f"正在生成理论框架: {symptom}")
    
    # 构建 Prompt
    prompt = build_step2_prompt(symptom)
    
    # 调用 LLM
    response = call_llm_api(prompt, config)
    if not response:
        logger.error("LLM API 调用失败")
        return None
    
    # 解析响应
    result = parse_json_response(response)
    if not result:
        logger.error("无法解析 LLM 响应")
        return None
    
    # 验证必要字段
    required_fields = ["symptom", "possible_causes", "p3_framework", "proceed_framework"]
    missing = [f for f in required_fields if f not in result]
    if missing:
        logger.warning(f"缺少必要字段: {missing}")
        # 尝试填充缺失字段
        if "possible_causes" not in result:
            result["possible_causes"] = []
        if "p3_framework" not in result:
            result["p3_framework"] = {
                "predisposing_factors": [],
                "enabling_factors": [],
                "reinforcing_factors": []
            }
        if "proceed_framework" not in result:
            result["proceed_framework"] = {
                "behavioral_assessment": [],
                "environmental_assessment": [],
                "policy_support": []
            }
    
    # 确保 symptom 字段正确
    if "symptom" not in result or not result["symptom"]:
        result["symptom"] = symptom
    
    logger.info(f"成功生成理论框架: {symptom}")
    return result


def process_symptoms(symptoms: List[Dict[str, Any]], config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    批量处理症状，生成理论框架
    
    参数:
        symptoms: 症状列表
        config: LLM 配置
    
    返回:
        处理后的症状列表
    """
    total = len(symptoms)
    completed = 0
    failed = 0
    
    for idx, symptom_data in enumerate(symptoms, 1):
        # 跳过已完成的
        if symptom_data.get('status') == 'completed' and symptom_data.get('p3_framework'):
            completed += 1
            logger.info(f"跳过已完成的症状: {symptom_data['symptom']}")
            continue
        
        symptom = symptom_data['symptom']
        symptom_data['status'] = 'processing'
        logger.info(f"处理进度: {idx}/{total} - {symptom}")
        
        try:
            # 生成理论框架
            theory_result = generate_theory_framework(symptom, config)
            
            if theory_result:
                # 更新数据
                symptom_data['p3_framework'] = theory_result.get('p3_framework')
                symptom_data['proceed_framework'] = theory_result.get('proceed_framework')
                symptom_data['possible_causes'] = theory_result.get('possible_causes')
                symptom_data['status'] = 'completed'
                symptom_data['error_message'] = None
                completed += 1
                logger.info(f"✓ 成功处理: {symptom}")
            else:
                symptom_data['status'] = 'failed'
                symptom_data['error_message'] = "LLM 生成失败"
                failed += 1
                logger.error(f"✗ 处理失败: {symptom}")
                # 重试计数
                symptom_data['retry_count'] = symptom_data.get('retry_count', 0) + 1
        
        except Exception as e:
            logger.error(f"处理异常: {symptom} - {e}")
            symptom_data['status'] = 'failed'
            symptom_data['error_message'] = str(e)
            failed += 1
        
        # 每处理一个就保存一次（防止断点重启丢失）
        save_progress("step2", symptoms, "step2_theory_framework.json")
    
    logger.info(f"处理完成: 总计={total}, 完成={completed}, 失败={failed}")
    return symptoms


def run_step2(input_file: str, output_file: str = None):
    """
    运行 Step 2：理论框架生成
    
    参数:
        input_file: 输入文件路径（Step 1 的输出）
        output_file: 输出文件路径
    """
    logger.info("="*60)
    logger.info("开始执行 Step 2: 理论框架生成")
    logger.info("="*60)
    
    # 加载 Step 1 的输出
    data = load_json_file(input_file)
    if not data:
        logger.error(f"无法加载输入文件: {input_file}")
        return None
    
    symptoms = data.get('symptoms', []) if isinstance(data, dict) else data
    if not symptoms:
        logger.error("没有症状数据")
        return None
    
    logger.info(f"加载了 {len(symptoms)} 个症状")
    
    # 获取 LLM 配置
    llm_config = get_llm_config()
    
    # 处理症状
    symptoms_processed = process_symptoms(symptoms, llm_config)
    
    # 保存结果
    if output_file is None:
        output_file = f"{Config.DATA_DIR}/step2_theory_framework.json"
    
    result = {
        "total": len(symptoms_processed),
        "completed": len([s for s in symptoms_processed if s['status'] == 'completed']),
        "failed": len([s for s in symptoms_processed if s['status'] == 'failed']),
        "symptoms": symptoms_processed
    }
    
    if save_json_file(result, output_file):
        logger.info(f"✓ Step 2 完成！已保存到: {output_file}")
        logger.info(f"完成: {result['completed']}, 失败: {result['failed']}")
        return output_file
    else:
        logger.error("保存结果失败")
        return None


if __name__ == "__main__":
    from config import Config
    Config.ensure_dirs()
    
    # 示例用法
    run_step2(
        input_file=f"{Config.DATA_DIR}/step1_standardized_symptoms.json",
        output_file=None
    )

