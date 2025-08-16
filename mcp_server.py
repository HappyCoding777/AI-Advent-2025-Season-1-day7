#!/usr/bin/env python3
"""
MCP Server для подсчета папок и файлов по заданному пути
"""

import json
import os
import sys
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel,
    Message,
    MessageRole,
    Prompt,
    PromptRequest,
    PromptResult,
    Resource,
    TextContent,
    ToolMessage,
    Usage,
    ResponseError,
    ErrorCode,
)

# Создаем MCP сервер
server = Server("file-counter")

@server.list_tools()
async def handle_list_tools() -> ListToolsResult:
    """Возвращает список доступных инструментов"""
    return ListToolsResult(
        tools=[
            Tool(
                name="count_files_and_folders",
                description="Подсчитывает количество папок и файлов по заданному пути",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Путь для подсчета папок и файлов"
                        }
                    },
                    "required": ["path"]
                }
            )
        ]
    )

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """Обрабатывает вызов инструмента"""
    if name == "count_files_and_folders":
        return await count_files_and_folders(arguments)
    else:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Неизвестный инструмент: {name}")],
            isError=True
        )

async def count_files_and_folders(arguments: Dict[str, Any]) -> CallToolResult:
    """Подсчитывает количество папок и файлов по заданному пути"""
    try:
        path = arguments.get("path", "")
        
        if not path:
            return CallToolResult(
                content=[TextContent(type="text", text="Путь не указан")],
                isError=True
            )
        
        # Проверяем существование пути
        if not os.path.exists(path):
            result = {
                "path": path,
                "exists": False,
                "folders_count": 0,
                "files_count": 0,
                "total_count": 0
            }
        else:
            # Подсчитываем папки и файлы
            folders_count = 0
            files_count = 0
            
            try:
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    if os.path.isdir(item_path):
                        folders_count += 1
                    elif os.path.isfile(item_path):
                        files_count += 1
            except PermissionError:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Нет доступа к пути: {path}")],
                    isError=True
                )
            
            result = {
                "path": path,
                "exists": True,
                "folders_count": folders_count,
                "files_count": files_count,
                "total_count": folders_count + files_count
            }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
        
    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Ошибка при подсчете: {str(e)}")],
            isError=True
        )

async def main():
    """Основная функция"""
    # Создаем stdio сервер
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="file-counter",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
