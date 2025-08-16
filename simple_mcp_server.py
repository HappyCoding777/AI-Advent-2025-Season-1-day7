#!/usr/bin/env python3
"""
Простой MCP Server для подсчета папок и файлов по заданному пути
"""

import json
import os
import sys
from typing import Any, Dict, List, Optional

class SimpleMCPServer:
    """Простой MCP сервер для подсчета файлов и папок"""
    
    def __init__(self):
        self.name = "file-counter"
        self.version = "1.0.0"
        self.tools = [
            {
                "name": "count_files_and_folders",
                "description": "Подсчитывает количество папок и файлов по заданному пути",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Путь для подсчета папок и файлов"
                        }
                    },
                    "required": ["path"]
                }
            }
        ]
    
    def list_tools(self) -> Dict[str, Any]:
        """Возвращает список доступных инструментов"""
        return {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "tools": self.tools
            }
        }
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Вызывает указанный инструмент"""
        if tool_name == "count_files_and_folders":
            return self.count_files_and_folders(arguments)
        else:
            return {
                "jsonrpc": "2.0",
                "id": 1,
                "error": {
                    "code": -32601,
                    "message": f"Неизвестный инструмент: {tool_name}"
                }
            }
    
    def count_files_and_folders(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Подсчитывает количество папок и файлов по заданному пути"""
        try:
            path = arguments.get("path", "")
            
            if not path:
                return {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "error": {
                        "code": -32602,
                        "message": "Путь не указан"
                    }
                }
            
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
                    return {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "error": {
                            "code": -32603,
                            "message": f"Нет доступа к пути: {path}"
                        }
                    }
                
                result = {
                    "path": path,
                    "exists": True,
                    "folders_count": folders_count,
                    "files_count": files_count,
                    "total_count": folders_count + files_count
                }
            
            return {
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, ensure_ascii=False, indent=2)
                        }
                    ]
                }
            }
            
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": 1,
                "error": {
                    "code": -32603,
                    "message": f"Ошибка при подсчете: {str(e)}"
                }
            }
    
    def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Обрабатывает входящий запрос"""
        method = request.get("method")
        params = request.get("params", {})
        
        if method == "tools/list":
            return self.list_tools()
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            return self.call_tool(tool_name, arguments)
        else:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id", 1),
                "error": {
                    "code": -32601,
                    "message": f"Неизвестный метод: {method}"
                }
            }

def main():
    """Основная функция для тестирования сервера"""
    server = SimpleMCPServer()
    
    print("🔧 Простой MCP сервер для подсчета файлов и папок")
    print("=" * 50)
    
    # Тестируем функциональность
    print("\n📋 Доступные инструменты:")
    tools_response = server.list_tools()
    print(json.dumps(tools_response, ensure_ascii=False, indent=2))
    
    print("\n🧪 Тестируем подсчет файлов в текущей директории:")
    test_response = server.count_files_and_folders({"path": "."})
    print(json.dumps(test_response, ensure_ascii=False, indent=2))
    
    print("\n🧪 Тестируем несуществующий путь:")
    test_response = server.count_files_and_folders({"path": "/несуществующий/путь"})
    print(json.dumps(test_response, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
