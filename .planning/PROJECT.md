# JARVIS - AI Assistant

## What This Is

Персональный AI-ассистент для управления компьютером, поиска информации и автоматизации задач. Jarvis отвечает на вопросы, управляет Windows (программы, файлы, мультимедиа, система), ищет информацию в интернете, работает с календарём, погодой и документами. Консольный интерфейс с возможностью расширения до Telegram и голосового управления.

## Core Value

Jarvis должен уметь управлять компьютером по голосовым командам — открывать программы, файлы, выполнять системные команды, управлять окнами и мультимедиа. Если это не работает, остальное бесполезно.

## Requirements

### Validated

- ✓ Диалог с AI через OmniRoute — existing
- ✓ История разговора в сессии — existing
- ✓ Погода для Симферополя (текущая, прогноз, почасовая) — existing
- ✓ Google Calendar (создание, просмотр, изменение, удаление событий) — existing
- ✓ Создание Office документов (Word, Excel, PowerPoint) — existing

### Active

**Поиск в интернете:**
- [ ] Автоматический поиск при нехватке знаний у AI
- [ ] Явный поиск по команде пользователя
- [ ] Анализ результатов поиска
- [ ] Ответы с указанием источников

**Управление компьютером:**
- [ ] Запуск программ (Chrome, VS Code, Word и т.д.)
- [ ] Открытие файлов и папок
- [ ] Выполнение команд Windows (cmd, PowerShell)
- [ ] Управление окнами (свернуть, развернуть, переключить)
- [ ] Управление мультимедиа (воспроизведение, пауза, громкость)
- [ ] Включение/выключение компьютера

**Рефакторинг кодовой базы:**
- [ ] Разбить монолитный файл на модули (managers/, core/, integrations/)
- [ ] Переместить API ключи в .env файл
- [ ] Добавить credentials.json в .gitignore
- [ ] Ротировать exposed API keys

**Тестирование:**
- [ ] Настроить pytest
- [ ] Unit тесты для менеджеров (Office, Weather, Calendar)
- [ ] Unit тесты для новых модулей (Search, PC Control)
- [ ] Моки для внешних API

### Out of Scope

- Telegram интеграция — v2 (после базовых возможностей)
- Голосовой ввод/вывод (speech-to-text, text-to-speech) — v2
- Веб UI интерфейс — v2
- Мультиюзерность — v2+
- Мобильное приложение — v3+

## Context

**Текущее состояние:**
- Работающий прототип на Python 3.8+
- Монолитный файл jarvis_assistant.py (929 строк)
- Интеграции: OmniRoute (Claude AI), WeatherAPI, Google Calendar API, Office (python-docx, openpyxl, python-pptx)
- Консольный REPL интерфейс
- Windows-ориентированный (UTF-8 encoding fixes, batch launcher)

**Проблемы безопасности:**
- API ключи hardcoded в коде (OmniRoute, WeatherAPI)
- credentials.json не в .gitignore
- Ключи exposed в git history

**Технический долг:**
- Нет модульной структуры
- Нет автоматических тестов
- Нет логирования
- Unbounded memory growth (conversation history)
- Нет error recovery для API failures

**Целевая аудитория:**
- Основной пользователь: автор проекта
- Возможное расширение: поделиться с другими пользователями

## Constraints

- **Платформа**: Windows 10/11 (primary), Linux/macOS (secondary)
- **Язык**: Python 3.8+
- **AI модель**: Claude через OmniRoute (localhost:20128)
- **Интерфейс**: Консольный REPL (v1), Telegram + голос + веб UI (v2+)
- **Безопасность**: Переместить секреты в .env, ротировать exposed keys
- **Архитектура**: Модульная структура (managers/, core/, integrations/)
- **Тестирование**: pytest с unit тестами для критичных компонентов

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Модульная структура вместо монолита | Проще тестировать, расширять, поддерживать | — Pending |
| Поиск в интернете как первая новая фича | Расширяет возможности AI, часто нужен | — Pending |
| Управление ПК как вторая фича | Core value проекта, критично для автоматизации | — Pending |
| Консольный интерфейс в v1 | Работает сейчас, не отвлекает от основных фич | — Pending |
| Telegram и голос отложены на v2 | Сначала базовые возможности, потом интерфейсы | — Pending |
| Добавить автотесты в v1 | Критично для надёжности управления ПК и поиска | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-05-08 after initialization*
