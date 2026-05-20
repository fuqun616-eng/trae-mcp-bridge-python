# Trae MCP Bridge - Python 版本

> 避免 Node.js 在 Android 上的兼容性问题

## 为什么选择 Python 版本？

### ❌ Node.js 版本的问题
- Node.js v25 + MCP SDK 1.29.0 不兼容 → `double free` 崩溃
- 降级 SDK 后可能还有其他问题
- Android Termux 环境复杂，Node.js 依赖处理困难

### ✅ Python 版本的优势
- Termux 原生支持 Python
- 依赖简单（只需要 `mcp` 包）
- 更稳定，不会有 `double free` 崩溃
- 跨平台兼容性好

## 安装步骤

### 1. 在 Termux 中安装 Python

```bash
# 更新包列表
pkg update

# 安装 Python
pkg install python

# 验证安装
python --version
```

### 2. 安装 MCP 包

```bash
pip install mcp
```

### 3. 配置 MCP

在 Operit MCP 配置中添加：

```json
{
  "mcpServers": {
    "trae-bridge": {
      "type": "stdio",
      "command": "python",
      "args": ["/sdcard/Download/trae-mcp-bridge-python/server.py"],
      "env": {
        "TRAE_CLI_PATH": "/sdcard/Download/trae-agent",
        "TRAE_WORK_DIR": "/sdcard/Download/trae-bridge",
        "TRAE_TASK_DIR": "/sdcard/Download/trae-bridge/tasks"
      },
      "timeout": 30,
      "disabled": false
    }
  }
}
```

## 可用工具

| 工具名 | 说明 |
|--------|------|
| `trae_execute` | 派发编码任务 |
| `trae_get_status` | 查询任务状态 |
| `trae_get_result` | 获取任务结果 |
| `bridge_health` | 健康检查 |

## 本地测试

```bash
# 在 Termux 中测试
cd /sdcard/Download/trae-mcp-bridge-python
python test_server.py
```

## 使用示例

在 Operit 中：

```
帮我用 Trae 创建一个 Python Flask 项目
```

Operit 会自动调用 `trae_execute` 工具派发任务。

## 注意事项

1. **确保 Termux 在后台运行**
2. **Python 版本 >= 3.10**
3. **MCP 包已安装**

## 问题排查

### 问题：MCP Server 启动失败

```bash
# 检查 Python
python --version

# 检查 MCP 包
python -c "import mcp; print(mcp.__version__)"
```

### 问题：工具调用失败

查看 Termux 中的日志输出

## 项目结构

```
trae-mcp-bridge-python/
├── server.py        # MCP 服务器主程序
├── test_server.py   # 测试脚本
├── package.json     # NPM 配置（仅供参考）
├── README.md        # 本文档
└── .nomedia         # 防止相册扫描
```

## License

MIT
