"""
细化数据分析工具
对比粗数据和细化数据的差异，验证个性化程度
"""
import json
from pathlib import Path
from typing import List, Dict, Any
import statistics


def load_data(coarse_file: str, refined_file: str):
    """加载粗数据和细化数据"""
    with open(coarse_file, 'r', encoding='utf-8') as f:
        coarse_data = json.load(f)
    
    with open(refined_file, 'r', encoding='utf-8') as f:
        refined_data = json.load(f)
    
    return coarse_data, refined_data


def analyze_dataset_stats(coarse_data: Dict, refined_data: Dict):
    """分析数据集统计"""
    print("\n" + "="*80)
    print("📊 数据集统计对比")
    print("="*80)
    
    coarse_samples = coarse_data.get('passed_samples', [])
    refined_samples = refined_data.get('refined_samples', [])
    
    print(f"\n粗数据样本数: {len(coarse_samples)}")
    print(f"细化数据样本数: {len(refined_samples)}")
    
    # 质量分数对比
    coarse_scores = [s.get('quality_score', 0) for s in coarse_samples if 'quality_score' in s]
    refined_scores = [s.get('quality_score', 0) for s in refined_samples if 'quality_score' in s]
    
    if coarse_scores:
        print(f"\n粗数据质量分数: 平均={statistics.mean(coarse_scores):.3f}, "
              f"最低={min(coarse_scores):.3f}, 最高={max(coarse_scores):.3f}")
    if refined_scores:
        print(f"细化数据质量分数: 平均={statistics.mean(refined_scores):.3f}, "
              f"最低={min(refined_scores):.3f}, 最高={max(refined_scores):.3f}")


def analyze_personalization(refined_data: Dict):
    """分析个性化程度"""
    print("\n" + "="*80)
    print("🎯 个性化程度分析")
    print("="*80)
    
    refined_samples = refined_data.get('refined_samples', [])
    
    if not refined_samples:
        print("没有细化数据")
        return
    
    # 统计每个粗症状生成的子症状数量
    parent_to_subs = {}
    for sample in refined_samples:
        parent = sample.get('parent_symptom', '')
        if parent not in parent_to_subs:
            parent_to_subs[parent] = []
        parent_to_subs[parent].append(sample.get('sub_symptom', ''))
    
    print(f"\n每个粗症状的平均细化数量: {len(refined_samples) / len(parent_to_subs):.1f}")
    
    print("\n粗症状及其细化子症状：")
    for parent, subs in parent_to_subs.items():
        print(f"\n  📋 粗症状: {parent}")
        for idx, sub in enumerate(subs, 1):
            print(f"     {idx}. {sub}")


def analyze_intervention_specificity(coarse_data: Dict, refined_data: Dict):
    """分析干预方案的针对性"""
    print("\n" + "="*80)
    print("🔬 干预方案针对性对比")
    print("="*80)
    
    coarse_samples = coarse_data.get('passed_samples', [])
    refined_samples = refined_data.get('refined_samples', [])
    
    # 对比随机样本
    if not coarse_samples or not refined_samples:
        print("数据不足")
        return
    
    print("\n抽选一个粗症状的干预 VS 其细化干预的对比：")
    
    # 找第一个粗症状
    coarse_sample = coarse_samples[0]
    coarse_symptom = coarse_sample.get('symptom', '')
    
    # 找对应的细化样本
    refined_samples_for_parent = [
        s for s in refined_samples 
        if s.get('parent_symptom') == coarse_symptom
    ]
    
    if not refined_samples_for_parent:
        print(f"没有找到'{coarse_symptom}'的细化样本")
        return
    
    print(f"\n粗症状: {coarse_symptom}")
    print("\n  🏥 粗症状的干预方案：")
    coarse_interventions = coarse_sample.get('recommended_interventions', [])
    for inter_type_data in coarse_interventions[:2]:  # 只显示前2种
        inter_type = inter_type_data.get('type', '')
        actions = inter_type_data.get('actions', [])
        first_action = actions[0] if actions else {}
        
        if isinstance(first_action, dict):
            action_text = first_action.get('action', first_action.get('details', ''))
        else:
            action_text = str(first_action)
        
        print(f"    - {inter_type}: {action_text[:80]}...")
    
    print(f"\n  🎯 细化症状的干预方案（抽选1个细化样本）：")
    refined_sample = refined_samples_for_parent[0]
    refined_interventions = refined_sample.get('recommended_interventions', [])
    for inter_type_data in refined_interventions[:2]:
        inter_type = inter_type_data.get('type', '')
        actions = inter_type_data.get('actions', [])
        first_action = actions[0] if actions else {}
        
        if isinstance(first_action, dict):
            action_text = first_action.get('action', first_action.get('details', ''))
        else:
            action_text = str(first_action)
        
        print(f"    - {inter_type}: {action_text[:80]}...")
    
    # 长度对比
    coarse_text = json.dumps(coarse_interventions, ensure_ascii=False)
    refined_text = json.dumps(refined_interventions, ensure_ascii=False)
    print(f"\n  📏 文本长度对比:")
    print(f"      粗症状干预: {len(coarse_text)} 字符")
    print(f"      细化症状干预: {len(refined_text)} 字符")
    print(f"      细化程度: {(len(refined_text) / len(coarse_text) - 1) * 100:.1f}%")


def analyze_theory_consistency(refined_data: Dict):
    """分析理论一致性"""
    print("\n" + "="*80)
    print("🧠 理论一致性检查")
    print("="*80)
    
    refined_samples = refined_data.get('refined_samples', [])
    
    if not refined_samples:
        print("没有细化数据")
        return
    
    # 检查是否都有理论框架
    has_p3 = sum(1 for s in refined_samples if s.get('p3_framework'))
    has_proceed = sum(1 for s in refined_samples if s.get('proceed_framework'))
    has_correspondence = sum(1 for s in refined_samples if s.get('theoretical_correspondence'))
    
    print(f"\n理论框架完整性:")
    print(f"  P3框架: {has_p3}/{len(refined_samples)} ({has_p3/len(refined_samples)*100:.1f}%)")
    print(f"  PROCEED框架: {has_proceed}/{len(refined_samples)} ({has_proceed/len(refined_samples)*100:.1f}%)")
    print(f"  理论对应说明: {has_correspondence}/{len(refined_samples)} ({has_correspondence/len(refined_samples)*100:.1f}%)")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="细化数据分析")
    parser.add_argument("--coarse", "-c",
                       default="data/step4_quality_checked.json",
                       help="粗数据文件")
    parser.add_argument("--refined", "-r",
                       default="data/refined_symptoms.json",
                       help="细化数据文件")
    
    args = parser.parse_args()
    
    # 检查文件
    if not Path(args.coarse).exists():
        print(f"错误: 粗数据文件不存在: {args.coarse}")
        return
    if not Path(args.refined).exists():
        print(f"错误: 细化数据文件不存在: {args.refined}")
        print("提示: 请先运行 python refined_generation_runner.py")
        return
    
    # 加载数据
    coarse_data, refined_data = load_data(args.coarse, args.refined)
    
    # 分析
    analyze_dataset_stats(coarse_data, refined_data)
    analyze_personalization(refined_data)
    analyze_intervention_specificity(coarse_data, refined_data)
    analyze_theory_consistency(refined_data)
    
    print("\n" + "="*80)
    print("✅ 分析完成")
    print("="*80)


if __name__ == "__main__":
    main()

