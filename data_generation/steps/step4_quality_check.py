"""
Step 4: 质量与一致性检查
"""
import json
import logging
from typing import List, Dict, Any
from config import Config
from utils import load_json_file, save_json_file, calculate_quality_score

logger = logging.getLogger(__name__)


def check_consistency(symptoms: List[Dict[str, Any]]) -> Dict[str, Any]:
    """检查数据一致性"""
    issues = []
    
    for symptom_data in symptoms:
        symptom = symptom_data.get('symptom', '')
        
        # 检查 p3_framework 结构
        p3 = symptom_data.get('p3_framework', {})
        required_p3_fields = ['predisposing_factors', 'enabling_factors', 'reinforcing_factors']
        missing_p3 = [f for f in required_p3_fields if f not in p3]
        if missing_p3:
            issues.append(f"{symptom}: p3_framework 缺少字段 {missing_p3}")
        
        # 检查干预类型一致性
        interventions = symptom_data.get('recommended_interventions', [])
        if len(interventions) < 3:
            issues.append(f"{symptom}: 干预类型不足3类")
        
        expected_types = {'生活方式', '心理', '环境'}
        actual_types = {interv.get('type') for interv in interventions if isinstance(interv, dict)}
        missing_types = expected_types - actual_types
        if missing_types:
            issues.append(f"{symptom}: 缺少干预类型 {missing_types}")
    
    return {
        "total_checked": len(symptoms),
        "issues_found": len(issues),
        "issues": issues
    }


def run_step4(input_file: str, output_file: str = None):
    """运行 Step 4：质量检查"""
    logger.info("="*60)
    logger.info("开始执行 Step 4: 质量检查")
    logger.info("="*60)
    
    # 加载数据
    data = load_json_file(input_file)
    if not data:
        return None
    
    symptoms = data.get('symptoms', []) if isinstance(data, dict) else data
    
    # 质量评分
    quality_scores = []
    passed = []
    failed = []
    premium = []
    
    for symptom_data in symptoms:
        score = calculate_quality_score(symptom_data)
        symptom_data['quality_score'] = score
        
        quality_scores.append(score)
        
        if score >= Config.QUALITY_THRESHOLD:
            passed.append(symptom_data)
            if score >= Config.PREMIUM_THRESHOLD:
                premium.append(symptom_data)
        else:
            failed.append(symptom_data)
    
    # 一致性检查
    consistency_result = check_consistency(passed)
    
    # 统计信息
    stats = {
        "total": len(symptoms),
        "passed": len(passed),
        "failed": len(failed),
        "premium": len(premium),
        "avg_score": sum(quality_scores) / len(quality_scores) if quality_scores else 0,
        "min_score": min(quality_scores) if quality_scores else 0,
        "max_score": max(quality_scores) if quality_scores else 0,
        "consistency_issues": consistency_result['issues_found']
    }
    
    logger.info(f"质量统计: 总计={stats['total']}, 通过={stats['passed']}, 失败={stats['failed']}, 优质={stats['premium']}")
    logger.info(f"平均分: {stats['avg_score']:.2f}, 最低分: {stats['min_score']:.2f}, 最高分: {stats['max_score']:.2f}")
    
    if output_file is None:
        output_file = f"{Config.DATA_DIR}/step4_quality_checked.json"
    
    result = {
        "statistics": stats,
        "consistency_check": consistency_result,
        "passed_samples": passed,
        "failed_samples": failed,
        "premium_samples": premium
    }
    
    if save_json_file(result, output_file):
        logger.info(f"✓ Step 4 完成！已保存到: {output_file}")
        return output_file
    else:
        return None


if __name__ == "__main__":
    from config import Config
    Config.ensure_dirs()
    run_step4(f"{Config.DATA_DIR}/step3_interventions.json")

