"""
细化数据生成运行脚本（方案B验证）
"""
import logging
import sys
from pathlib import Path

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from config import Config
from steps_refined.sub_symptom_generation import run_refined_generation

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{Config.LOGS_DIR}/refined_generation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="细化数据生成（方案B验证）")
    parser.add_argument("--input", "-i", 
                       default=f"{Config.DATA_DIR}/step4_quality_checked.json",
                       help="输入的粗症状文件")
    parser.add_argument("--output", "-o",
                       default=f"{Config.DATA_DIR}/refined_symptoms.json",
                       help="输出文件路径")
    parser.add_argument("--target-symptoms", "-t",
                       nargs="+",
                       default=["食欲不振", "疲劳"],
                       help="目标粗症状列表（快速验证用）")
    parser.add_argument("--all", "-a",
                       action="store_true",
                       help="处理所有粗症状（不指定目标）")
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not Path(args.input).exists():
        logger.error(f"输入文件不存在: {args.input}")
        logger.info("提示: 请先运行主流水线生成粗症状数据")
        return
    
    # 确定目标症状
    target_symptoms = None if args.all else args.target_symptoms
    
    # 运行细化生成
    result = run_refined_generation(
        input_file=args.input,
        output_file=args.output,
        target_symptoms=target_symptoms
    )
    
    if result:
        logger.info("\n✅ 细化数据生成完成！")
        logger.info(f"输出文件: {result}")
        sys.exit(0)
    else:
        logger.error("\n❌ 细化数据生成失败")
        sys.exit(1)


if __name__ == "__main__":
    main()

