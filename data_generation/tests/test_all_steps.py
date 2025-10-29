"""
测试所有步骤的脚本
可以单独测试每个步骤，验证功能是否正常
"""
import sys
import os
import logging
from pathlib import Path

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import Config
from utils import call_llm_api, parse_json_response, calculate_quality_score, get_llm_config
from steps.step1_symptom_standardization import load_symptoms_from_file, standardize_symptoms
from steps.step2_theory_framework import build_step2_prompt, generate_theory_framework
from steps.step3_intervention_generation import build_step3_prompt, generate_interventions

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_step1():
    """测试 Step 1: 症状标准化"""
    print("\n" + "="*60)
    print("测试 Step 1: 症状标准化")
    print("="*60)
    
    symptoms_file = "data/symptoms.txt"
    if not Path(symptoms_file).exists():
        print(f"❌ 症状文件不存在: {symptoms_file}")
        print("请先创建症状文件")
        return False
    
    symptoms_raw = load_symptoms_from_file(symptoms_file)
    if not symptoms_raw:
        print("❌ 未能加载症状")
        return False
    
    print(f"✅ 成功加载 {len(symptoms_raw)} 个症状:")
    for s in symptoms_raw[:5]:
        print(f"  - {s}")
    
    standardized = standardize_symptoms(symptoms_raw)
    print(f"✅ 标准化完成，共 {len(standardized)} 个")
    print(f"✅ 示例数据: {standardized[0]}")
    
    return True


def test_step2():
    """测试 Step 2: 理论框架生成"""
    print("\n" + "="*60)
    print("测试 Step 2: 理论框架生成")
    print("="*60)
    
    # 检查 API 配置
    config = get_llm_config()
    if not config.get('api_key'):
        print("⚠️  未配置 LLM_API_KEY，请先设置环境变量")
        print("   export LLM_API_KEY=your-api-key")
        return False
    
    # 测试单个症状
    test_symptom = "疲劳"
    print(f"测试症状: {test_symptom}")
    
    prompt = build_step2_prompt(test_symptom)
    print(f"✅ 生成 Prompt 成功 (长度: {len(prompt)})")
    print(f"Prompt 预览:\n{prompt[:200]}...")
    
    # 调用 API
    print("\n调用 LLM API...")
    response = call_llm_api(prompt, config)
    
    if not response:
        print("❌ API 调用失败")
        return False
    
    print(f"✅ API 调用成功")
    print(f"响应预览:\n{response[:300]}...")
    
    # 解析响应
    result = parse_json_response(response)
    if result:
        print(f"✅ JSON 解析成功")
        print(f"包含字段: {list(result.keys())}")
        if 'p3_framework' in result:
            print(f"✅ p3_framework 存在")
        if 'proceed_framework' in result:
            print(f"✅ proceed_framework 存在")
        return True
    else:
        print("❌ JSON 解析失败")
        return False


def test_step3():
    """测试 Step 3: 干预生成"""
    print("\n" + "="*60)
    print("测试 Step 3: 干预生成")
    print("="*60)
    
    config = get_llm_config()
    if not config.get('api_key'):
        print("⚠️  未配置 LLM_API_KEY")
        return False
    
    # 创建模拟数据
    symptom_data = {
        "symptom": "疲劳",
        "possible_causes": ["睡眠不足", "缺乏运动", "工作压力大"],
        "p3_framework": {
            "predisposing_factors": ["健康意识不足", "时间管理能力弱"],
            "enabling_factors": ["缺乏运动场所", "工作繁忙"],
            "reinforcing_factors": ["同事加班文化", "家庭支持不足"]
        },
        "proceed_framework": {
            "behavioral_assessment": ["晚睡、久坐"],
            "environmental_assessment": ["工作压力大", "缺乏休息时间"],
            "policy_support": ["缺少健康激励机制"]
        }
    }
    
    print(f"测试症状: {symptom_data['symptom']}")
    
    # 生成干预建议
    result = generate_interventions(symptom_data, config)
    
    if result and result.get('recommended_interventions'):
        print("✅ 干预生成成功")
        interventions = result['recommended_interventions']
        print(f"生成了 {len(interventions)} 类干预:")
        for interv in interventions:
            if isinstance(interv, dict):
                print(f"  - {interv.get('type')}: {len(interv.get('actions', []))} 条行动")
        
        if result.get('evaluation_metrics'):
            print(f"✅ 评估指标: {len(result['evaluation_metrics'])} 条")
        return True
    else:
        print("❌ 干预生成失败")
        return False


def test_step4():
    """测试 Step 4: 质量检查"""
    print("\n" + "="*60)
    print("测试 Step 4: 质量检查")
    print("="*60)
    
    # 创建测试样本
    test_sample = {
        "symptom": "疲劳",
        "possible_causes": ["睡眠不足", "缺乏运动"],
        "p3_framework": {
            "predisposing_factors": ["健康意识不足"],
            "enabling_factors": ["缺乏运动场所"],
            "reinforcing_factors": ["工作文化"]
        },
        "proceed_framework": {
            "behavioral_assessment": ["晚睡", "久坐"],
            "environmental_assessment": ["工作压力大"],
            "policy_support": ["缺少激励机制"]
        },
        "recommended_interventions": [
            {"type": "生活方式", "actions": ["规律作息", "增加运动"]},
            {"type": "心理", "actions": ["放松训练"]},
            {"type": "环境", "actions": ["改善工作环境"]}
        ],
        "evaluation_metrics": ["睡眠时长增加", "主观疲劳评分下降"]
    }
    
    score = calculate_quality_score(test_sample)
    print(f"测试样本质量分: {score:.2f}")
    
    if score >= Config.QUALITY_THRESHOLD:
        print(f"✅ 样本通过质量检查 (≥{Config.QUALITY_THRESHOLD})")
        if score >= Config.PREMIUM_THRESHOLD:
            print(f"🌟 优质样本 (≥{Config.PREMIUM_THRESHOLD})")
    else:
        print(f"❌ 样本未通过质量检查 (<{Config.QUALITY_THRESHOLD})")
    
    # 测试不完整样本
    incomplete_sample = {"symptom": "测试"}
    incomplete_score = calculate_quality_score(incomplete_sample)
    print(f"\n不完整样本分数: {incomplete_score:.2f}")
    if incomplete_score < Config.QUALITY_THRESHOLD:
        print("✅ 正确识别为低质量")
    
    return True


def test_api_connection():
    """测试 API 连接"""
    print("\n" + "="*60)
    print("测试 API 连接")
    print("="*60)
    
    config = get_llm_config()
    
    if not config.get('api_key'):
        print("❌ 未配置 LLM_API_KEY")
        print("\n配置方法:")
        print("1. 创建 .env 文件:")
        print("   export LLM_API_KEY=your-deepseek-api-key")
        print("\n2. 或设置环境变量:")
        print("   export LLM_API_KEY=your-deepseek-api-key")
        print("\n3. DeepSeek API Key 获取: https://platform.deepseek.com/api_keys")
        return False
    
    print(f"API 端点: {config['base_url']}")
    print(f"模型: {config['model']}")
    
    # 发送简单测试请求
    test_prompt = "请用一句话回答：什么是健康？"
    print(f"\n发送测试请求...")
    print(f"Prompt: {test_prompt}")
    
    response = call_llm_api(test_prompt, config)
    
    if response:
        print(f"✅ API 连接成功")
        print(f"响应: {response[:200]}...")
        return True
    else:
        print(f"❌ API 连接失败")
        print("请检查:")
        print("  1. API Key 是否正确")
        print("  2. 网络连接是否正常")
        print("  3. API 服务是否可用")
        return False


def main():
    """主测试函数"""
    print("🧪 健康推荐数据生成系统 - 测试套件")
    print("="*60)
    
    # 确保配置目录存在
    Config.ensure_dirs()
    
    results = {}
    
    # 测试 API 连接
    print("\n[1/5] 测试 API 连接")
    results['api'] = test_api_connection()
    
    # 测试 Step 1
    print("\n[2/5] 测试 Step 1")
    results['step1'] = test_step1()
    
    # 测试 Step 2
    print("\n[3/5] 测试 Step 2")
    if results['api']:  # 只有 API 可用时才测试
        results['step2'] = test_step2()
    else:
        print("⏭️  跳过（API 未配置）")
        results['step2'] = None
    
    # 测试 Step 3
    print("\n[4/5] 测试 Step 3")
    if results['api']:
        results['step3'] = test_step3()
    else:
        print("⏭️  跳过（API 未配置）")
        results['step3'] = None
    
    # 测试 Step 4
    print("\n[5/5] 测试 Step 4")
    results['step4'] = test_step4()
    
    # 汇总结果
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    for name, result in results.items():
        status = {
            True: "✅ 通过",
            False: "❌ 失败",
            None: "⏭️  跳过"
        }
        print(f"{name:15} {status[result]}")
    
    passed = sum(1 for r in results.values() if r is True)
    total = len([r for r in results.values() if r is not None])
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total and total > 0:
        print("\n🎉 所有测试通过！系统可以正常使用")
        return 0
    else:
        print("\n⚠️  部分测试失败，请查看上方错误信息")
        return 1


if __name__ == "__main__":
    exit(main())

