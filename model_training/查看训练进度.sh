#!/bin/bash
# 查看训练进度
cd /Users/cc/HealthRecommendationDataGenerate

echo "📊 训练进度监控"
echo "================"
echo ""

# 方式1: 查看最新的checkpoint状态
if [ -d "health_advisor_model_qwen3_4b" ]; then
    echo "📁 最新的Checkpoint状态:"
    python monitor_training.py --once
    echo ""
    echo "================"
    echo ""
    echo "💡 提示:"
    echo "  - 实时监控训练: python monitor_training.py"
    echo "  - 查看TensorBoard: tensorboard --logdir=health_advisor_model_qwen3_4b/logs"
fi

# 方式2: 如果训练日志存在
if [ -f "training.log" ]; then
    echo "📄 最后50行训练日志:"
    tail -50 training.log
fi

echo ""
echo "================"
echo "刷新请运行: bash 查看训练进度.sh"


