#!/bin/bash

# 服务存活检测脚本

# 日志文件
LOG_FILE="logs/monitor.log"

# 确保日志目录存在
mkdir -p logs

echo "$(date) - 开始检测服务状态" >> $LOG_FILE

# 检查进程是否存在
PID_FILE="server.pid"
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null; then
        echo "$(date) - 服务正在运行，进程ID: $PID" >> $LOG_FILE
    else
        echo "$(date) - 警告：PID文件存在但进程不存在，重启服务..." >> $LOG_FILE
        # 删除无效的PID文件
        rm -f "$PID_FILE"
        # 重启服务
        bash "$(dirname "$0")/start.sh"
    fi
else
    # 尝试查找运行中的进程
    RUNNING_PID=$(ps aux | grep "python manage.py runserver" | grep -v grep | awk '{print $2}')
    if [ -n "$RUNNING_PID" ]; then
        echo "$(date) - 服务正在运行，进程ID: $RUNNING_PID，但未找到PID文件" >> $LOG_FILE
        # 创建PID文件
        echo "$RUNNING_PID" > "$PID_FILE"
    else
        echo "$(date) - 服务未运行，正在启动..." >> $LOG_FILE
        # 启动服务
        bash "$(dirname "$0")/start.sh"
    fi
fi

echo "$(date) - 检测完成" >> $LOG_FILE