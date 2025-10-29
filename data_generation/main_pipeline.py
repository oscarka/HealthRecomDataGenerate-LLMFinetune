"""
主流程控制脚本
串接所有步骤，执行完整数据生成流程
"""
import logging
import sys
from pathlib import Path
from typing import Optional

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from config import Config
from steps.step1_symptom_standardization import run_step1, load_standardized_symptoms
from steps.step2_theory_framework import run_step2
from steps.step3_intervention_generation import run_step3
from steps.step4_quality_check import run_step4
from steps.step5_export import run_step5

logger = logging.getLogger(__name__)


class PipelineStatus:
    """记录流水线状态"""
    def __init__(self):
        self.current_step = 0
        self.total_steps = 5
        self.status = "idle"  # idle, running, completed, failed
        self.progress = {}
        self.errors = []
    
    def update(self, step: int, status: str, message: str = ""):
        """更新状态"""
        self.current_step = step
        self.status = status
        self.progress[f"step_{step}"] = {"status": status, "message": message}
        if status == "failed":
            self.errors.append(f"Step {step}: {message}")
    
    def to_dict(self):
        """转换为字典用于前端展示"""
        return {
            "current_step": self.current_step,
            "total_steps": self.total_steps,
            "status": self.status,
            "progress": self.progress,
            "errors": self.errors
        }


def run_pipeline(symptom_file: str, start_from: int = 1):
    """
    运行完整流水线
    
    参数:
        symptom_file: 症状文件路径
        start_from: 从第几步开始（1-5），用于断点续跑
    """
    Config.ensure_dirs()
    
    status = PipelineStatus()
    status.status = "running"
    
    logger.info("="*80)
    logger.info("健康推荐数据生成流水线启动")
    logger.info(f"症状文件: {symptom_file}")
    logger.info(f"从第 {start_from} 步开始")
    logger.info("="*80)
    
    # Step 1: 症状标准化
    if start_from <= 1:
        logger.info("\n🚀 开始 Step 1: 症状标准化")
        try:
            output = run_step1(symptom_file)
            status.update(1, "completed", f"输出: {output}")
            step1_output = output
        except Exception as e:
            logger.error(f"Step 1 失败: {e}")
            status.update(1, "failed", str(e))
            return status.to_dict()
    else:
        step1_output = f"{Config.DATA_DIR}/step1_standardized_symptoms.json"
        status.update(1, "completed", f"使用已存在: {step1_output}")
    
    # Step 2: 理论框架生成
    if start_from <= 2:
        logger.info("\n🚀 开始 Step 2: 理论框架生成")
        try:
            output = run_step2(step1_output)
            status.update(2, "completed", f"输出: {output}")
            step2_output = output
        except Exception as e:
            logger.error(f"Step 2 失败: {e}")
            status.update(2, "failed", str(e))
            return status.to_dict()
    else:
        step2_output = f"{Config.DATA_DIR}/step2_theory_framework.json"
        status.update(2, "completed", f"使用已存在: {step2_output}")
    
    # Step 3: 干预生成
    if start_from <= 3:
        logger.info("\n🚀 开始 Step 3: 干预生成")
        try:
            output = run_step3(step2_output)
            status.update(3, "completed", f"输出: {output}")
            step3_output = output
        except Exception as e:
            logger.error(f"Step 3 失败: {e}")
            status.update(3, "failed", str(e))
            return status.to_dict()
    else:
        step3_output = f"{Config.DATA_DIR}/step3_interventions.json"
        status.update(3, "completed", f"使用已存在: {step3_output}")
    
    # Step 4: 质量检查
    if start_from <= 4:
        logger.info("\n🚀 开始 Step 4: 质量检查")
        try:
            output = run_step4(step3_output)
            status.update(4, "completed", f"输出: {output}")
            step4_output = output
        except Exception as e:
            logger.error(f"Step 4 失败: {e}")
            status.update(4, "failed", str(e))
            return status.to_dict()
    else:
        step4_output = f"{Config.DATA_DIR}/step4_quality_checked.json"
        status.update(4, "completed", f"使用已存在: {step4_output}")
    
    # Step 5: 导出
    if start_from <= 5:
        logger.info("\n🚀 开始 Step 5: 数据导出")
        try:
            output = run_step5(step4_output)
            status.update(5, "completed", f"输出: {output}")
        except Exception as e:
            logger.error(f"Step 5 失败: {e}")
            status.update(5, "failed", str(e))
            return status.to_dict()
    
    # 完成
    status.status = "completed"
    logger.info("\n" + "="*80)
    logger.info("✅ 流水线执行完成！")
    logger.info("="*80)
    
    return status.to_dict()


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="健康推荐数据生成流水线")
    parser.add_argument("--symptom-file", "-f", default="data/symptoms.txt",
                       help="症状文件路径")
    parser.add_argument("--start-from", "-s", type=int, default=1,
                       help="从第几步开始（1-5）")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="详细日志")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 检查症状文件是否存在
    if not Path(args.symptom_file).exists():
        logger.error(f"症状文件不存在: {args.symptom_file}")
        logger.info("请创建症状文件，或使用示例数据")
        return
    
    # 运行流水线
    result = run_pipeline(args.symptom_file, args.start_from)
    
    if result['status'] == 'completed':
        print(f"\n✅ 流水线完成！共 {result['current_step']} 个步骤")
        sys.exit(0)
    else:
        print(f"\n❌ 流水线失败")
        if result['errors']:
            for error in result['errors']:
                print(f"  - {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()

