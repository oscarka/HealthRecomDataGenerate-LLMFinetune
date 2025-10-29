# 🚀 立即开始使用

## 当前系统状态

✅ **应用已在运行**
- 地址：http://localhost:9999

## 使用步骤

### 第一步：打开 Web 界面

在浏览器中访问：
```
http://localhost:9999
```

### 第二步：启动流水线

在 Web 界面中：
1. 点击 **"启动流水线"** 按钮
2. 等待系统开始处理

### 第三步：观察进度

你会看到：
- 🔄 **实时状态更新**（每2秒刷新）
- 📊 **处理进度**（总症状数、已完成、失败数）
- 📈 **每个步骤的状态**
- 📝 **实时日志**（点击"查看日志"按钮）

### 第四步：查看结果

处理完成后，导出文件在：
```
exports/
├── health_recommendations.jsonl
├── health_recommendations.csv
└── health_recommendations.sql
```

## 命令行启动（可选）

如果你想在命令行中运行：

```bash
# 运行完整流水线
python main_pipeline.py --symptom-file data/symptoms.txt

# 只运行某个步骤
python steps/step1_symptom_standardization.py
```

## 查看详细日志

```bash
# 查看最新日志
tail -f logs/pipeline.log

# 查看所有日志
cat logs/pipeline.log
```

## 常用命令

```bash
# 停止 Web 服务
pkill -f "python app.py"

# 重启 Web 服务
python app.py

# 查看端口使用
lsof -ti:9999
```

---

**提示**：系统会自动将 JSON 数据实时保存到 `data/step*/` 目录下，你可以随时查看进度。

