"""
Step 1: 症状标准化
从原始症状列表生成标准化的症状数据结构
"""
import json
import logging
from typing import List, Dict, Any
from pathlib import Path
from config import Config
from utils import save_json_file, load_json_file

logger = logging.getLogger(__name__)


def load_symptoms_from_file(file_path: str) -> List[str]:
    """
    从文件加载症状列表
    支持格式：JSON 数组、文本文件（每行一个）、CSV
    """
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        logger.error(f"症状文件不存在: {file_path}")
        return []
    
    # 如果是 JSON
    if file_path.endswith('.json'):
        data = load_json_file(file_path)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'symptoms' in data:
            return data['symptoms']
        else:
            logger.error("JSON 格式不正确")
            return []
    
    # 如果是文本文件
    elif file_path.endswith(('.txt', '.csv')):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 如果是 CSV，尝试解析
                symptoms = []
                for line in lines:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    # CSV 格式：假设第一列是症状
                    if ',' in line:
                        symptom = line.split(',')[0].strip()
                    else:
                        symptom = line
                    if symptom:
                        symptoms.append(symptom)
                return symptoms
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            return []
    
    else:
        logger.error(f"不支持的文件格式: {file_path}")
        return []


def standardize_symptoms(symptoms: List[str]) -> List[Dict[str, Any]]:
    """
    标准化症状列表，生成初始数据结构
    """
    standardized = []
    
    for idx, symptom in enumerate(symptoms, 1):
        standardized.append({
            "id": f"symptom_{idx:04d}",
            "symptom": symptom.strip(),
            "status": "pending",
            "p3_framework": None,
            "proceed_framework": None,
            "recommended_interventions": None,
            "evaluation_metrics": None,
            "quality_score": None,
            "created_at": None,
            "updated_at": None,
            "retry_count": 0,
            "error_message": None
        })
    
    logger.info(f"已标准化 {len(standardized)} 个症状")
    return standardized


def save_symptoms(symptoms: List[Dict[str, Any]], output_file: str = None):
    """保存标准化的症状数据"""
    if output_file is None:
        output_file = f"{Config.DATA_DIR}/step1_standardized_symptoms.json"
    
    # 确保目录存在
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    result = {
        "total": len(symptoms),
        "pending": len([s for s in symptoms if s['status'] == 'pending']),
        "processing": len([s for s in symptoms if s['status'] == 'processing']),
        "completed": len([s for s in symptoms if s['status'] == 'completed']),
        "failed": len([s for s in symptoms if s['status'] == 'failed']),
        "symptoms": symptoms
    }
    
    if save_json_file(result, output_file):
        logger.info(f"已保存标准化症状到: {output_file}")
        return output_file
    else:
        logger.error("保存标准化症状失败")
        return None


def load_standardized_symptoms(input_file: str = None) -> List[Dict[str, Any]]:
    """加载已标准化的症状数据"""
    if input_file is None:
        input_file = f"{Config.DATA_DIR}/step1_standardized_symptoms.json"
    
    data = load_json_file(input_file)
    if data and isinstance(data, dict) and 'symptoms' in data:
        return data['symptoms']
    elif isinstance(data, list):
        return data
    else:
        logger.error("无法加载标准化症状数据")
        return []


def run_step1(input_file: str, output_file: str = None):
    """
    运行 Step 1：症状标准化
    
    参数:
        input_file: 输入的症状文件路径
        output_file: 输出文件路径
    """
    logger.info("="*60)
    logger.info("开始执行 Step 1: 症状标准化")
    logger.info("="*60)
    
    # 加载症状
    symptoms_raw = load_symptoms_from_file(input_file)
    if not symptoms_raw:
        logger.error("没有加载到任何症状，请检查输入文件")
        return None
    
    logger.info(f"从文件加载了 {len(symptoms_raw)} 个原始症状")
    
    # 标准化
    symptoms_standardized = standardize_symptoms(symptoms_raw)
    
    # 保存
    output_path = save_symptoms(symptoms_standardized, output_file)
    
    logger.info(f"Step 1 完成！共标准化 {len(symptoms_standardized)} 个症状")
    return output_path


if __name__ == "__main__":
    # 示例用法
    example_output = run_step1(
        input_file="data/symptoms.txt",  # 可以不存在
        output_file=None  # 使用默认路径
    )
    print(f"输出文件: {example_output}")

