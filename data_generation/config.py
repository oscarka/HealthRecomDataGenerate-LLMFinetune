"""
配置管理模块
"""
import os
from typing import Dict, Any, List

class Config:
    """系统配置类"""
    
    # LLM API 配置
    # DeepSeek API 配置（默认）
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4000"))
    
    # 多API Key配置（并行处理用）
    LLM_API_KEY_2 = os.getenv("LLM_API_KEY_2", "")
    LLM_API_KEY_3 = os.getenv("LLM_API_KEY_3", "")
    LLM_API_KEY_4 = os.getenv("LLM_API_KEY_4", "")
    
    @classmethod
    def get_all_api_keys(cls) -> List[str]:
        """获取所有API Keys"""
        keys = [cls.LLM_API_KEY]
        if cls.LLM_API_KEY_2:
            keys.append(cls.LLM_API_KEY_2)
        if cls.LLM_API_KEY_3:
            keys.append(cls.LLM_API_KEY_3)
        if cls.LLM_API_KEY_4:
            keys.append(cls.LLM_API_KEY_4)
        return keys
    
    # 数据质量阈值
    QUALITY_THRESHOLD = float(os.getenv("QUALITY_THRESHOLD", "0.8"))
    PREMIUM_THRESHOLD = float(os.getenv("PREMIUM_THRESHOLD", "0.9"))
    
    # 文件路径配置
    DATA_DIR = "data"
    PROMPTS_DIR = "prompts"
    EXPORTS_DIR = "exports"
    LOGS_DIR = "logs"
    
    # 重试配置
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY = int(os.getenv("RETRY_DELAY", "1"))
    
    # 并发配置
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", "5"))
    
    # 前端配置
    FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "5000"))
    
    @classmethod
    def ensure_dirs(cls):
        """确保必要的目录存在"""
        import os
        for dir_path in [cls.DATA_DIR, cls.PROMPTS_DIR, cls.EXPORTS_DIR, cls.LOGS_DIR]:
            os.makedirs(dir_path, exist_ok=True)
    
    @classmethod
    def get_llm_config(cls) -> Dict[str, Any]:
        """获取 LLM 配置"""
        return {
            "api_key": cls.LLM_API_KEY,
            "model": cls.LLM_MODEL,
            "base_url": cls.LLM_BASE_URL,
            "temperature": cls.LLM_TEMPERATURE,
            "max_tokens": cls.LLM_MAX_TOKENS,
        }

