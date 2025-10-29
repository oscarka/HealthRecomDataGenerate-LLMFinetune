"""
简易前端应用
使用 Flask 提供 Web 界面查看流水线状态和进度
"""
import json
import logging
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from typing import Dict, Any
import os

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from config import Config

app = Flask(__name__)
CORS(app)

logger = logging.getLogger(__name__)


class PipelineState:
    """流水线状态管理"""
    def __init__(self):
        self.status_file = f"{Config.DATA_DIR}/pipeline_status.json"
        self.default_status = {
            "current_step": 0,
            "total_steps": 5,
            "status": "idle",
            "progress": {},
            "errors": [],
            "statistics": {
                "total_samples": 0,
                "passed_samples": 0,
                "failed_samples": 0,
                "premium_samples": 0,
                "avg_quality_score": 0
            }
        }
    
    def load(self) -> Dict[str, Any]:
        """加载状态"""
        if Path(self.status_file).exists():
            try:
                with open(self.status_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return self.default_status.copy()
    
    def save(self, status: Dict[str, Any]):
        """保存状态"""
        Path(self.status_file).parent.mkdir(parents=True, exist_ok=True)
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)


pipeline_state = PipelineState()


def update_statistics():
    """更新统计数据"""
    try:
        # 尝试从最新步骤加载数据
        check_file = f"{Config.DATA_DIR}/step4_quality_checked.json"
        if Path(check_file).exists():
            with open(check_file, 'r') as f:
                data = json.load(f)
                stats = data.get('statistics', {})
                return stats
        
        # 尝试从 Step 2/3 数据读取（处理中）
        step3_file = f"{Config.DATA_DIR}/step3_interventions.json"
        if Path(step3_file).exists():
            with open(step3_file, 'r') as f:
                data = json.load(f)
                stats = {
                    "total_samples": data.get('total', 0),
                    "passed_samples": data.get('completed', 0),
                    "failed_samples": data.get('failed', 0),
                    "premium_samples": 0,
                    "avg_quality_score": 0
                }
                return stats
        
        # 尝试从 Step 2 数据读取
        step2_file = f"{Config.DATA_DIR}/step2_theory_framework.json"
        if Path(step2_file).exists():
            with open(step2_file, 'r') as f:
                data = json.load(f)
                stats = {
                    "total_samples": data.get('total', 0),
                    "passed_samples": data.get('completed', 0),
                    "failed_samples": data.get('failed', 0),
                    "premium_samples": 0,
                    "avg_quality_score": 0
                }
                return stats
        
        # 尝试从 Step 1 数据读取
        step1_file = f"{Config.DATA_DIR}/step1_standardized_symptoms.json"
        if Path(step1_file).exists():
            with open(step1_file, 'r') as f:
                data = json.load(f)
                stats = {
                    "total_samples": data.get('total', 0),
                    "passed_samples": 0,
                    "failed_samples": 0,
                    "premium_samples": 0,
                    "avg_quality_score": 0
                }
                return stats
    except Exception as e:
        logger.error(f"更新统计数据失败: {e}")
    
    return {}


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """获取流水线状态"""
    status = pipeline_state.load()
    
    # 检测实际运行状态
    import os
    processes = os.popen("ps aux | grep 'python.*main_pipeline.py' | grep -v grep").read()
    
    # 尝试从最新数据文件读取进度
    current_step = 0
    if Path("exports/health_recommendations.jsonl").exists():
        current_step = 5
        status['status'] = 'completed'
    elif Path(f"{Config.DATA_DIR}/step4_quality_checked.json").exists():
        current_step = 4
        if not processes:
            status['status'] = 'completed' if current_step == 5 else 'running'
    elif Path(f"{Config.DATA_DIR}/step3_interventions.json").exists():
        current_step = 3
    elif Path(f"{Config.DATA_DIR}/step2/step2_theory_framework.json").exists() or Path(f"{Config.DATA_DIR}/step2_theory_framework.json").exists():
        current_step = 2
    elif Path(f"{Config.DATA_DIR}/step1_standardized_symptoms.json").exists():
        current_step = 1
    
    if processes:
        status['status'] = 'running'
        status['current_step'] = current_step
    
    status['current_step'] = current_step
    
    # 尝试更新统计数据
    stats = update_statistics()
    status['statistics'] = stats
    
    return jsonify(status)


@app.route('/api/start', methods=['POST'])
def start_pipeline():
    """启动流水线"""
    data = request.get_json() or {}
    symptom_file = data.get('symptom_file', 'data/symptoms.txt')
    
    status = {
        "current_step": 0,
        "total_steps": 5,
        "status": "running",
        "progress": {},
        "errors": [],
        "message": f"从文件 {symptom_file} 开始处理"
    }
    
    pipeline_state.save(status)
    
    # 在后台启动流水线（实际应用中应使用 Celery 等任务队列）
    # 这里仅返回状态更新
    return jsonify({"status": "accepted", "message": "流水线已启动"})


@app.route('/api/progress')
def get_progress():
    """获取进度详情"""
    status = pipeline_state.load()
    
    progress_details = []
    for step_num in range(1, 6):
        step_key = f"step_{step_num}"
        step_status = status.get('progress', {}).get(step_key, {})
        
        progress_details.append({
            "step": step_num,
            "name": get_step_name(step_num),
            "status": step_status.get("status", "pending"),
            "message": step_status.get("message", "")
        })
    
    return jsonify({"progress": progress_details})


def get_step_name(step: int) -> str:
    """获取步骤名称"""
    names = {
        1: "症状标准化",
        2: "理论框架生成",
        3: "干预生成",
        4: "质量检查",
        5: "数据导出"
    }
    return names.get(step, f"Step {step}")


@app.route('/api/logs')
def get_logs():
    """获取日志"""
    log_file = f"{Config.LOGS_DIR}/pipeline.log"
    if Path(log_file).exists():
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return jsonify({"logs": lines[-100:]})  # 返回最后100行
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    return jsonify({"logs": []})


@app.route('/api/samples')
def get_samples():
    """获取样本数据"""
    try:
        # 返回通过质量检查的样本
        check_file = f"{Config.DATA_DIR}/step4_quality_checked.json"
        if Path(check_file).exists():
            with open(check_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                samples = data.get('passed_samples', [])
                
                # 只返回前100个用于展示
                limit = request.args.get('limit', 100, type=int)
                return jsonify({
                    "total": len(samples),
                    "samples": samples[:limit]
                })
        
        return jsonify({"total": 0, "samples": []})
    except Exception as e:
        logger.error(f"获取样本失败: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/export')
def get_export_info():
    """获取导出信息"""
    exports = []
    export_dir = Path(Config.EXPORTS_DIR)
    
    if export_dir.exists():
        for file in export_dir.glob("*.jsonl"):
            size = file.stat().st_size
            exports.append({
                "name": file.name,
                "path": str(file),
                "size": size,
                "format": "jsonl"
            })
        
        for file in export_dir.glob("*.csv"):
            size = file.stat().st_size
            exports.append({
                "name": file.name,
                "path": str(file),
                "size": size,
                "format": "csv"
            })
        
        for file in export_dir.glob("*.sql"):
            size = file.stat().st_size
            exports.append({
                "name": file.name,
                "path": str(file),
                "size": size,
                "format": "sql"
            })
    
    return jsonify({"exports": exports})


if __name__ == "__main__":
    Config.ensure_dirs()
    app.run(host="0.0.0.0", port=Config.FRONTEND_PORT, debug=True)

