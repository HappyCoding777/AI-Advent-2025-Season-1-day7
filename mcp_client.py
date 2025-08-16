#!/usr/bin/env python3
"""
Клиент для работы с MCP сервером подсчета файлов и папок
"""

import json
import os
import subprocess
import sys
from typing import Any, Dict, List, Optional

class MCPClient:
    """Клиент для работы с MCP сервером"""
    
    def __init__(self):
        self.server = None
    
    def start_server(self):
        """Запускает MCP сервер в памяти"""
        try:
            from simple_mcp_server import SimpleMCPServer
            self.server = SimpleMCPServer()
            print("🚀 MCP сервер запущен в памяти")
            return True
        except Exception as e:
            print(f"❌ Ошибка запуска сервера: {e}")
            return False
    
    def stop_server(self):
        """Останавливает MCP сервер"""
        self.server = None
        print("🛑 MCP сервер остановлен")
    
    def send_request(self, method: str, params: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """Отправляет запрос к MCP серверу"""
        if not self.server:
            print("❌ Сервер не запущен")
            return None
        
        try:
            if method == "tools/list":
                return self.server.list_tools()
            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                return self.server.call_tool(tool_name, arguments)
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "error": {
                        "code": -32601,
                        "message": f"Неизвестный метод: {method}"
                    }
                }
        except Exception as e:
            print(f"❌ Ошибка отправки запроса: {e}")
            return None
    
    def list_tools(self) -> Optional[List[Dict[str, Any]]]:
        """Получает список доступных инструментов"""
        response = self.send_request("tools/list")
        if response and "result" in response:
            return response["result"].get("tools", [])
        return None
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Вызывает указанный инструмент"""
        response = self.send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })
        
        if response and "result" in response:
            content = response["result"].get("content", [])
            if content and len(content) > 0:
                text_content = content[0].get("text", "")
                try:
                    return json.loads(text_content)
                except json.JSONDecodeError:
                    return {"raw_response": text_content}
        elif response and "error" in response:
            print(f"❌ Ошибка API: {response['error']['message']}")
        
        return None
    
    def count_files_and_folders(self, path: str) -> Optional[Dict[str, Any]]:
        """Подсчитывает количество файлов и папок по указанному пути"""
        return self.call_tool("count_files_and_folders", {"path": path})

def main():
    """Основная функция для тестирования клиента"""
    print("🔧 MCP клиент для подсчета файлов и папок")
    print("=" * 50)
    
    client = MCPClient()
    
    try:
        # Запускаем сервер
        if not client.start_server():
            return
        
        # Ждем немного для инициализации сервера
        import time
        time.sleep(1)
        
        # Получаем список инструментов
        print("\n📋 Получаем список инструментов:")
        tools = client.list_tools()
        if tools:
            for tool in tools:
                print(f"  - {tool['name']}: {tool['description']}")
        
        # Тестируем подсчет файлов в текущей директории
        print("\n🧪 Тестируем подсчет файлов в текущей директории:")
        result = client.count_files_and_folders(".")
        if result:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        
        # Тестируем несуществующий путь
        print("\n🧪 Тестируем несуществующий путь:")
        result = client.count_files_and_folders("/несуществующий/путь")
        if result:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        
        # Интерактивный режим
        print("\n💬 Интерактивный режим (введите 'exit' для выхода):")
        while True:
            try:
                path = input("Введите путь для подсчета файлов: ").strip()
                if path.lower() == 'exit':
                    break
                
                if path:
                    result = client.count_files_and_folders(path)
                    if result:
                        print("📊 Результат:")
                        print(json.dumps(result, ensure_ascii=False, indent=2))
                    else:
                        print("❌ Не удалось получить результат")
                else:
                    print("❌ Путь не может быть пустым")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Ошибка: {e}")
    
    finally:
        # Останавливаем сервер
        client.stop_server()
        print("\n👋 Программа завершена")

if __name__ == "__main__":
    main()
