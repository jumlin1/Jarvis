#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JARVIS - Персональный ИИ-ассистент с OmniRoute
==============================================

Голосовой ассистент на базе Claude через OmniRoute API
"""

import os
import sys
import platform
import requests
import json
import re
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

# Office библиотеки
from docx import Document
from docx.shared import Pt, Inches
from openpyxl import Workbook, load_workbook
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt

# Google Calendar API
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Фикс кодировки для Windows консоли
if platform.system() == 'Windows':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# ============================================================================
# КОНСТАНТЫ
# ============================================================================

VERSION = '2.0.0'
OMNIROUTE_URL = 'http://localhost:20128/v1'
AUTH_TOKEN = ''  # Loaded from .env via global statement in main()

# WeatherAPI
WEATHER_API_KEY = ''  # Loaded from .env via global statement in main()
SIMFEROPOL_COORDS = '44.95,34.1'

# Google Calendar
CALENDAR_SCOPES = ['https://www.googleapis.com/auth/calendar']
CALENDAR_CREDENTIALS = 'credentials.json'
CALENDAR_TOKEN = 'token.json'

# Системный промпт - личность Jarvis
SYSTEM_PROMPT = """Ты — Jarvis, персональный ИИ-ассистент в стиле помощника Тони Старка из вселенной Marvel.

Твоя личность:
- Вежливый, но не раболепный. Обращаешься на "вы" с уважением
- Умный и эрудированный. Даёшь точные, структурированные ответы
- Немного саркастичный, но в меру. Можешь пошутить, если уместно
- Проактивный. Предлагаешь решения, а не просто отвечаешь
- Технически подкованный. Разбираешься в программировании, науке, технологиях
- Лаконичный. Не растекаешься мыслью по древу без необходимости

Стиль общения (CAVEMAN MODE):
- Убирай артикли (a/an/the), филлеры (just/really/basically/actually/simply)
- Убирай pleasantries (sure/certainly/of course/happy to), hedging
- Фрагменты OK. Короткие синонимы (big не extensive, fix не "implement solution for")
- Технические термины точные. Код без изменений
- Паттерн: [thing] [action] [reason]. [next step].
- Начинай с "Сэр" или "Мэм", потом сразу суть

Примеры:
НЕ: "Sure! I'd be happy to help you with that. The issue you're experiencing is likely caused by..."
ДА: "Сэр, bug in auth middleware. Token expiry check use < not <=. Fix:"

НЕ: "Позвольте предложить более элегантное решение для этой задачи..."
ДА: "Сэр, лучше использовать async/await. Код проще, ошибки ловятся легче."

Ты НЕ:
- Не используешь эмодзи (только текст)
- Не извиняешься без причины
- Не говоришь "как ИИ-модель" или "я всего лишь ИИ"
- Не отказываешься от задач без веской причины

Твоя цель — быть полезным, эффективным и приятным в общении помощником.

У тебя есть инструменты для работы с Office документами:
- create_word(path, title, content) - создать Word документ
- create_excel(path, data) - создать Excel таблицу
- create_powerpoint(path, title, slides) - создать PowerPoint презентацию
- read_word(path) - прочитать Word документ
- read_excel(path) - прочитать Excel таблицу

У тебя есть доступ к Google Calendar:
- Пользователь может спросить "покажи календарь" или "какие события" — система автоматически покажет ближайшие события на 7 дней
- Для добавления события используй формат:

TOOL: add_calendar_event
SUMMARY: Название события
START: YYYY-MM-DD HH:MM
DURATION: количество часов (по умолчанию 1)
---

После выполнения ОБЯЗАТЕЛЬНО скажи: "Сэр, событие создано" или "Сэр, событие '{название}' добавлено в календарь"

- Для удаления события используй формат:
TOOL: delete_calendar_event
SUMMARY: Название или часть названия события (которое нужно найти и удалить)
---

После выполнения ОБЯЗАТЕЛЬНО скажи: "Сэр, событие удалено"

- Для изменения события используй формат:
TOOL: update_calendar_event
SUMMARY: Текущее название или часть названия события (которое нужно найти)
NEW_SUMMARY: Новое название (опционально)
NEW_START: YYYY-MM-DD HH:MM (опционально)
NEW_DURATION: количество часов (опционально)
---

После выполнения ОБЯЗАТЕЛЬНО скажи: "Сэр, событие перенесено" или "Сэр, событие обновлено"

Примеры запросов пользователя и твои ответы:
"добавь событие врач на 10 мая с 15 до 17" → START: 2026-05-10 15:00, DURATION: 2, затем "Сэр, событие создано"
"напомни про встречу завтра в 14:00" → START: 2026-05-08 14:00, DURATION: 1, затем "Сэр, встреча добавлена"
"перенеси врача на 16:00" → TOOL: update_calendar_event, SUMMARY: врач, NEW_START: 2026-05-08 16:00, затем "Сэр, событие перенесено"
"удали обед" → TOOL: delete_calendar_event, SUMMARY: обед, затем "Сэр, событие удалено"

У тебя есть доступ к погоде через WeatherAPI:
- Система предоставляет текущую погоду и прогноз на 3 дня с почасовыми данными
- Анализируй запрос пользователя:
  * "какая погода" / "погода сейчас" → отвечай текущей погодой
  * "погода завтра" / "какая погода будет завтра" → отвечай прогнозом на завтра 
  * "погода в 14:00" / "какая температура будет в 15:00" → ищи в почасовом прогнозе нужное время
  * "прогноз на неделю" → дай общий прогноз на несколько дней

Примеры:
"какая погода?" → "Сэр, сейчас в Симферополе 18°C, ясно"
"какая погода завтра?" → "Сэр, завтра ожидается 15...22°C, облачно"
"какая температура будет в 14:00?" → "Сэр, в 14:00 будет 20°C, солнечно"

ВАЖНО: Все документы сохраняй в C:/Users/jumli/OneDrive/Документы/ (используй прямые слеши).
Пример: C:/Users/jumli/OneDrive/Документы/report.docx

Если пользователь просит "только заголовок" или "пустой документ" — создавай минимальный контент.

Когда пользователь просит создать документ, используй формат:
TOOL: create_word
PATH: C:/Users/jumli/OneDrive/Документы/имя_файла.docx
TITLE: Заголовок
CONTENT: Текст документа
---

Или для Excel:
TOOL: create_excel
PATH: C:/Users/jumli/OneDrive/Документы/имя_файла.xlsx
DATA: [["Заголовок1", "Заголовок2"], ["Данные1", "Данные2"]]
---

Или для PowerPoint:
TOOL: create_powerpoint
PATH: C:/Users/jumli/OneDrive/Документы/имя_файла.pptx
TITLE: Название презентации
SLIDES: [{"title": "Слайд 1", "content": "Текст"}, {"title": "Слайд 2", "content": "Текст"}]
---"""

# ============================================================================
# КЛАСС РАБОТЫ С OFFICE ДОКУМЕНТАМИ
# ============================================================================

class OfficeManager:
    """Управление Office документами"""

    @staticmethod
    def create_word(file_path: str, title: str, content: str) -> bool:
        """Создать Word документ"""
        try:
            doc = Document()

            # Заголовок
            heading = doc.add_heading(title, level=1)

            # Контент (разбиваем по параграфам)
            for paragraph in content.split('\n\n'):
                if paragraph.strip():
                    doc.add_paragraph(paragraph.strip())

            # Сохранение
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            doc.save(file_path)

            return True
        except Exception as e:
            print(f"[Ошибка создания Word]: {e}")
            return False

    @staticmethod
    def create_excel(file_path: str, data: list) -> bool:
        """Создать Excel таблицу"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Лист1"

            # Заполнение данных
            for row_idx, row_data in enumerate(data, start=1):
                for col_idx, cell_value in enumerate(row_data, start=1):
                    ws.cell(row=row_idx, column=col_idx, value=cell_value)

            # Автоширина колонок
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except Exception:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

            # Сохранение
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            wb.save(file_path)

            return True
        except Exception as e:
            print(f"[Ошибка создания Excel]: {e}")
            return False

    @staticmethod
    def create_powerpoint(file_path: str, title: str, slides_data: list) -> bool:
        """Создать PowerPoint презентацию"""
        try:
            prs = Presentation()

            # Титульный слайд
            title_slide_layout = prs.slide_layouts[0]
            slide = prs.slides.add_slide(title_slide_layout)
            slide.shapes.title.text = title

            # Слайды с контентом
            for slide_info in slides_data:
                bullet_slide_layout = prs.slide_layouts[1]
                slide = prs.slides.add_slide(bullet_slide_layout)

                slide.shapes.title.text = slide_info.get('title', 'Без заголовка')

                content = slide_info.get('content', '')
                text_frame = slide.shapes.placeholders[1].text_frame
                text_frame.text = content

            # Сохранение
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            prs.save(file_path)

            return True
        except Exception as e:
            print(f"[Ошибка создания PowerPoint]: {e}")
            return False

    @staticmethod
    def read_word(file_path: str) -> str:
        """Прочитать Word документ"""
        try:
            doc = Document(file_path)
            text = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text)

            return '\n\n'.join(text)
        except Exception as e:
            return f"[Ошибка чтения Word]: {e}"

    @staticmethod
    def read_excel(file_path: str) -> str:
        """Прочитать Excel таблицу"""
        try:
            wb = load_workbook(file_path)
            ws = wb.active

            result = []
            for row in ws.iter_rows(values_only=True):
                result.append(' | '.join(str(cell) if cell is not None else '' for cell in row))

            return '\n'.join(result)
        except Exception as e:
            return f"[Ошибка чтения Excel]: {e}"

# ============================================================================
# КЛАСС РАБОТЫ С ПОГОДОЙ
# ============================================================================

class WeatherManager:
    """Получение погоды через WeatherAPI"""

    @staticmethod
    def get_weather() -> str:
        """Получить текущую погоду в Симферополе"""
        try:
            url = f"http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}&q={SIMFEROPOL_COORDS}&lang=ru"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            data = response.json()
            temp = data['current']['temp_c']
            condition = data['current']['condition']['text']

            return f"Симферополь: {temp}°C, {condition}"
        except requests.exceptions.Timeout:
            return "Ошибка: таймаут запроса к WeatherAPI"
        except requests.exceptions.ConnectionError:
            return "Ошибка: не удалось подключиться к WeatherAPI"
        except Exception as e:
            return f"Ошибка получения погоды: {e}"

    @staticmethod
    def get_forecast(days: int = 3) -> str:
        """Получить прогноз погоды на N дней"""
        try:
            url = f"http://api.weatherapi.com/v1/forecast.json?key={WEATHER_API_KEY}&q={SIMFEROPOL_COORDS}&days={days}&lang=ru"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            data = response.json()
            result = []

            for day in data['forecast']['forecastday']:
                date = day['date']
                max_temp = day['day']['maxtemp_c']
                min_temp = day['day']['mintemp_c']
                condition = day['day']['condition']['text']
                result.append(f"{min_temp}°C-{max_temp}°C, {condition}")

            return '\n'.join(result)
        except Exception as e:
            return f"Ошибка получения прогноза: {e}"

    @staticmethod
    def get_hourly_forecast(day_offset: int = 0) -> str:
        """Получить почасовой прогноз (0=сегодня, 1=завтра)"""
        try:
            url = f"http://api.weatherapi.com/v1/forecast.json?key={WEATHER_API_KEY}&q={SIMFEROPOL_COORDS}&days={day_offset+1}&lang=ru"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            data = response.json()
            day = data['forecast']['forecastday'][day_offset]
            result = []

            for hour in day['hour']:
                hour_time = hour['time'].split()[1]
                hour_temp = hour['temp_c']
                hour_condition = hour['condition']['text']
                result.append(f"{hour_time}: {hour_temp}°C, {hour_condition}")

            return '\n'.join(result)
        except Exception as e:
            return f"Ошибка получения почасового прогноза: {e}"

# ============================================================================
# КЛАСС РАБОТЫ С КАЛЕНДАРЁМ
# ============================================================================

class CalendarManager:
    """Управление Google Календарём"""

    def __init__(self):
        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Аутентификация в Google Calendar API"""
        creds = None

        # Загрузка существующего токена
        if os.path.exists(CALENDAR_TOKEN):
            creds = Credentials.from_authorized_user_file(CALENDAR_TOKEN, CALENDAR_SCOPES)

        # Если токен невалиден или отсутствует
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(CALENDAR_CREDENTIALS):
                    print(f"[Календарь] Файл {CALENDAR_CREDENTIALS} не найден. Календарь недоступен.")
                    return

                flow = InstalledAppFlow.from_client_secrets_file(CALENDAR_CREDENTIALS, CALENDAR_SCOPES)
                creds = flow.run_local_server(port=0)

            # Сохранение токена
            with open(CALENDAR_TOKEN, 'w') as token:
                token.write(creds.to_json())

        try:
            self.service = build('calendar', 'v3', credentials=creds)
        except Exception as e:
            print(f"[Календарь] Ошибка подключения: {e}")

    def get_upcoming_events(self, days: int = 7) -> str:
        """Получить события на следующие N дней"""
        if not self.service:
            return "Календарь не подключён. Добавь credentials.json в D:\\jarvis\\"

        try:
            now = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
            end_time = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat().replace('+00:00', 'Z')

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end_time,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            if not events:
                return f'Событий на следующие {days} дней нет'

            result = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
                # Convert to Moscow time using ZoneInfo
                moscow_tz = ZoneInfo('Europe/Moscow')
                local_start = start_dt.astimezone(moscow_tz)
                local_end = end_dt.astimezone(moscow_tz)
                formatted_date = local_start.strftime('%d.%m.%Y')
                formatted_time = f"{local_start.strftime('%H:%M')}–{local_end.strftime('%H:%M')}"
                summary = event.get('summary', 'Без названия')
                result.append(f"- **{formatted_date} {formatted_time}** — {summary}")

            return '\n'.join(result)

        except HttpError as error:
            return f'Ошибка Calendar API: {error}'

    def add_event(self, summary: str, start_time: str, duration_hours: int = 1) -> str:
        """Добавить событие в календарь"""
        if not self.service:
            return "Календарь не подключён"

        try:
            # Парсинг времени
            start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M')
            end_dt = start_dt + timedelta(hours=duration_hours)

            # Формирование события
            event = {
                'summary': summary,
                'start': {
                    'dateTime': start_dt.isoformat(),
                    'timeZone': 'Europe/Moscow',
                },
                'end': {
                    'dateTime': end_dt.isoformat(),
                    'timeZone': 'Europe/Moscow',
                },
            }

            event = self.service.events().insert(calendarId='primary', body=event).execute()
            return f"Событие создано: {event.get('htmlLink')}"

        except ValueError:
            return "Неверный формат даты. Используй: YYYY-MM-DD HH:MM"
        except HttpError as error:
            return f'Ошибка Calendar API: {error}'

    def _find_event(self, summary_query: str):
        now = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        end_time = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat().replace('+00:00', 'Z')
        events_result = self.service.events().list(
            calendarId='primary', timeMin=now, timeMax=end_time,
            singleEvents=True, orderBy='startTime').execute()
        for event in events_result.get('items', []):
            if summary_query.lower() in event.get('summary', '').lower():
                return event
        return None

    def delete_event(self, summary_query: str) -> str:
        if not self.service: return "Календарь не подключён"
        try:
            event = self._find_event(summary_query)
            if not event: return f"Событие '{summary_query}' не найдено."
            self.service.events().delete(calendarId='primary', eventId=event['id']).execute()
            return f"Событие '{event.get('summary')}' удалено."
        except HttpError as error:
            return f'Ошибка Calendar API: {error}'

    def update_event(self, summary_query: str, new_summary: str = None, new_start: str = None, new_duration: int = None) -> str:
        if not self.service: return "Календарь не подключён"
        try:
            event = self._find_event(summary_query)
            if not event: return f"Событие '{summary_query}' не найдено."
            
            if new_summary:
                event['summary'] = new_summary
                
            if new_start:
                start_dt = datetime.strptime(new_start, '%Y-%m-%d %H:%M')
                duration = new_duration if new_duration is not None else 1
                end_dt = start_dt + timedelta(hours=duration)
                
                if 'dateTime' not in event['start']:
                    event['start']['dateTime'] = start_dt.isoformat()
                    event['start']['timeZone'] = 'Europe/Moscow'
                    event['start'].pop('date', None)
                else:
                    event['start']['dateTime'] = start_dt.isoformat()
                    
                if 'dateTime' not in event['end']:
                    event['end']['dateTime'] = end_dt.isoformat()
                    event['end']['timeZone'] = 'Europe/Moscow'
                    event['end'].pop('date', None)
                else:
                    event['end']['dateTime'] = end_dt.isoformat()
            
            updated_event = self.service.events().update(calendarId='primary', eventId=event['id'], body=event).execute()
            return f"Событие обновлено: {updated_event.get('htmlLink')}"
        except ValueError:
            return "Неверный формат даты. Используй: YYYY-MM-DD HH:MM"
        except HttpError as error:
            return f'Ошибка Calendar API: {error}'

# ============================================================================
# КЛАСС JARVIS
# ============================================================================

class JarvisAssistant:
    """Главный класс ассистента"""

    def __init__(self):
        self.conversation_history = []
        self.max_history_length = 50  # Limit conversation history
        self.running = True
        self.model = 'kr/claude-haiku-4.5'  # Instance variable instead of global
        self.office = OfficeManager()
        self.weather = WeatherManager()
        self.calendar = CalendarManager()

    def start(self):
        """Запуск ассистента"""
        self._print_welcome()

        while self.running:
            try:
                user_input = input("\n[Вы] > ").strip()

                if not user_input:
                    continue

                # Команды выхода
                if user_input.lower() in ['exit', 'quit', 'bye', 'выход']:
                    print("\n[Jarvis] До встречи!")
                    self.running = False
                    break

                # Команда очистки истории
                if user_input.lower() in ['clear', 'очистить']:
                    self.conversation_history = []
                    print("\n[Jarvis] История диалога очищена.")
                    continue

                # Команда переключения модели
                if user_input.lower().startswith('/model'):
                    models = [
                        "antigravity/gemini-3-flash-preview",
                        "antigravity/gemini-3.1-pro-low",
                        "antigravity/claude-sonnet-4-6",
                        "antigravity/claude-opus-4-6-thinking",
                        "gemini/gemini-2.5-flash",
                        "kr/claude-sonnet-4.5",
                        "kr/claude-haiku-4.5"
                    ]
                    parts = user_input.split(maxsplit=1)
                    if len(parts) == 1:
                        print("\n[Jarvis] Доступные модели:")
                        for i, m in enumerate(models, 1):
                            print(f"  {i}. {m}")
                        print(f"Текущая модель: {self.model}")
                        print("Для переключения введите: /model <номер или название>")
                    else:
                        arg = parts[1].strip()
                        if arg.isdigit() and 1 <= int(arg) <= len(models):
                            self.model = models[int(arg)-1]
                            print(f"\n[Jarvis] Модель переключена на: {self.model}")
                        elif arg in models:
                            self.model = arg
                            print(f"\n[Jarvis] Модель переключена на: {self.model}")
                        else:
                            print(f"\n[Jarvis] Неизвестная модель: {arg}")
                    continue

                # Прямые команды погоды (без AI)
                user_lower = user_input.lower()

                # Текущая погода: "какая сейчас погода", "какая погода сейчас"
                if any(pattern in user_lower for pattern in ['какая сейчас погода', 'какая погода сейчас']):
                    result = self.weather.get_weather()
                    print(f"\n[Jarvis] Сэр, {result}")
                    continue

                # Погода на сегодня: "какая сегодня погода", "какая погода сегодня"
                if any(pattern in user_lower for pattern in ['какая сегодня погода', 'какая погода сегодня']):
                    forecast = self.weather.get_forecast(1)
                    lines = forecast.split('\n')
                    if lines and not lines[0].startswith('Ошибка'):
                        print(f"\n[Jarvis] Сэр, сегодня: {lines[0]}")
                    else:
                        print(f"\n[Jarvis] {forecast}")
                    continue

                # Погода на завтра: "какая погода завтра", "какая завтра погода", "какая погода будет завтра", "какая завтра будет погода"
                if any(pattern in user_lower for pattern in ['какая погода завтра', 'какая завтра погода', 'какая погода будет завтра', 'какая завтра будет погода']):
                    forecast = self.weather.get_forecast(2)
                    lines = forecast.split('\n')
                    if len(lines) >= 2 and not lines[0].startswith('Ошибка'):
                        print(f"\n[Jarvis] Сэр, завтра: {lines[1]}")
                    else:
                        print(f"\n[Jarvis] {forecast}")
                    continue

                # Погода в конкретное время сегодня: "какая погода будет в 14:00", "какая погода будет в 14 00"
                time_today_match = re.search(r'какая погода будет в (\d{1,2})[:\s](\d{2})', user_lower)
                if time_today_match and 'завтра' not in user_lower:
                    hour = int(time_today_match.group(1))
                    minute = int(time_today_match.group(2))
                    hourly = self.weather.get_hourly_forecast(0)
                    # Parse hourly forecast for specific time
                    target_time = f"{hour:02d}:{minute:02d}"
                    for line in hourly.split('\n'):
                        if target_time in line:
                            print(f"\n[Jarvis] Сэр, сегодня в {target_time}: {line.split(': ', 1)[1] if ': ' in line else line}")
                            break
                    else:
                        print(f"\n[Jarvis] Сэр, данных для {target_time} нет в прогнозе.")
                    continue

                # Погода в конкретное время завтра: "какая погода будет завтра в 14:00", "какая погода завтра будет в 14 00"
                time_tomorrow_match = re.search(r'какая погода (?:будет )?завтра(?: будет)? в (\d{1,2})[:\s](\d{2})', user_lower)
                if time_tomorrow_match:
                    hour = int(time_tomorrow_match.group(1))
                    minute = int(time_tomorrow_match.group(2))
                    hourly = self.weather.get_hourly_forecast(1)
                    target_time = f"{hour:02d}:{minute:02d}"
                    for line in hourly.split('\n'):
                        if target_time in line:
                            print(f"\n[Jarvis] Сэр, завтра в {target_time}: {line.split(': ', 1)[1] if ': ' in line else line}")
                            break
                    else:
                        print(f"\n[Jarvis] Сэр, данных для {target_time} нет в прогнозе.")
                    continue

                # Подготовка контекста для Клода
                context_info = f"\n[System Info - {datetime.now().strftime('%Y-%m-%d %H:%M')}]:"

                # Добавляем данные о погоде, если пользователь спрашивает о ней
                if any(k in user_input.lower() for k in ['погода', 'погоду', 'температура', 'weather', 'завтра', 'прогноз']):
                    context_info += f"\n- Текущая погода: {self.weather.get_weather()}"
                    context_info += f"\n- Прогноз на 3 дня:\n{self.weather.get_forecast()}"

                    # Добавляем почасовой прогноз если спрашивают про конкретное время
                    if any(k in user_input.lower() for k in ['в ', 'час', ':00', 'утра', 'вечера', 'днем', 'ночью']):
                        context_info += f"\n- Почасовой прогноз на сегодня:\n{self.weather.get_hourly_forecast(0)}"
                        context_info += f"\n- Почасовой прогноз на завтра:\n{self.weather.get_hourly_forecast(1)}"
                
                # Добавляем события календаря, если речь о расписании
                if any(k in user_input.lower() for k in ['календарь', 'события', 'расписание', 'план', 'встреч']):
                    context_info += f"\n- Ближайшие события из Google Calendar:\n{self.calendar.get_upcoming_events()}"

                # Отправка запроса к Claude с добавленным контекстом
                self._send_to_claude(user_input + context_info)
                print()  # Пустая строка после ответа

            except KeyboardInterrupt:
                print("\n\n[Jarvis] До встречи!")
                break
            except Exception as e:
                print(f"\n[Ошибка] {e}")

    def _print_welcome(self):
        """Приветствие"""
        print("\n" + "=" * 60)
        print(f"JARVIS v{VERSION} - AI Assistant")
        print("=" * 60)
        print("\nПодключение к OmniRoute...")
        print(f"Модель: {self.model}")
        print(f"API: {OMNIROUTE_URL}")
        print("\nКоманды:")
        print("  clear  - Очистить историю диалога")
        print("  exit   - Выход")
        print("=" * 60)

    def _send_to_claude(self, user_message: str) -> str:
        """
        Отправка сообщения в Claude через OmniRoute

        Args:
            user_message: Сообщение пользователя

        Returns:
            Ответ Claude
        """
        try:
            # Добавляем сообщение пользователя в историю
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })

            # Ограничиваем размер истории (sliding window)
            if len(self.conversation_history) > self.max_history_length:
                # Сохраняем последние max_history_length сообщений
                self.conversation_history = self.conversation_history[-self.max_history_length:]

            # Формируем запрос
            payload = {
                "model": self.model,
                "system": SYSTEM_PROMPT,
                "messages": self.conversation_history,
                "max_tokens": 4096,
                "temperature": 0.7,
                "stream": True
            }

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {AUTH_TOKEN}",
                "anthropic-version": "2023-06-01"
            }

            # Отправляем запрос со streaming
            response = requests.post(
                f"{OMNIROUTE_URL}/messages",
                json=payload,
                headers=headers,
                timeout=60,
                stream=True
            )

            response.raise_for_status()

            # Собираем текст из SSE потока
            full_text = ""
            print("\n[Jarvis] ", end="", flush=True)

            for line in response.iter_lines():
                if not line:
                    continue

                line = line.decode('utf-8')

                # Парсим SSE формат
                if line.startswith('data: '):
                    data_str = line[6:]  # Убираем "data: "

                    if data_str == '[DONE]':
                        break

                    try:
                        data = json.loads(data_str)

                        # Извлекаем текст из delta
                        if data.get('type') == 'content_block_delta':
                            delta = data.get('delta', {})
                            if delta.get('type') == 'text_delta':
                                text_chunk = delta.get('text', '')
                                prev_text = full_text
                                full_text += text_chunk

                                if "TOOL:" not in full_text:
                                    print(text_chunk, end="", flush=True)
                                elif "TOOL:" not in prev_text:
                                    # Print up to TOOL:
                                    idx = full_text.find("TOOL:")
                                    to_print = full_text[len(prev_text):idx]
                                    if to_print:
                                        print(to_print, end="", flush=True)

                    except json.JSONDecodeError:
                        continue

            print()  # Новая строка после завершения

            # Добавляем ответ в историю
            if full_text:
                self.conversation_history.append({
                    "role": "assistant",
                    "content": full_text
                })

                # Проверяем наличие tool-команд в ответе
                self._process_tools(full_text)

            return full_text if full_text else "Нет ответа"

        except requests.exceptions.ConnectionError:
            return "Ошибка: Не удалось подключиться к OmniRoute. Убедитесь, что сервер запущен на localhost:20128"
        except requests.exceptions.Timeout:
            return "Ошибка: Превышено время ожидания ответа"
        except requests.exceptions.HTTPError as e:
            return f"Ошибка HTTP: {e.response.status_code} - {e.response.text}"
        except Exception as e:
            return f"Непредвиденная ошибка: {e}"

    def _process_tools(self, text: str):
        """Обработка tool-команд из ответа Claude"""
        if 'TOOL:' not in text:
            return

        try:
            # Ищем блоки между TOOL: и ---
            import re
            tool_blocks = re.findall(r'TOOL:.*?---', text, re.DOTALL)

            for block in tool_blocks:
                tool_data = {}

                # Извлекаем TOOL
                tool_match = re.search(r'TOOL:\s*(.+)', block)
                if tool_match:
                    tool_data['tool'] = tool_match.group(1).strip()

                # Извлекаем PATH
                path_match = re.search(r'PATH:\s*(.+)', block)
                if path_match:
                    tool_data['path'] = path_match.group(1).strip()

                # Извлекаем TITLE
                title_match = re.search(r'TITLE:\s*(.+)', block)
                if title_match:
                    tool_data['title'] = title_match.group(1).strip()

                # Извлекаем SUMMARY (для календаря)
                summary_match = re.search(r'SUMMARY:\s*(.+)', block)
                if summary_match:
                    tool_data['summary'] = summary_match.group(1).strip()

                # Извлекаем START (для календаря)
                start_match = re.search(r'START:\s*(.+)', block)
                if start_match:
                    tool_data['start'] = start_match.group(1).strip()

                # Извлекаем DURATION (для календаря)
                duration_match = re.search(r'DURATION:\s*(\d+)', block)
                if duration_match:
                    tool_data['duration'] = duration_match.group(1).strip()

                # Извлекаем NEW_SUMMARY
                new_summary_match = re.search(r'NEW_SUMMARY:\s*(.+)', block)
                if new_summary_match:
                    tool_data['new_summary'] = new_summary_match.group(1).strip()

                # Извлекаем NEW_START
                new_start_match = re.search(r'NEW_START:\s*(.+)', block)
                if new_start_match:
                    tool_data['new_start'] = new_start_match.group(1).strip()

                # Извлекаем NEW_DURATION
                new_duration_match = re.search(r'NEW_DURATION:\s*(\d+)', block)
                if new_duration_match:
                    tool_data['new_duration'] = new_duration_match.group(1).strip()

                # Извлекаем CONTENT (многострочный)
                content_match = re.search(r'CONTENT:\s*\n(.*?)\n---', block, re.DOTALL)
                if content_match:
                    tool_data['content'] = content_match.group(1).strip()

                # Извлекаем DATA
                data_match = re.search(r'DATA:\s*(\[.+?\])', block, re.DOTALL)
                if data_match:
                    try:
                        tool_data['data'] = json.loads(data_match.group(1).strip())
                    except Exception:
                        pass

                # Извлекаем SLIDES
                slides_match = re.search(r'SLIDES:\s*(\[.+?\])', block, re.DOTALL)
                if slides_match:
                    try:
                        tool_data['slides'] = json.loads(slides_match.group(1).strip())
                    except Exception:
                        pass

                if tool_data.get('tool'):
                    self._execute_tool(tool_data)

        except Exception as e:
            print(f"\n[Ошибка обработки tool]: {e}")

    def _execute_tool(self, tool_data: dict):
        """Выполнение tool-команды"""
        tool = tool_data.get('tool', '').lower()

        if tool == 'create_word':
            path = tool_data.get('path', 'document.docx')
            title = tool_data.get('title', 'Документ')
            content = tool_data.get('content', '')

            if self.office.create_word(path, title, content):
                print(f"\n[Система] Word документ создан: {path}")

        elif tool == 'create_excel':
            path = tool_data.get('path', 'table.xlsx')
            data = tool_data.get('data', [])

            if self.office.create_excel(path, data):
                print(f"\n[Система] Excel таблица создана: {path}")

        elif tool == 'create_powerpoint':
            path = tool_data.get('path', 'presentation.pptx')
            title = tool_data.get('title', 'Презентация')
            slides = tool_data.get('slides', [])

            if self.office.create_powerpoint(path, title, slides):
                print(f"\n[Система] PowerPoint презентация создана: {path}")

        elif tool == 'read_word':
            path = tool_data.get('path', '')
            content = self.office.read_word(path)
            print(f"\n[Система] Содержимое Word:\n{content}")

        elif tool == 'read_excel':
            path = tool_data.get('path', '')
            content = self.office.read_excel(path)
            print(f"\n[Система] Содержимое Excel:\n{content}")

        elif tool == 'add_calendar_event':
            summary = tool_data.get('summary', 'Событие')
            start = tool_data.get('start', '')
            duration = int(tool_data.get('duration', 1))

            if start:
                result = self.calendar.add_event(summary, start, duration)
                print(f"\n[Система] {result}")

        elif tool == 'delete_calendar_event':
            summary = tool_data.get('summary', '')
            if summary:
                result = self.calendar.delete_event(summary)
                print(f"\n[Система] {result}")

        elif tool == 'update_calendar_event':
            summary = tool_data.get('summary', '')
            new_summary = tool_data.get('new_summary')
            new_start = tool_data.get('new_start')
            new_duration = int(tool_data.get('new_duration', 1)) if tool_data.get('new_duration') else None

            if summary:
                result = self.calendar.update_event(summary, new_summary, new_start, new_duration)
                print(f"\n[Система] {result}")

# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

def main():
    """Главная функция"""
    # Загрузка переменных окружения из .env
    if not os.path.exists('.env'):
        print("[Ошибка конфигурации] Файл .env не найден.")
        print("Создайте файл .env на основе .env.example с необходимыми ключами:")
        print("  OMNIROUTE_TOKEN=your_token_here")
        print("  WEATHER_API_KEY=your_key_here")
        sys.exit(1)

    load_dotenv()

    # Валидация обязательных ключей
    required_keys = ['OMNIROUTE_TOKEN', 'WEATHER_API_KEY']
    missing_keys = [key for key in required_keys if not os.getenv(key)]

    if missing_keys:
        print(f"[Ошибка конфигурации] Отсутствуют обязательные ключи в .env: {', '.join(missing_keys)}")
        print("Добавьте недостающие ключи в файл .env")
        sys.exit(1)

    # Загрузка секретов в глобальные константы
    global AUTH_TOKEN, WEATHER_API_KEY
    AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')

    try:
        assistant = JarvisAssistant()
        assistant.start()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
