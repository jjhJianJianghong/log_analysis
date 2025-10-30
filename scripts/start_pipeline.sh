#!/bin/bash

# 启动数据清洗（Python脚本）
echo "开始数据清洗..."
python src/processors/data_processor.py

# 启动可视化（Python脚本）
echo "生成可视化图表..."
python src/visualizers/log_visualizer.py

echo "全部流程完成！可视化结果保存在：$(pwd)/reports/visualizations"