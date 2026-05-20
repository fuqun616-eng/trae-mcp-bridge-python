#!/usr/bin/env python3
"""
Trae MCP Bridge Server - Python 版本
连接 Operit AI 和 Trae Solo

避免 Node.js 在 Android 上的兼容性问题
"""

import asyncio
import json
import logging
import os
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='[Trae Bridge] %(levelname)s: %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger(__name__)


class TraeCLIHandler:
    """Trae CLI 处理器"""
    
    def __init__(self):
        self.cli_path = os.environ.get('TRAE_CLI_PATH', '/sdcard/Download/trae-agent')
        self.work_dir = os.environ.get('TRAE_WORK_DIR', '/sdcard/Download/trae-bridge')
        self.task_dir = os.environ.get('TRAE_TASK_DIR', '/sdcard/Download/trae-bridge/tasks')
        self.tasks: Dict[str, Dict] = {}
        
        self._init_dirs()
    
    def _init_dirs(self):
        """初始化目录"""
        try:
            Path(self.task_dir).mkdir(parents=True, exist_ok=True)
            logger.info(f"初始化完成: {self.task_dir}")
        except Exception as e:
            logger.error(f"初始化目录失败: {e}")
    
    def health(self) -> Dict[str, Any]:
        """健康检查"""
        return {
            "alive": True,
            "cliReady": Path(self.cli_path).exists() if self.cli_path else False,
            "version": "2.0.0-python",
            "timestamp": datetime.now().isoformat(),
            "platform": "android" if os.path.exists('/sdcard') else "unknown"
        }
    
    async def execute(self, task: str, mode: str = "coder", model: Optional[str] = None, 
                     provider: Optional[str] = None) -> Dict[str, Any]:
        """执行任务"""
        task_id = f"task_{uuid.uuid4().hex[:12]}"
        
        try:
            Path(self.task_dir).mkdir(parents=True, exist_ok=True)
            task_file = Path(self.task_dir) / f"{task_id}.txt"
            task_file.write_text(task, encoding='utf-8')
            
            task_info = {
                "taskId": task_id,
                "status": "pending",
                "createdAt": datetime.now().isoformat(),
                "file": str(task_file)
            }
            self.tasks[task_id] = task_info
            
            logger.info(f"任务已创建: {task_id}")
            
            return {
                "success": True,
                "taskId": task_id,
                "status": "pending",
                "message": f"任务已创建，ID: {task_id}",
                "file": str(task_file)
            }
            
        except Exception as e:
            logger.error(f"创建任务失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "taskId": task_id
            }
    
    def get_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        if task_id not in self.tasks:
            return {
                "taskId": task_id,
                "status": "not_found",
                "error": "任务不存在"
            }
        
        task_info = self.tasks[task_id]
        return {
            "taskId": task_id,
            "status": task_info.get("status", "unknown"),
            "createdAt": task_info.get("createdAt")
        }
    
    def get_result(self, task_id: str) -> Dict[str, Any]:
        """获取任务结果"""
        if task_id not in self.tasks:
            return {
                "taskId": task_id,
                "error": "任务不存在"
            }
        
        task_info = self.tasks[task_id]
        return {
            "taskId": task_id,
            "summary": task_info.get("result", "任务处理中..."),
            "status": task_info.get("status", "unknown")
        }


class MCPServer:
    """MCP 服务器"""
    
    def __init__(self):
        self.trae = TraeCLIHandler()
        self.running = True
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具"""
        return [
            {
                "name": "trae_execute",
                "description": "派发编码任务给 Trae Solo 执行",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "task": {
                            "type": "string",
                            "description": "编码任务描述"
                        },
                        "mode": {
                            "type": "string",
                            "enum": ["coder", "builder"],
                            "default": "coder",
                            "description": "执行模式"
                        },
                        "model": {
                            "type": "string",
                            "description": "模型选择"
                        },
                        "provider": {
                            "type": "string",
                            "description": "AI 提供商"
                        }
                    },
                    "required": ["task"]
                }
            },
            {
                "name": "trae_get_status",
                "description": "查询任务执行状态",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "taskId": {
                            "type": "string",
                            "description": "任务 ID"
                        }
                    },
                    "required": ["taskId"]
                }
            },
            {
                "name": "trae_get_result",
                "description": "获取任务执行结果",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "taskId": {
                            "type": "string",
                            "description": "任务 ID"
                        }
                    },
                    "required": ["taskId"]
                }
            },
            {
                "name": "bridge_health",
                "description": "检查 Bridge 健康状态",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]
    
    async def handle_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """处理 MCP 请求"""
        
        if method == "tools/list":
            return {"tools": self.list_tools()}
        
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            return await self.call_tool(tool_name, arguments)
        
        else:
            return {
                "error": f"Unknown method: {method}"
            }
    
    async def call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """调用工具"""
        logger.info(f"调用工具: {name}")
        
        try:
            if name == "bridge_health":
                health = self.trae.health()
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(health, indent=2, ensure_ascii=False)
                        }
                    ]
                }
            
            elif name == "trae_execute":
                if not args.get("task"):
                    return {"content": [{"type": "text", "text": "错误: task 参数是必需的"}], "isError": True}
                
                result = await self.trae.execute(
                    task=args["task"],
                    mode=args.get("mode", "coder"),
                    model=args.get("model"),
                    provider=args.get("provider")
                )
                
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2, ensure_ascii=False)
                        }
                    ]
                }
            
            elif name == "trae_get_status":
                if not args.get("taskId"):
                    return {"content": [{"type": "text", "text": "错误: taskId 参数是必需的"}], "isError": True}
                
                status = self.trae.get_status(args["taskId"])
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(status, indent=2, ensure_ascii=False)
                        }
                    ]
                }
            
            elif name == "trae_get_result":
                if not args.get("taskId"):
                    return {"content": [{"type": "text", "text": "错误: taskId 参数是必需的"}], "isError": True}
                
                result = self.trae.get_result(args["taskId"])
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2, ensure_ascii=False)
                        }
                    ]
                }
            
            else:
                return {
                    "content": [{"type": "text", "text": f"错误: 未知工具 {name}"}],
                    "isError": True
                }
        
        except Exception as e:
            logger.error(f"工具执行错误: {e}")
            return {
                "content": [{"type": "text", "text": f"错误: {str(e)}"}],
                "isError": True
            }


class StdioServer:
    """Stdio 传输服务器"""
    
    def __init__(self, server: MCPServer):
        self.server = server
        self.buffer = ""
    
    async def run(self):
        """运行服务器"""
        logger.info("MCP Bridge Server (Python) 已启动")
        
        while self.server.running:
            try:
                line = await asyncio.get_event_loop().run_in_executor(
                    None, sys.stdin.readline
                )
                
                if not line:
                    break
                
                self.buffer += line
                
                try:
                    request = json.loads(self.buffer)
                    self.buffer = ""
                    
                    await self.process_request(request)
                    
                except json.JSONDecodeError:
                    continue
                    
            except Exception as e:
                logger.error(f"处理请求错误: {e}")
                break
    
    async def process_request(self, request: Dict[str, Any]):
        """处理 JSON-RPC 请求"""
        method = request.get("method")
        req_id = request.get("id")
        params = request.get("params", {})
        
        result = await self.server.handle_request(method, params)
        
        response = {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": result
        }
        
        print(json.dumps(response), flush=True)


async def main():
    """主函数"""
    logger.info("=" * 50)
    logger.info("Trae MCP Bridge Server (Python Version)")
    logger.info("=" * 50)
    
    server = MCPServer()
    stdio = StdioServer(server)
    
    await stdio.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("服务器已关闭")
    except Exception as e:
        logger.error(f"服务器错误: {e}")
        sys.exit(1)
