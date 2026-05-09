# 🤖 JARVIS - Персональный ИИ-ассистент

AI-ассистент на базе Claude через OmniRoute API.

## 🚀 Быстрый старт

### 1. Установка зависимостей
```bash
cd D:\jarvis
pip install -r requirements.txt
```

### 2. Запуск OmniRoute
Убедись, что OmniRoute запущен на `localhost:20128`

### 3. Запуск Jarvis
Двойной клик по `start_jarvis.bat` или:
```bash
python jarvis_assistant.py
```

## 📋 Команды

| Команда | Описание |
|---------|----------|
| `clear` | Очистить историю диалога |
| `exit` | Выход из программы |

## 🔧 Конфигурация

Настройки в `jarvis_assistant.py`:
- `OMNIROUTE_URL` - адрес OmniRoute (по умолчанию: http://localhost:20128/v1)
- `AUTH_TOKEN` - токен авторизации
- `MODEL` - модель Claude (по умолчанию: kr/claude-sonnet-4.5)

## 📁 Структура проекта

```
D:\jarvis\
├── jarvis_assistant.py      # Главный скрипт
├── requirements.txt          # Зависимости (только requests)
├── start_jarvis.bat         # Запуск через bat-файл
└── README.md                # Документация
```

## 🎯 Возможности

✅ Диалог с Claude через OmniRoute  
✅ История разговора в рамках сессии  
✅ Очистка истории командой `clear`  
✅ UTF-8 поддержка для Windows консоли  

## 📝 Пример использования

```
[Вы] > Привет, как дела?
[Jarvis] Здравствуйте! У меня всё отлично...

[Вы] > Расскажи анекдот
[Jarvis] Конечно! Вот один...

[Вы] > clear
[Jarvis] История диалога очищена.

[Вы] > exit
[Jarvis] До встречи!
```

## 🛠️ Требования

- Python 3.8+
- OmniRoute запущен на localhost:20128
- Windows 10/11 (или Linux/macOS)

## 📄 Версия

v2.0.0 - OmniRoute интеграция
