---
status: testing
phase: 01-web-ui-interface
source: [01-SUMMARY.md]
started: 2026-05-10T19:17:46Z
updated: 2026-05-10T19:17:46Z
---

## Current Test

number: 1
name: Cold Start Smoke Test
expected: |
  Убить все запущенные процессы (Next.js dev server, Python backend). Очистить временные файлы (.next/, node_modules/.cache/). Запустить приложение с нуля:
  1. `cd frontend && npm run dev` — Next.js стартует без ошибок
  2. `python backend/main.py` — FastAPI стартует на порту 8000
  3. Открыть http://localhost:3000 — страница загружается, нет ошибок в консоли
awaiting: user response

## Tests

### 1. Cold Start Smoke Test
expected: Убить все запущенные процессы (Next.js dev server, Python backend). Очистить временные файлы (.next/, node_modules/.cache/). Запустить приложение с нуля: 1. `cd frontend && npm run dev` — Next.js стартует без ошибок 2. `python backend/main.py` — FastAPI стартует на порту 8000 3. Открыть http://localhost:3000 — страница загружается, нет ошибок в консоли
result: [pending]

### 2. Spatial UI Design System
expected: Открыть http://localhost:3000. Проверить визуальный стиль: цвета (#0891B2 primary, #22D3EE secondary), шрифт Inter, glassmorphism эффекты (полупрозрачные блоки с размытием фона)
result: [pending]

### 3. 3D Animated Sphere
expected: На главной странице в центре рендерится 3D сфера. Сфера вращается плавно, анимированный градиент (cyan → secondary), пульсирует при изменении статуса
result: [pending]

### 4. WebSocket Connection
expected: В правом верхнем углу индикатор подключения. При запущенном Python backend показывает "Подключено" (зеленая точка). При остановленном backend — "Отключено" или "Ошибка" (красная точка)
result: [pending]

### 5. AI Prompt Box
expected: Внизу страницы prompt box с glassmorphism стилем. Можно вводить текст, textarea автоматически расширяется при многострочном вводе. Enter отправляет сообщение, Shift+Enter — новая строка. Кнопка Send справа
result: [pending]

### 6. Chat Message Display
expected: После отправки сообщения через prompt box, сообщение появляется в chat area (между сферой и prompt box). Сообщения пользователя справа, ответы Jarvis слева. Glassmorphism стиль для message bubbles
result: [pending]

### 7. WebSocket Echo Response
expected: Отправить сообщение "test". Backend должен вернуть echo: "Received: test". Ответ появляется в chat area как сообщение от Jarvis
result: [pending]

### 8. System Status Widget
expected: В левом верхнем углу виджет с CPU и RAM метриками. Прогресс-бары обновляются каждые 2 секунды (mock data — случайные значения 0-100%). Glassmorphism стиль
result: [pending]

### 9. Connection Status Indicator
expected: Индикатор в правом верхнем углу меняет цвет и текст в зависимости от статуса WebSocket: зеленый "Подключено" (connected), желтый "Подключение..." (connecting), красный "Ошибка" (error), серый "Отключено" (disconnected)
result: [pending]

## Summary

total: 9
passed: 0
issues: 0
pending: 9
skipped: 0
blocked: 0

## Gaps
