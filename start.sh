#!/bin/bash

# 启动脚本

# 设置环境变量
export PYTHONPATH=$PYTHONPATH:$(pwd)

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "虚拟环境不存在，请先运行: python3 -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查并安装依赖
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
fi

# 数据库迁移
python manage.py migrate

# 启动服务
echo "正在启动服务..."
# 使用nohup在后台运行，输出日志到logs目录
mkdir -p logs
nohup python manage.py runserver 0.0.0.0:8030 > logs/server.log 2>&1 &

# 记录进程ID
echo $! > server.pid

echo "服务已启动，监听端口8030"
echo "进程ID: $(cat server.pid)"
echo "日志文件: logs/server.log"