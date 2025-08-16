#!/usr/bin/env python3
"""
Демонстрация чата с DeepSeek и MCP интеграцией
"""

import os
import sys

# Устанавливаем переменную окружения
os.environ["DEEPSEEK_API_KEY"] = "KEY_HERE"

def demo_chat():
    """Демонстрация чата с MCP интеграцией"""
    
    print("🎬 Демонстрация чата с DeepSeek и MCP интеграцией")
    print("=" * 60)
    
    try:
        from client import ChatManager, get_chat_response, process_mcp_request
        from mcp_client import MCPClient
        
        # Создаем менеджеры
        chat_manager = ChatManager()
        mcp_client = MCPClient()
        
        if mcp_client.start_server():
            print("✅ MCP сервер запущен")
            
            # Демонстрационные запросы
            demo_requests = [
                "Привет! Как дела?",
                "Посчитай файлы в текущей директории",
                "Расскажи анекдот",
                "Сколько папок в C:\\Users?",
                "Что такое MCP сервер?",
                "Подсчитай файлы в папке C:\\Windows\\System32"
            ]
            
            print("\n💬 Демонстрация чата:")
            print("-" * 40)
            
            for i, request in enumerate(demo_requests, 1):
                print(f"\n{i}. 👤 Пользователь: {request}")
                print("🤖 AI думает...")
                
                # Проверяем, не нужно ли вызвать MCP функцию
                mcp_result = process_mcp_request(request, mcp_client)
                
                if mcp_result:
                    print(f"🤖 AI: {mcp_result}")
                else:
                    # Обычный ответ от AI
                    ai_response = get_chat_response(request, chat_manager, mcp_client)
                    print(f"🤖 AI: {ai_response}")
                
                print("-" * 40)
            
            # Останавливаем сервер
            mcp_client.stop_server()
            print("🛑 MCP сервер остановлен")
            
        else:
            print("❌ Не удалось запустить MCP сервер")
            
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def demo_mcp_only():
    """Демонстрация только MCP функциональности"""
    
    print("\n🔧 Демонстрация MCP сервера:")
    print("-" * 40)
    
    try:
        from simple_mcp_server import SimpleMCPServer
        
        server = SimpleMCPServer()
        
        # Тестируем разные пути
        test_paths = [
            ".",  # Текущая директория
            "C:\\Users",  # Папка пользователей
            "/несуществующий/путь"  # Несуществующий путь
        ]
        
        for path in test_paths:
            print(f"\n📁 Тестирую путь: {path}")
            result = server.count_files_and_folders({"path": path})
            
            if "result" in result:
                content = result["result"]["content"][0]["text"]
                print(f"✅ Результат: {content}")
            else:
                print(f"❌ Ошибка: {result}")
                
    except Exception as e:
        print(f"❌ Ошибка MCP сервера: {e}")

def main():
    """Основная функция демонстрации"""
    
    print("🚀 Запуск демонстрации...")
    
    # Демонстрация MCP
    demo_mcp_only()
    
    # Демонстрация чата
    demo_chat()
    
    print("\n🎉 Демонстрация завершена!")
    print("\nДля полного тестирования запустите:")
    print("python client.py")

if __name__ == "__main__":
    main()
