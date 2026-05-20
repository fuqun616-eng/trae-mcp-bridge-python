#!/bin/bash
# Trae MCP Bridge - Python 版本安装脚本

echo "=========================================="
echo "Trae MCP Bridge (Python) 安装脚本"
echo "=========================================="

# 1. 检查 Python
if ! command -v python &> /dev/null; then
    echo "❌ Python 未安装"
    echo "请先在 Termux 中执行: pkg install python"
    exit 1
fi

echo "✅ Python 版本: $(python --version)"

# 2. 安装 MCP
echo ""
echo "📦 安装 MCP 包..."
pip install mcp

if [ $? -eq 0 ]; then
    echo "✅ MCP 包安装成功"
else
    echo "❌ MCP 包安装失败"
    exit 1
fi

# 3. 测试服务器
echo ""
echo "🏥 测试 MCP Server..."
timeout 3 python server.py &> /tmp/mcp-test.log &
sleep 2
kill %1 2>/dev/null

if grep -q "已启动" /tmp/mcp-test.log; then
    echo "✅ MCP Server 启动成功"
else
    echo "⚠️  MCP Server 启动可能有问题"
    cat /tmp/mcp-test.log
fi

echo ""
echo "=========================================="
echo "✅ 安装完成!"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 在 Operit 中配置 MCP（参见 README.md）"
echo "2. 重启 Operit"
echo ""
echo "测试命令："
echo "  python test_server.py"
echo "  python server.py"
echo ""
