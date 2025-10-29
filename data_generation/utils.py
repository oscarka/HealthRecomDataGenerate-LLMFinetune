"""
共享工具函数
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import time
from config import Config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{Config.LOGS_DIR}/pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def load_json_file(file_path: str) -> Any:
    """加载 JSON 文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"文件不存在: {file_path}")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析错误: {e}")
        return None


def save_json_file(data: Any, file_path: str, indent: int = 2) -> bool:
    """保存 JSON 文件"""
    try:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
        return True
    except Exception as e:
        logger.error(f"保存文件失败: {e}")
        return False


def load_prompt(template_name: str) -> str:
    """加载 Prompt 模板"""
    prompt_path = Path(Config.PROMPTS_DIR) / f"{template_name}.txt"
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        logger.warning(f"Prompt 模板不存在: {prompt_path}，返回空字符串")
        return ""


def format_prompt(template: str, **kwargs) -> str:
    """格式化 Prompt 模板"""
    try:
        return template.format(**kwargs)
    except KeyError as e:
        logger.error(f"模板格式化失败，缺少变量: {e}")
        return template


def call_llm_api(prompt: str, config: Dict[str, Any]) -> Optional[str]:
    """
    调用 LLM API（支持 OpenAI 和 DeepSeek）
    """
    logger.info(f"调用 LLM API，模型: {config['model']}, 端点: {config['base_url']}")
    
    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=config['api_key'],
            base_url=config['base_url']
        )
        
        response = client.chat.completions.create(
            model=config['model'],
            messages=[{"role": "user", "content": prompt}],
            temperature=config['temperature'],
            max_tokens=config['max_tokens']
        )
        
        return response.choices[0].message.content
        
    except ImportError:
        logger.error("未安装 openai 包，请运行: pip install openai")
        return None
    except Exception as e:
        logger.error(f"LLM API 调用失败: {e}")
        logger.debug(f"错误详情: {type(e).__name__}: {str(e)}")
        return None


def parse_json_response(response: str) -> Optional[Dict[str, Any]]:
    """解析 LLM 返回的 JSON"""
    try:
        # 尝试提取 JSON 部分（如果响应中有额外文字）
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            json_str = response[start:end].strip()
        elif response.strip().startswith("{"):
            json_str = response.strip()
        else:
            # 尝试找到第一个 { 和最后一个 }
            start = response.find("{")
            end = response.rfind("}")
            if start >= 0 and end > start:
                json_str = response[start:end+1]
            else:
                raise ValueError("无法找到有效的 JSON")
        
        # 尝试解析
        result = json.loads(json_str)
        return result
        
    except json.JSONDecodeError as e:
        # 如果是截断的 JSON，尝试修复
        logger.warning(f"JSON 解析失败，尝试修复截断问题: {e}")
        
        try:
            # 尝试找到最后一个完整的 JSON 对象
            if "```json" in response:
                start = response.find("```json") + 7
                # 找到第一个完整的 {}
                brace_count = 0
                for i in range(start, len(response)):
                    if response[i] == '{':
                        brace_count += 1
                    elif response[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            json_str = response[start:i+1]
                            return json.loads(json_str)
        except Exception as e2:
            logger.error(f"修复 JSON 失败: {e2}")
        
        logger.error(f"解析 JSON 失败: {e}")
        logger.debug(f"响应内容（前500字符）:\n{response[:500]}")
        return None
    except Exception as e:
        logger.error(f"解析 JSON 失败: {e}\n响应内容: {response[:200]}")
        return None


def calculate_quality_score(sample: Dict[str, Any]) -> float:
    """
    计算样本质量分数
    基于 5 个维度：结构完整性、干预合理性、理论一致性、评估可量化性、内容合规性
    """
    score = 1.0
    
    # 1. 结构完整性 (20%)
    required_fields = [
        "symptom", "possible_causes", "p3_framework", 
        "proceed_framework", "recommended_interventions", "evaluation_metrics"
    ]
    missing_fields = [f for f in required_fields if f not in sample or not sample[f]]
    if missing_fields:
        score -= 0.2
        logger.debug(f"结构不完整，缺失字段: {missing_fields}")
    
    # 2. 干预合理性 (25%)
    interventions = sample.get("recommended_interventions", [])
    if len(interventions) < 3:
        score -= 0.25
    else:
        for inter in interventions:
            if not isinstance(inter, dict) or "actions" not in inter:
                score -= 0.25 / len(interventions)
            elif len(inter.get("actions", [])) < 2:
                score -= 0.25 / len(interventions)
    
    # 3. 理论一致性 (25%)
    if "p3_framework" not in sample or "proceed_framework" not in sample:
        score -= 0.25
    else:
        p3 = sample["p3_framework"]
        if not isinstance(p3, dict) or any(f not in p3 for f in ["predisposing_factors", "enabling_factors", "reinforcing_factors"]):
            score -= 0.25
    
    # 4. 评估可量化性 (20%)
    metrics = sample.get("evaluation_metrics", [])
    if len(metrics) < 3:
        score -= 0.2
        logger.debug(f"评估指标不足，当前: {len(metrics)}")
    
    # 5. 内容合规性 (10%) - 简单的关键词检查
    forbidden_keywords = ["诊断", "疾病", "治疗", "药物", "中医", "经络", "针灸"]
    sample_str = json.dumps(sample, ensure_ascii=False).lower()
    for keyword in forbidden_keywords:
        if keyword.lower() in sample_str:
            logger.warning(f"内容违规，包含关键词: {keyword}")
            score -= 0.1
            break
    
    return max(0.0, min(1.0, score))


def save_progress(step: str, data: Any, filename: str = None):
    """保存进度数据"""
    if filename is None:
        timestamp = int(time.time())
        filename = f"{step}_output_{timestamp}.json"
    
    file_path = Path(Config.DATA_DIR) / step / filename
    save_json_file(data, str(file_path))
    logger.info(f"已保存进度: {file_path}")


def load_progress(step: str, filename: str) -> Any:
    """加载进度数据"""
    file_path = Path(Config.DATA_DIR) / step / filename
    return load_json_file(str(file_path))


def get_llm_config() -> Dict[str, Any]:
    """获取 LLM 配置（从 Config 类）"""
    return Config.get_llm_config()

