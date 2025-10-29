"""
并行细化数据生成运行脚本
支持多API Key并行处理，保留现有数据
"""
import json
import logging
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import List, Dict, Any

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from config import Config
from steps_refined.sub_symptom_generation import (
    process_refined_generation, 
    generate_refined_interventions
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{Config.LOGS_DIR}/parallel_refined_generation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def load_existing_samples(file_path: str) -> set:
    """加载已有样本的子症状集合（用于去重）"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        existing = set()
        for sample in data.get('refined_samples', []):
            existing.add(sample.get('sub_symptom', ''))
        return existing
    except FileNotFoundError:
        return set()


def is_duplicate(new_sub_symptom: str, existing_samples: set, threshold: float = 0.8) -> bool:
    """
    检查新子症状是否与已有样本重复
    
    参数:
        new_sub_symptom: 新的子症状描述
        existing_samples: 已有样本集合
        threshold: 相似度阈值
    
    返回:
        是否重复
    """
    for existing in existing_samples:
        # 简单的相似度检查
        similarity = calculate_simple_similarity(new_sub_symptom, existing)
        if similarity > threshold:
            return True
    return False


def calculate_simple_similarity(str1: str, str2: str) -> float:
    """简单的文本相似度计算"""
    # 使用集合交集/并集
    words1 = set(str1.replace('，', ',').replace('。', '.').split())
    words2 = set(str2.replace('，', ',').replace('。', '.').split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def process_group_worker(group_name: str, symptoms: List[str], api_key: str, 
                        existing_samples: set, parent_symptoms_data: Dict[str, Any]) -> List[Dict]:
    """处理一组的worker函数（在独立进程中运行）"""
    import os
    os.environ['LLM_API_KEY'] = api_key
    
    new_samples = []
    
    # 准备LLM配置
    from config import Config
    from utils import get_llm_config
    config = {
        'api_key': api_key,
        'model': Config.LLM_MODEL,
        'base_url': Config.LLM_BASE_URL,
        'temperature': Config.LLM_TEMPERATURE,
        'max_tokens': Config.LLM_MAX_TOKENS
    }
    
    # 从steps_refined导入需要的函数
    from steps_refined.sub_symptom_generation import (
        generate_sub_symptoms, generate_refined_interventions
    )
    
    for idx, symptom_name in enumerate(symptoms, 1):
        logger.info(f"[{group_name}] 处理 {idx}/{len(symptoms)}: {symptom_name}")
        
        # 获取粗症状数据
        parent_data = None
        for parent in parent_symptoms_data:
            if parent.get('symptom') == symptom_name:
                parent_data = parent
                break
        
        if not parent_data:
            logger.warning(f"未找到粗症状: {symptom_name}")
            continue
        
        # 生成子症状（生成更多）
        possible_causes = parent_data.get('possible_causes', [])
        sub_symptoms = generate_sub_symptoms(symptom_name, possible_causes, config)
        
        if not sub_symptoms:
            continue
        
        # 过滤重复
        unique_subs = []
        for sub_data in sub_symptoms:
            sub_name = sub_data.get('sub_symptom', '')
            if not is_duplicate(sub_name, existing_samples):
                unique_subs.append(sub_data)
                existing_samples.add(sub_name)  # 添加到集合避免同组内重复
        
        logger.info(f"[{group_name}] {symptom_name}: 生成了 {len(unique_subs)} 个不重复子症状")
        
        # 为每个不重复的子症状生成细化干预
        for sub_data in unique_subs:
            refined = generate_refined_interventions(sub_data, parent_data, config)
            if refined:
                new_samples.append(refined)
    
    return new_samples


def generate_in_parallel(group_mapping: Dict[str, List[str]], 
                         api_keys: List[str],
                         parent_symptoms_data: List[Dict],
                         existing_samples: set,
                         output_file: str) -> int:
    """并行处理各组"""
    
    # 准备参数
    futures = []
    with ProcessPoolExecutor(max_workers=len(group_mapping)) as executor:
        for i, (group_name, symptoms) in enumerate(group_mapping.items()):
            api_key = api_keys[i % len(api_keys)]
            future = executor.submit(
                process_group_worker, 
                group_name, 
                symptoms, 
                api_key,
                existing_samples.copy(),  # 传递副本
                parent_symptoms_data
            )
            futures.append((group_name, future))
        
        # 收集结果
        all_new_samples = []
        for group_name, future in futures:
            try:
                result = future.result(timeout=600)  # 10分钟超时
                all_new_samples.extend(result)
                logger.info(f"✓ {group_name} 完成，生成 {len(result)} 个新样本")
            except Exception as e:
                logger.error(f"✗ {group_name} 处理失败: {e}")
    
    # 追加到文件
    if all_new_samples:
        append_samples_to_file(all_new_samples, output_file, parent_symptoms_data)
    
    return len(all_new_samples)


def append_samples_to_file(new_samples: List[Dict], output_file: str, all_parent_symptoms: List[Dict]):
    """追加新样本到现有文件"""
    
    # 读取现有数据
    if Path(output_file).exists():
        with open(output_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = {
            "total": 0,
            "refined_samples": [],
            "generated_at": None
        }
    
    # 最终去重检查
    existing_sub_symptoms = {s['sub_symptom'] for s in data['refined_samples']}
    
    unique_new = []
    for sample in new_samples:
        sub_symptom = sample.get('sub_symptom', '')
        if sub_symptom and sub_symptom not in existing_sub_symptoms:
            unique_new.append(sample)
    
    # 追加
    data['refined_samples'].extend(unique_new)
    data['total'] = len(data['refined_samples'])
    
    # 保存
    from utils import save_json_file
    save_json_file(data, output_file)
    
    logger.info(f"\n追加 {len(unique_new)} 个新样本")
    logger.info(f"总计: {data['total']} 个样本")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="并行细化数据生成")
    parser.add_argument("--input", "-i",
                       default=f"{Config.DATA_DIR}/step4_quality_checked.json",
                       help="输入的粗症状文件")
    parser.add_argument("--output", "-o",
                       default=f"{Config.DATA_DIR}/refined_symptoms.json",
                       help="输出文件（会追加新数据）")
    parser.add_argument("--target-count", "-c",
                       type=int,
                       default=150,
                       help="目标样本数（默认150）")
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not Path(args.input).exists():
        logger.error(f"输入文件不存在: {args.input}")
        return
    
    # 加载粗症状数据
    from utils import load_json_file
    data = load_json_file(args.input)
    if not data:
        logger.error("无法加载输入文件")
        return
    
    parent_symptoms = data.get('passed_samples', [])
    logger.info(f"加载了 {len(parent_symptoms)} 个粗症状")
    
    # 读取已有样本（去重用）
    existing_samples = load_existing_samples(args.output)
    logger.info(f"已有 {len(existing_samples)} 个子症状")
    
    # 计算需要新增的数量
    target_new = args.target_count - len(existing_samples)
    logger.info(f"需要新增: {target_new} 个样本")
    
    if target_new <= 0:
        logger.info("已达到目标数量")
        return
    
    # 配置API Keys
    api_keys = Config.get_all_api_keys()
    if len(api_keys) < 2:
        logger.error("需要至少2个API Key进行并行处理")
        logger.info("请在 .env 文件中配置:")
        logger.info("  LLM_API_KEY_2=...")
        logger.info("  LLM_API_KEY_3=...")
        logger.info("  LLM_API_KEY_4=...")
        return
    
    logger.info(f"使用 {len(api_keys)} 个API Key")
    
    # 分组策略（15个粗症状分4组）
    # 计算每个症状需要新增的子症状数
    avg_new_per_parent = max(4, target_new // len(parent_symptoms))
    logger.info(f"平均每个粗症状生成: {avg_new_per_parent} 个新子症状")
    
    # 分组
    all_parent_names = [s['symptom'] for s in parent_symptoms]
    
    group_mapping = {
        "组1": all_parent_names[0:4],
        "组2": all_parent_names[4:8],
        "组3": all_parent_names[8:12],
        "组4": all_parent_names[12:15]
    }
    
    logger.info("\n分组策略：")
    for group_name, symptoms in group_mapping.items():
        logger.info(f"  {group_name}: {symptoms}")
    
    # 并行生成
    new_count = generate_in_parallel(
        group_mapping,
        api_keys,
        parent_symptoms,
        existing_samples,
        args.output
    )
    
    logger.info(f"\n✅ 完成！新增 {new_count} 个样本")
    logger.info(f"输出文件: {args.output}")


if __name__ == "__main__":
    main()

