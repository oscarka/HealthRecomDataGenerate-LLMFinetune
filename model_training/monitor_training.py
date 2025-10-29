#!/usr/bin/env python3
"""
实时监控训练进度 - 显示每步的 loss 和 learning_rate
"""
import json
import time
import os
from pathlib import Path


def load_latest_trainer_state(log_dir="health_advisor_model_qwen3_4b"):
    """加载最新的 trainer_state.json"""
    checkpoints = sorted(Path(log_dir).glob("checkpoint-*"))
    if not checkpoints:
        return None
    
    latest_checkpoint = checkpoints[-1]
    state_file = latest_checkpoint / "trainer_state.json"
    
    if not state_file.exists():
        return None
    
    with open(state_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def display_progress(state):
    """显示训练进度"""
    if not state:
        print("❌ 未找到训练状态文件")
        return
    
    log_history = state.get("log_history", [])
    global_step = state.get("global_step", 0)
    max_steps = state.get("max_steps", 200)
    
    print("\n" + "="*80)
    print("📊 训练进度监控")
    print("="*80)
    print(f"当前步数: {global_step} / {max_steps}")
    print(f"进度: {global_step/max_steps*100:.1f}%")
    
    if log_history:
        # 显示最近几个步骤
        recent = log_history[-5:]
        print("\n最近5步的训练情况:")
        print("-"*80)
        for entry in recent:
            step = entry.get("step", 0)
            loss = entry.get("loss", 0)
            lr = entry.get("learning_rate", 0)
            grad_norm = entry.get("grad_norm", 0)
            epoch = entry.get("epoch", 0)
            
            print(f"Step {step:3d} | Loss: {loss:.4f} | LR: {lr:.6f} | "
                  f"GradNorm: {grad_norm:.4f} | Epoch: {epoch:.2f}")
        
        # 显示loss趋势
        if len(recent) >= 2:
            first_loss = recent[0]["loss"]
            last_loss = recent[-1]["loss"]
            trend = "📉 下降" if last_loss < first_loss else "📈 上升"
            print(f"\nLoss 趋势: {trend} ({first_loss:.4f} → {last_loss:.4f})")
    
    print("="*80)


def monitor_loop(log_dir="health_advisor_model_qwen3_4b", interval=5):
    """循环监控训练进度"""
    last_step = 0
    
    print("🔍 开始监控训练进度...")
    print("按 Ctrl+C 退出监控")
    print("="*80)
    
    try:
        while True:
            state = load_latest_trainer_state(log_dir)
            
            if state:
                current_step = state.get("global_step", 0)
                
                # 如果有更新，显示进度
                if current_step > last_step:
                    display_progress(state)
                    last_step = current_step
                
                # 如果训练已完成
                if current_step >= state.get("max_steps", 200):
                    print("\n✅ 训练已完成！")
                    break
            else:
                print("⏳ 等待训练开始...")
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print("\n\n👋 监控已停止")
    except Exception as e:
        print(f"\n❌ 错误: {e}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="监控训练进度")
    parser.add_argument("--dir", "-d",
                       default="health_advisor_model_qwen3_4b",
                       help="训练输出目录")
    parser.add_argument("--interval", "-i",
                       type=int,
                       default=5,
                       help="刷新间隔（秒）")
    parser.add_argument("--once", "-o",
                       action="store_true",
                       help="只显示一次，不循环监控")
    
    args = parser.parse_args()
    
    if args.once:
        state = load_latest_trainer_state(args.dir)
        display_progress(state)
    else:
        monitor_loop(args.dir, args.interval)


if __name__ == "__main__":
    main()

