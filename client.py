import requests
import json
import re
import os
import sys
from typing import List, Dict, Any, Optional

# Получаем API ключ из переменной окружения
API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    print("❌ Ошибка: переменная окружения DEEPSEEK_API_KEY не установлена")
    print("Установите переменную: set DEEPSEEK_API_KEY=")
    sys.exit(1)
MODEL = "deepseek-chat"

class ModelInfoManager:
    """Простой менеджер информации о модели"""
    
    def __init__(self):
        self.model_info = {
            'id': MODEL,
            'context_length': 32768,
            'max_tokens': 4096,
            'model_type': 'chat'
        }
    
    def get_context_length(self) -> int:
        """Получение размера контекста для текущей модели"""
        return self.model_info['context_length']
    
    def get_max_tokens(self) -> int:
        """Получение максимального количества токенов для ответа"""
        return self.model_info['max_tokens']

class ContextManager:
    def __init__(self):
        self.model_info_manager = ModelInfoManager()
        self.system_prompt = "Ты — AI-агент. Всегда отвечай строго в формате JSON, без лишнего текста."
        self.chat_history = []
        
        print(f"🤖 Модель: {MODEL}")
        print(f"📏 Размер контекста: {self.model_info_manager.get_context_length():,} токенов")
    
    def add_message(self, role: str, content: str):
        """Добавление сообщения в историю"""
        self.chat_history.append({
            "role": role,
            "content": content
        })
    
    def get_context_size(self) -> int:
        """Получение текущего размера контекста в токенах"""
        return len(self.chat_history)
    
    def get_context_usage_percentage(self) -> float:
        """Получение процента использования контекста"""
        return (len(self.chat_history) / 100) * 100  # Упрощенный расчет

class ChatManager:
    def __init__(self):
        self.context_manager = ContextManager()
    
    def start_new_chat(self):
        """Создание нового чата"""
        print("🔄 Создаю новый чат...")
        self.context_manager.chat_history = []
        print("🚀 Новый чат создан")
    
    def get_messages_for_api(self, user_prompt: str) -> List[Dict[str, str]]:
        """Формирование сообщений для API"""
        messages = [{"role": "system", "content": self.context_manager.system_prompt}]
        
        # Добавляем историю чата (последние 5 сообщений)
        recent_messages = self.context_manager.chat_history[-5:]
        for message in recent_messages:
            messages.append({"role": message["role"], "content": message["content"]})
        
        # Добавляем текущий запрос пользователя
        messages.append({"role": "user", "content": user_prompt})
        
        return messages
    
    def process_response(self, user_prompt: str, response_content: str):
        """Обработка ответа и обновление контекста"""
        # Добавляем сообщения в историю
        self.context_manager.add_message("user", user_prompt)
        self.context_manager.add_message("assistant", response_content)

def try_fix_json(text):
    try:
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            return json.loads(match.group())
    except json.JSONDecodeError:
        return None
    return None

def get_chat_response(user_prompt: str, chat_manager: ChatManager, mcp_client=None) -> str:
    """Получение ответа от DeepSeek с возможностью вызова MCP функций"""
    
    # Формируем сообщения для API
    messages = chat_manager.get_messages_for_api(user_prompt)
    
    # Добавляем информацию о доступных MCP функциях
    if mcp_client:
        mcp_info = """
У тебя есть доступ к MCP серверу для подсчета файлов и папок. 
Если пользователь просит посчитать файлы или папки, используй функцию count_files_and_folders.
Примеры запросов:
- "Посчитай файлы в папке C:\\Users"
- "Сколько папок в текущей директории?"
- "Подсчитай файлы в D:\\Documents"
"""
        messages[0]["content"] += mcp_info
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": chat_manager.context_manager.model_info_manager.get_max_tokens(),
        "temperature": 0.7  # Увеличиваем креативность для чата
    }

    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers=headers,
        json=payload
    )

    if response.status_code != 200:
        print(f"Ошибка {response.status_code} от DeepSeek API:")
        print(response.text)
        return "Извините, произошла ошибка при обращении к API."

    data = response.json()

    if "choices" not in data:
        print("Неверный формат ответа API:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return "Извините, получен неверный ответ от API."

    content = data["choices"][0]["message"]["content"]
    
    # Обрабатываем ответ и обновляем контекст
    chat_manager.process_response(user_prompt, content)

    return content

def get_json_from_llm(user_prompt: str, chat_manager: ChatManager) -> Optional[Dict[str, Any]]:
    """Получение JSON ответа от LLM"""
    
    # Формируем сообщения для API
    messages = chat_manager.get_messages_for_api(user_prompt)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": chat_manager.context_manager.model_info_manager.get_max_tokens(),
        "temperature": 0
    }

    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers=headers,
        json=payload
    )

    if response.status_code != 200:
        print(f"Ошибка {response.status_code} от DeepSeek API:")
        print(response.text)
        return None

    data = response.json()

    if "choices" not in data:
        print("Неверный формат ответа API:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return None

    content = data["choices"][0]["message"]["content"]
    
    # Обрабатываем ответ и обновляем контекста
    chat_manager.process_response(user_prompt, content)

    # Попытка распарсить JSON из ответа
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        parsed = try_fix_json(content)

    return parsed

def process_mcp_request(user_prompt: str, mcp_client) -> str:
    """Обрабатывает запросы к MCP серверу через AI"""
    
    # Анализируем запрос пользователя на предмет подсчета файлов
    file_count_keywords = [
        'посчитай', 'подсчитай', 'считай', 'количество', 'файл', 'папка', 
        'директория', 'folder', 'count', 'files', 'folders'
    ]
    
    user_lower = user_prompt.lower()
    is_file_count_request = any(keyword in user_lower for keyword in file_count_keywords)
    
    if is_file_count_request:
        # Извлекаем путь из запроса
        path = extract_path_from_request(user_prompt)
        if path:
            print(f"🔧 AI запрашивает подсчет файлов в: {path}")
            result = mcp_client.count_files_and_folders(path)
            if result:
                return f"Вот результат подсчета файлов в {path}:\n```json\n{json.dumps(result, ensure_ascii=False, indent=2)}\n```"
            else:
                return f"К сожалению, не удалось подсчитать файлы в {path}. Возможно, путь недоступен или не существует."
    
    return None

def extract_path_from_request(user_prompt: str) -> str:
    """Извлекает путь из запроса пользователя"""
    import re
    
    # Ищем пути в кавычках
    quoted_paths = re.findall(r'["\']([^"\']+)["\']', user_prompt)
    if quoted_paths:
        return quoted_paths[0]
    
    # Ищем пути после ключевых слов
    path_patterns = [
        r'в\s+([A-Za-z]:\\[^\s]+)',  # Windows пути
        r'в\s+(/[^\s]+)',            # Unix пути
        r'папк[аеи]\s+([A-Za-z]:\\[^\s]+)',  # Windows пути после "папке"
        r'папк[аеи]\s+(/[^\s]+)',            # Unix пути после "папке"
        r'директори[ии]\s+([A-Za-z]:\\[^\s]+)',  # Windows пути после "директории"
        r'директори[ии]\s+(/[^\s]+)',            # Unix пути после "директории"
    ]
    
    for pattern in path_patterns:
        match = re.search(pattern, user_prompt, re.IGNORECASE)
        if match:
            return match.group(1)
    
    # Если путь не найден, возвращаем текущую директорию
    return "."

def main():
    """Основная функция программы"""
    chat_manager = ChatManager()
    mcp_client = None
    
    print("🤖 AI Chat с DeepSeek и MCP сервером")
    print("=" * 50)
    
    try:
        while True:
            print("\nВыберите действие:")
            print("1. Новый чат")
            print("2. Отправить сообщение (JSON)")
            print("3. Чат с DeepSeek (с MCP интеграцией)")
            print("4. Показать текущий контекст")
            print("5. Подсчитать файлы и папки (MCP)")
            print("6. Выход")
            
            choice = input("\nВаш выбор (1-6): ").strip()
            
            if choice == "1":
                chat_manager.start_new_chat()
                
            elif choice == "2":
                user_prompt = input("Введите тему или задание для LLM: ")
                if user_prompt.strip():
                    print("🔄 Отправляю запрос...")
                    result = get_json_from_llm(user_prompt, chat_manager)
                    
                    if result:
                        print("\n✅ Полученный JSON:")
                        print(json.dumps(result, indent=2, ensure_ascii=False))
                    else:
                        print("\n🚫 Не удалось получить корректный JSON из ответа")
                        
            elif choice == "3":
                print("💬 Чат с DeepSeek (с MCP интеграцией)")
                print("-" * 40)
                
                # Инициализируем MCP клиент для чата
                if not mcp_client:
                    try:
                        from mcp_client import MCPClient
                        mcp_client = MCPClient()
                        if mcp_client.start_server():
                            print("✅ MCP сервер запущен для чата")
                        else:
                            print("⚠️ MCP сервер недоступен, чат будет работать без MCP функций")
                            mcp_client = None
                    except Exception as e:
                        print(f"⚠️ Ошибка запуска MCP сервера: {e}")
                        mcp_client = None
                
                # Интерактивный чат
                print("\n💬 Начните общение с AI (введите 'back' для возврата в меню):")
                while True:
                    user_message = input("\n👤 Вы: ").strip()
                    if user_message.lower() == 'back':
                        break
                    
                    if user_message:
                        print("🤖 AI думает...")
                        
                        # Сначала проверяем, не нужно ли вызвать MCP функцию
                        mcp_result = process_mcp_request(user_message, mcp_client) if mcp_client else None
                        
                        if mcp_result:
                            print(f"🤖 AI: {mcp_result}")
                        else:
                            # Обычный ответ от AI
                            ai_response = get_chat_response(user_message, chat_manager, mcp_client)
                            print(f"🤖 AI: {ai_response}")
                    else:
                        print("❌ Сообщение не может быть пустым")
                
                print("🔄 Возвращаюсь в главное меню...")
                        
            elif choice == "4":
                print(f"\n📊 Размер контекста: {chat_manager.context_manager.get_context_size()} сообщений")
                print(f"📝 Системный промпт: {chat_manager.context_manager.system_prompt}")
                print(f"💬 История сообщений: {len(chat_manager.context_manager.chat_history)}")
                
            elif choice == "5":
                print("🔧 Подсчет файлов и папки через MCP сервер")
                print("-" * 40)
                
                # Создаем MCP клиент
                try:
                    from mcp_client import MCPClient
                    mcp_client = MCPClient()
                    
                    if mcp_client.start_server():
                        print("✅ MCP сервер запущен")
                        
                        # Интерактивный режим подсчета файлов
                        while True:
                            path = input("\nВведите путь для подсчета (или 'back' для возврата): ").strip()
                            if path.lower() == 'back':
                                break
                            
                            if path:
                                print(f"🔄 Подсчитываю файлы в: {path}")
                                result = mcp_client.count_files_and_folders(path)
                                
                                if result:
                                    print("📊 Результат:")
                                    print(json.dumps(result, ensure_ascii=False, indent=2))
                                else:
                                    print("❌ Не удалось получить результат")
                            else:
                                print("❌ Путь не может быть пустым")
                        
                        # Останавливаем сервер
                        mcp_client.stop_server()
                        print("🛑 MCP сервер остановлен")
                    else:
                        print("❌ Не удалось запустить MCP сервер")
                        
                except ImportError:
                    print("❌ MCP клиент не найден. Убедитесь, что файл mcp_client.py существует.")
                except Exception as e:
                    print(f"❌ Ошибка при работе с MCP сервером: {e}")
                    
            elif choice == "6":
                print("👋 Выход из программы...")
                break
                
            else:
                print("❌ Неверный выбор. Попробуйте снова.")
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Произошла ошибка: {e}")
    finally:
        # Останавливаем MCP сервер при выходе
        if mcp_client:
            mcp_client.stop_server()
        print("\n👋 До свидания!")

if __name__ == "__main__":
    main()