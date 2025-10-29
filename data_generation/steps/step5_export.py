"""
Step 5: 导出数据（JSONL、CSV、SQL）
"""
import json
import csv
import logging
from typing import List, Dict, Any
from pathlib import Path
from config import Config
from utils import load_json_file, save_json_file

logger = logging.getLogger(__name__)


def export_to_jsonl(samples: List[Dict], output_file: str):
    """导出为 JSONL 格式"""
    with open(output_file, 'w', encoding='utf-8') as f:
        for sample in samples:
            f.write(json.dumps(sample, ensure_ascii=False) + '\n')
    logger.info(f"已导出 JSONL: {output_file}")


def export_to_csv(samples: List[Dict], output_file: str):
    """导出为 CSV 格式（扁平化）"""
    if not samples:
        logger.warning("没有数据可导出")
        return
    
    # 获取所有字段
    fields = []
    for sample in samples[:1]:  # 从第一个样本提取字段
        flatten_sample(sample, fields, prefix="")
    
    # 去重并排序
    fields = sorted(list(set(fields)))
    
    # 写入 CSV
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        
        for sample in samples:
            row = {}
            flatten_sample(sample, [], prefix="", target=row)
            writer.writerow(row)
    
    logger.info(f"已导出 CSV: {output_file}")


def flatten_sample(obj: Any, fields: List[str], prefix: str, target: Dict = None):
    """扁平化嵌套字典"""
    if target is None:
        target = {}
    
    for key, value in obj.items():
        full_key = f"{prefix}_{key}" if prefix else key
        
        if isinstance(value, dict):
            flatten_sample(value, fields, full_key, target)
        elif isinstance(value, list):
            for idx, item in enumerate(value):
                if isinstance(item, dict):
                    flatten_sample(item, fields, f"{full_key}_{idx}", target)
                else:
                    flat_key = f"{full_key}_{idx}"
                    target[flat_key] = item
                    if flat_key not in fields:
                        fields.append(flat_key)
        else:
            target[full_key] = value
            if full_key not in fields:
                fields.append(full_key)
    
    return target


def export_to_sql(samples: List[Dict], output_file: str, table_name: str = "health_recommendations"):
    """导出为 SQL INSERT 语句"""
    sql_lines = [f"-- 健康推荐数据表\n"]
    sql_lines.append(f"CREATE TABLE IF NOT EXISTS {table_name} (\n")
    sql_lines.append("  id VARCHAR(50) PRIMARY KEY,\n")
    sql_lines.append("  symptom TEXT,\n")
    sql_lines.append("  possible_causes TEXT,\n")
    sql_lines.append("  p3_framework JSON,\n")
    sql_lines.append("  proceed_framework JSON,\n")
    sql_lines.append("  recommended_interventions JSON,\n")
    sql_lines.append("  evaluation_metrics TEXT,\n")
    sql_lines.append("  quality_score FLOAT,\n")
    sql_lines.append("  theoretical_correspondence TEXT,\n")
    sql_lines.append("  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n")
    sql_lines.append(");\n\n")
    
    for sample in samples:
        sample_json = json.dumps(sample, ensure_ascii=False).replace("'", "''")
        insert = f"""INSERT INTO {table_name} (id, symptom, possible_causes, p3_framework, proceed_framework, recommended_interventions, evaluation_metrics, quality_score, theoretical_correspondence)
VALUES ('{sample['id']}', '{sample['symptom']}', '{json.dumps(sample.get('possible_causes', []), ensure_ascii=False).replace("'", "''")}', 
        '{json.dumps(sample.get('p3_framework', {}), ensure_ascii=False).replace("'", "''")}', 
        '{json.dumps(sample.get('proceed_framework', {}), ensure_ascii=False).replace("'", "''")}', 
        '{json.dumps(sample.get('recommended_interventions', []), ensure_ascii=False).replace("'", "''")}', 
        '{json.dumps(sample.get('evaluation_metrics', []), ensure_ascii=False).replace("'", "''")}',
        {sample.get('quality_score', 0)}, 
        '{sample.get('theoretical_correspondence', '').replace("'", "''")}');\n"""
        sql_lines.append(insert)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.writelines(sql_lines)
    
    logger.info(f"已导出 SQL: {output_file}")


def run_step5(input_file: str, output_dir: str = None):
    """运行 Step 5：导出"""
    logger.info("="*60)
    logger.info("开始执行 Step 5: 数据导出")
    logger.info("="*60)
    
    data = load_json_file(input_file)
    if not data:
        return None
    
    samples = data.get('passed_samples', [])
    logger.info(f"准备导出 {len(samples)} 个通过质量检查的样本")
    
    if output_dir is None:
        output_dir = Config.EXPORTS_DIR
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 导出为不同格式
    export_files = []
    
    # JSONL
    jsonl_file = f"{output_dir}/health_recommendations.jsonl"
    export_to_jsonl(samples, jsonl_file)
    export_files.append(jsonl_file)
    
    # CSV
    csv_file = f"{output_dir}/health_recommendations.csv"
    export_to_csv(samples, csv_file)
    export_files.append(csv_file)
    
    # SQL
    sql_file = f"{output_dir}/health_recommendations.sql"
    export_to_sql(samples, sql_file)
    export_files.append(sql_file)
    
    logger.info(f"✓ Step 5 完成！已导出 {len(samples)} 个样本")
    logger.info(f"导出文件: {', '.join(export_files)}")
    
    return export_files


if __name__ == "__main__":
    from config import Config
    Config.ensure_dirs()
    run_step5(f"{Config.DATA_DIR}/step4_quality_checked.json")

