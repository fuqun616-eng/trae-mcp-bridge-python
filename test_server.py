#!/usr/bin/env python3
"""
测试脚本 - 验证 MCP Server 功能
"""

import json
import asyncio
from server import MCPServer


async def test_server():
    """测试服务器"""
    print("=" * 50)
    print("测试 Trae MCP Bridge Server")
    print("=" * 50)
    
    server = MCPServer()
    
    print("\n1. 测试工具列表...")
    tools = server.list_tools()
    print(f"   找到 {len(tools)} 个工具:")
    for tool in tools:
        print(f"   - {tool['name']}: {tool['description'][:50]}...")
    
    print("\n2. 测试健康检查...")
    health = server.trae.health()
    print(f"   健康状态: {health}")
    
    print("\n3. 测试任务执行...")
    result = await server.call_tool("trae_execute", {
        "task": "创建一个简单的 Python Hello World 程序",
        "mode": "coder"
    })
    print(f"   执行结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    print("\n4. 测试状态查询...")
    if result.get("content"):
        try:
            data = json.loads(result["content"][0]["text"])
            task_id = data.get("taskId")
            if task_id:
                status = server.trae.get_status(task_id)
                print(f"   状态: {status}")
        except:
            pass
    
    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_server())
