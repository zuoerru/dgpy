#!/bin/bash

# 停止脚本

# 检查进程ID文件是否存在
if [ ! -f "server.pid" ]; then
    echo "未找到服务进程ID文件，服务可能未运行"
    # 尝试查找并停止服务
    PID=$(ps aux | grep "python manage.py runserver" | grep -v grep | awk '{print $2}')
    if [ -n "$PID" ]; then
        echo "找到运行中的服务进程: $PID"
        kill $PID
        echo "服务已停止"
    else
        echo "未找到运行中的服务进程"
    fi
    exit 1
fi

# 读取进程ID
PID=$(cat server.pid)

# 检查进程是否存在
if ps -p $PID > /dev/null; then
    echo "正在停止服务进程: $PID"
    kill $PID
    # 等待进程终止
    sleep 2
    
    # 再次检查进程是否存在
    if ps -p $PID > /dev/null; then
        echo "强制停止进程..."
        kill -9 $PID
    fi
    
    # 删除PID文件
    rm -f server.pid
    echo "服务已停止"
else
    echo "进程 $PID 不存在，可能已经停止"
    rm -f server.pid
fi