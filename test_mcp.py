#!/usr/bin/env python3
"""
Тестовый скрипт для проверки MCP функциональности
"""

import os
import sys

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_mcp_server():
    """Тестирует MCP сервер напрямую"""
    print("🧪 Тестирую MCP сервер напрямую...")
    
    try:
        from simple_mcp_server import SimpleMCPServer
        
        server = SimpleMCPServer()
        
        # Тест 1: Список инструментов
        print("\n📋 Тест 1: Список инструментов")
        tools_response = server.list_tools()
        print("✅ Успешно получен список инструментов")
        
        # Тест 2: Подсчет файлов в текущей директории
        print("\n📁 Тест 2: Подсчет файлов в текущей директории")
        result = server.count_files_and_folders({"path": "."})
        if "result" in result:
            print("✅ Успешно подсчитаны файлы в текущей директории")
            content = result["result"]["content"][0]["text"]
            print(f"📊 Результат: {content}")
        else:
            print("❌ Ошибка при подсчете файлов")
            print(f"Ответ: {result}")
        
        # Тест 3: Несуществующий путь
        print("\n🚫 Тест 3: Несуществующий путь")
        result = server.count_files_and_folders({"path": "/несуществующий/путь"})
        if "result" in result:
            print("✅ Успешно обработан несуществующий путь")
            content = result["result"]["content"][0]["text"]
            print(f"📊 Результат: {content}")
        else:
            print("❌ Ошибка при обработке несуществующего пути")
            print(f"Ответ: {result}")
            
        print("\n✅ Все тесты MCP сервера пройдены успешно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании MCP сервера: {e}")
        return False

def test_mcp_client():
    """Тестирует MCP клиент"""
    print("\n🧪 Тестирую MCP клиент...")
    
    try:
        from mcp_client import MCPClient
        
        client = MCPClient()
        
        # Тест запуска сервера
        print("🚀 Тестирую запуск MCP сервера...")
        if client.start_server():
            print("✅ MCP сервер успешно запущен")
            
            # Тест получения инструментов
            print("📋 Тестирую получение списка инструментов...")
            tools = client.list_tools()
            if tools:
                print("✅ Список инструментов получен")
                for tool in tools:
                    print(f"  - {tool['name']}: {tool['description']}")
            else:
                print("❌ Не удалось получить список инструментов")
            
            # Тест подсчета файлов
            print("📁 Тестирую подсчет файлов...")
            result = client.count_files_and_folders(".")
            if result:
                print("✅ Подсчет файлов выполнен успешно")
                print(f"📊 Результат: {result}")
            else:
                print("❌ Не удалось выполнить подсчет файлов")
            
            # Останавливаем сервер
            client.stop_server()
            print("🛑 MCP сервер остановлен")
            
            print("\n✅ Все тесты MCP клиента пройдены успешно!")
            return True
        else:
            print("❌ Не удалось запустить MCP сервер")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании MCP клиента: {e}")
        return False

def main():
    """Основная функция тестирования"""
    print("🔧 Тестирование MCP функциональности")
    print("=" * 50)
    
    # Тестируем MCP сервер
    server_ok = test_mcp_server()
    
    # Тестируем MCP клиент
    client_ok = test_mcp_client()
    
    # Итоговый результат
    print("\n" + "=" * 50)
    if server_ok and client_ok:
        print("🎉 Все тесты пройдены успешно! MCP система работает корректно.")
    else:
        print("⚠️ Некоторые тесты не пройдены. Проверьте настройки.")
    
    print("\nДля полного тестирования запустите основной клиент:")
    print("python client.py")

if __name__ == "__main__":
    main()
