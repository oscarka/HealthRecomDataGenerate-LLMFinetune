# Conda 环境训练设置

## ✅ 使用 Conda 的优势

1. **依赖管理**：自动解决冲突
2. **macOS 兼容**：有预编译的包
3. **隔离环境**：不影响其他项目
4. **稳定可靠**：工业标准

---

## 🚀 快速开始

### Step 1: 创建 Conda 环境

```bash
conda create -n unsloth-training python=3.10 -y
conda activate unsloth-training
```

### Step 2: 安装 PyTorch（CPU版本，macOS）

```bash
conda install pytorch -c pytorch -y
```

### Step 3: 安装其他依赖

```bash
pip install unsloth transformers trl accelerate
```

### Step 4: 运行训练

```bash
python train_unsloth.py
```

---

## 📋 完整安装脚本

我已经为你创建了自动化的安装脚本！

