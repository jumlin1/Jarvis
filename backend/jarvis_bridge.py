"""
Bridge between FastAPI WebSocket and jarvis_assistant.py
Handles streaming responses from OmniRoute to frontend
"""

import os
import sys
import json
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for jarvis_assistant imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from jarvis_assistant import (
    OMNIROUTE_URL,
    SYSTEM_PROMPT,
    WeatherManager,
    CalendarManager,
    OfficeManager
)

# Load environment variables
load_dotenv()
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN', '')
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')

# Update jarvis_assistant globals
import jarvis_assistant
jarvis_assistant.WEATHER_API_KEY = WEATHER_API_KEY

class JarvisBridge:
    """Bridge between WebSocket and Jarvis core"""

    def __init__(self, model: str = "kr/claude-sonnet-4.5"):
        self.model = model
        self.conversation_history = []
        self.max_history_length = 50

        # Initialize managers (lazy for calendar to avoid blocking)
        self.weather = WeatherManager()
        self._calendar = None
        self.office = OfficeManager()

    @property
    def calendar(self):
        """Lazy calendar initialization"""
        if self._calendar is None:
            try:
                self._calendar = CalendarManager()
            except Exception as e:
                print(f"[Bridge] Calendar unavailable: {e}")
                # Return mock calendar that returns error messages
                class MockCalendar:
                    def get_upcoming_events(self, days=7):
                        return "Календарь недоступен (токен истёк)"
                self._calendar = MockCalendar()
        return self._calendar

    async def process_message(self, user_message: str, websocket):
        """
        Process user message and stream response back via WebSocket

        Args:
            user_message: User input
            websocket: FastAPI WebSocket connection
        """
        try:
            # Check for direct weather commands (bypass AI)
            user_lower = user_message.lower()

            print(f"[Bridge] Checking weather commands for: {user_lower[:50]}", flush=True)

            # Текущая погода: "какая сейчас погода", "какая погода сейчас"
            if any(pattern in user_lower for pattern in ['какая сейчас погода', 'какая погода сейчас']):
                print(f"[Bridge] Matched: current weather", flush=True)
                result = self.weather.get_weather()
                print(f"[Bridge] Weather result: {result[:100]}", flush=True)
                try:
                    response = {
                        "type": "complete",
                        "content": f"Сэр, {result}",
                        "timestamp": datetime.now().isoformat()
                    }
                    print(f"[Bridge] Sending response: {response}", flush=True)
                    await websocket.send_json(response)
                    print(f"[Bridge] Response sent successfully", flush=True)
                except Exception as e:
                    print(f"[Bridge] Error sending response: {e}", flush=True)
                    raise
                return

            # Погода на сегодня: "какая сегодня погода", "какая погода сегодня"
            if any(pattern in user_lower for pattern in ['какая сегодня погода', 'какая погода сегодня']):
                forecast = self.weather.get_forecast(1)
                lines = forecast.split('\n')
                if lines and not lines[0].startswith('Ошибка'):
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, сегодня: {lines[0]}",
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, {forecast}",
                        "timestamp": datetime.now().isoformat()
                    })
                return

            # Погода на завтра: "какая погода завтра", "какая завтра погода"
            if any(pattern in user_lower for pattern in ['какая погода завтра', 'какая завтра погода', 'какая погода будет завтра', 'какая завтра будет погода']):
                forecast = self.weather.get_forecast(2)
                lines = forecast.split('\n')
                if len(lines) >= 2 and not lines[0].startswith('Ошибка'):
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, завтра: {lines[1]}",
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, {forecast}",
                        "timestamp": datetime.now().isoformat()
                    })
                return

            # Погода в конкретное время сегодня: "какая погода будет в 14:00"
            import re
            time_today_match = re.search(r'какая погода будет в (\d{1,2})[:\s](\d{2})', user_lower)
            if time_today_match and 'завтра' not in user_lower:
                hour = int(time_today_match.group(1))
                minute = int(time_today_match.group(2))
                hourly = self.weather.get_hourly_forecast(0)
                target_time = f"{hour:02d}:{minute:02d}"
                found = False
                for line in hourly.split('\n'):
                    if target_time in line:
                        content = line.split(': ', 1)[1] if ': ' in line else line
                        await websocket.send_json({
                            "type": "complete",
                            "content": f"Сэр, сегодня в {target_time}: {content}",
                            "timestamp": datetime.now().isoformat()
                        })
                        found = True
                        break
                if not found:
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, данных для {target_time} нет в прогнозе.",
                        "timestamp": datetime.now().isoformat()
                    })
                return

            # Погода в конкретное время завтра: "какая погода будет завтра в 14:00"
            time_tomorrow_match = re.search(r'какая погода (?:будет )?завтра(?: будет)? в (\d{1,2})[:\s](\d{2})', user_lower)
            if time_tomorrow_match:
                hour = int(time_tomorrow_match.group(1))
                minute = int(time_tomorrow_match.group(2))
                hourly = self.weather.get_hourly_forecast(1)
                target_time = f"{hour:02d}:{minute:02d}"
                found = False
                for line in hourly.split('\n'):
                    if target_time in line:
                        content = line.split(': ', 1)[1] if ': ' in line else line
                        await websocket.send_json({
                            "type": "complete",
                            "content": f"Сэр, завтра в {target_time}: {content}",
                            "timestamp": datetime.now().isoformat()
                        })
                        found = True
                        break
                if not found:
                    await websocket.send_json({
                        "type": "complete",
                        "content": f"Сэр, данных для {target_time} нет в прогнозе.",
                        "timestamp": datetime.now().isoformat()
                    })
                return

            # Enrich context if needed
            context_info = self._enrich_context(user_message)
            full_message = user_message + context_info

            # Add to history
            self.conversation_history.append({
                "role": "user",
                "content": full_message
            })

            # Limit history size
            if len(self.conversation_history) > self.max_history_length:
                self.conversation_history = self.conversation_history[-self.max_history_length:]

            # Prepare request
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

            print(f"[Bridge] Sending to OmniRoute: model={self.model}, messages={len(self.conversation_history)}")

            # Stream response from OmniRoute
            response = requests.post(
                f"{OMNIROUTE_URL}/messages",
                json=payload,
                headers=headers,
                timeout=60,
                stream=True
            )

            print(f"[Bridge] Response status: {response.status_code}")
            response.raise_for_status()

            # Stream to WebSocket
            full_text = ""

            for line in response.iter_lines():
                if not line:
                    continue

                line = line.decode('utf-8')

                # Parse SSE format
                if line.startswith('data: '):
                    data_str = line[6:]

                    if data_str == '[DONE]':
                        break

                    try:
                        data = json.loads(data_str)

                        # Extract text from delta
                        if data.get('type') == 'content_block_delta':
                            delta = data.get('delta', {})
                            if delta.get('type') == 'text_delta':
                                text_chunk = delta.get('text', '')
                                full_text += text_chunk

                                # Send chunk to frontend
                                await websocket.send_json({
                                    "type": "stream",
                                    "content": text_chunk,
                                    "timestamp": datetime.now().isoformat()
                                })

                    except json.JSONDecodeError:
                        continue

            # Send completion signal
            await websocket.send_json({
                "type": "complete",
                "content": full_text,
                "timestamp": datetime.now().isoformat()
            })

            # Add to history
            if full_text:
                self.conversation_history.append({
                    "role": "assistant",
                    "content": full_text
                })

                # Process TOOL commands
                await self._process_tools(full_text, websocket)

            return full_text

        except requests.exceptions.ConnectionError:
            error_msg = "Ошибка: OmniRoute недоступен (localhost:20128)"
            await websocket.send_json({
                "type": "error",
                "content": error_msg,
                "timestamp": datetime.now().isoformat()
            })
            return error_msg

        except requests.exceptions.Timeout:
            error_msg = "Ошибка: Превышено время ожидания"
            await websocket.send_json({
                "type": "error",
                "content": error_msg,
                "timestamp": datetime.now().isoformat()
            })
            return error_msg

        except Exception as e:
            error_msg = f"Ошибка: {str(e)}"
            await websocket.send_json({
                "type": "error",
                "content": error_msg,
                "timestamp": datetime.now().isoformat()
            })
            return error_msg

    def _enrich_context(self, user_message: str) -> str:
        """Add weather/calendar context if relevant"""
        context_info = f"\n[System Info - {datetime.now().strftime('%Y-%m-%d %H:%M')}]:"

        user_lower = user_message.lower()

        # Weather context
        if any(k in user_lower for k in ['погода', 'погоду', 'температура', 'weather', 'завтра', 'прогноз']):
            try:
                context_info += f"\n- Текущая погода: {self.weather.get_weather()}"
                context_info += f"\n- Прогноз на 3 дня:\n{self.weather.get_forecast()}"

                if any(k in user_lower for k in ['в ', 'час', ':00', 'утра', 'вечера', 'днем', 'ночью']):
                    context_info += f"\n- Почасовой прогноз на сегодня:\n{self.weather.get_hourly_forecast(0)}"
                    context_info += f"\n- Почасовой прогноз на завтра:\n{self.weather.get_hourly_forecast(1)}"
            except Exception as e:
                context_info += f"\n- Погода недоступна: {e}"

        # Calendar context
        if any(k in user_lower for k in ['календарь', 'события', 'расписание', 'план', 'встреч']):
            try:
                context_info += f"\n- Ближайшие события из Google Calendar:\n{self.calendar.get_upcoming_events()}"
            except Exception as e:
                context_info += f"\n- Календарь недоступен: {e}"

        return context_info if len(context_info) > 100 else ""

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []

    def set_model(self, model: str):
        """Change AI model"""
        self.model = model

    async def _process_tools(self, text: str, websocket):
        """Process TOOL commands from Claude response"""
        if 'TOOL:' not in text:
            return

        try:
            import re
            # Match TOOL blocks with optional --- terminator
            tool_blocks = re.findall(r'TOOL:.*?(?:---|$)', text, re.DOTALL)

            print(f"[Bridge] Found {len(tool_blocks)} TOOL blocks", flush=True)

            for block in tool_blocks:
                print(f"[Bridge] Processing TOOL block:\n{block[:200]}...", flush=True)
                tool_data = {}

                # Extract TOOL
                tool_match = re.search(r'TOOL:\s*(.+)', block)
                if tool_match:
                    tool_data['tool'] = tool_match.group(1).strip()

                # Extract PATH
                path_match = re.search(r'PATH:\s*(.+)', block)
                if path_match:
                    tool_data['path'] = path_match.group(1).strip()

                # Extract TITLE
                title_match = re.search(r'TITLE:\s*(.+)', block)
                if title_match:
                    tool_data['title'] = title_match.group(1).strip()

                # Extract SUMMARY (for calendar)
                summary_match = re.search(r'SUMMARY:\s*(.+)', block)
                if summary_match:
                    tool_data['summary'] = summary_match.group(1).strip()

                # Extract START (for calendar)
                start_match = re.search(r'START:\s*(.+)', block)
                if start_match:
                    tool_data['start'] = start_match.group(1).strip()

                # Extract DURATION (for calendar)
                duration_match = re.search(r'DURATION:\s*(\d+)', block)
                if duration_match:
                    tool_data['duration'] = duration_match.group(1).strip()

                # Extract NEW_SUMMARY
                new_summary_match = re.search(r'NEW_SUMMARY:\s*(.+)', block)
                if new_summary_match:
                    tool_data['new_summary'] = new_summary_match.group(1).strip()

                # Extract NEW_START
                new_start_match = re.search(r'NEW_START:\s*(.+)', block)
                if new_start_match:
                    tool_data['new_start'] = new_start_match.group(1).strip()

                # Extract NEW_DURATION
                new_duration_match = re.search(r'NEW_DURATION:\s*(\d+)', block)
                if new_duration_match:
                    tool_data['new_duration'] = new_duration_match.group(1).strip()

                # Extract CONTENT (multiline or same line, --- optional)
                content_match = re.search(r'CONTENT:\s*(.*?)(?:\n---|$)', block, re.DOTALL)
                if content_match:
                    content = content_match.group(1).strip()
                    # Filter out standalone --- that got captured
                    if content and content != '---':
                        tool_data['content'] = content

                # Extract DATA
                data_match = re.search(r'DATA:\s*(\[.+?\])', block, re.DOTALL)
                if data_match:
                    try:
                        import json as json_lib
                        tool_data['data'] = json_lib.loads(data_match.group(1).strip())
                    except Exception:
                        pass

                # Extract SLIDES
                slides_match = re.search(r'SLIDES:\s*(\[.+?\])', block, re.DOTALL)
                if slides_match:
                    try:
                        import json as json_lib
                        tool_data['slides'] = json_lib.loads(slides_match.group(1).strip())
                    except Exception:
                        pass

                if tool_data.get('tool'):
                    print(f"[Bridge] Executing tool: {tool_data.get('tool')}", flush=True)
                    print(f"[Bridge] Tool data: path={tool_data.get('path')}, title={tool_data.get('title')}, content_len={len(tool_data.get('content', ''))}", flush=True)
                    await self._execute_tool(tool_data, websocket)

        except Exception as e:
            print(f"[Bridge] Tool processing error: {e}", flush=True)

    async def _execute_tool(self, tool_data: dict, websocket):
        """Execute TOOL command"""
        tool = tool_data.get('tool', '').lower()

        if tool == 'create_word':
            path = tool_data.get('path', 'document.docx')
            title = tool_data.get('title', 'Документ')
            content = tool_data.get('content', '')

            # Fallback: if content empty, generate minimal text
            if not content:
                print(f"[Bridge] WARNING: Empty content for create_word, using fallback", flush=True)
                content = f"Документ создан {datetime.now().strftime('%Y-%m-%d %H:%M')}"

            if self.office.create_word(path, title, content):
                await websocket.send_json({
                    "type": "status",
                    "content": f"Word документ создан: {path}",
                    "timestamp": datetime.now().isoformat()
                })

        elif tool == 'create_excel':
            path = tool_data.get('path', 'table.xlsx')
            data = tool_data.get('data', [])

            if self.office.create_excel(path, data):
                await websocket.send_json({
                    "type": "status",
                    "content": f"Excel таблица создана: {path}",
                    "timestamp": datetime.now().isoformat()
                })

        elif tool == 'create_powerpoint':
            path = tool_data.get('path', 'presentation.pptx')
            title = tool_data.get('title', 'Презентация')
            slides = tool_data.get('slides', [])

            if self.office.create_powerpoint(path, title, slides):
                await websocket.send_json({
                    "type": "status",
                    "content": f"PowerPoint презентация создана: {path}",
                    "timestamp": datetime.now().isoformat()
                })

        elif tool == 'read_word':
            path = tool_data.get('path', '')
            content = self.office.read_word(path)
            await websocket.send_json({
                "type": "status",
                "content": f"Содержимое Word:\n{content}",
                "timestamp": datetime.now().isoformat()
            })

        elif tool == 'read_excel':
            path = tool_data.get('path', '')
            content = self.office.read_excel(path)
            await websocket.send_json({
                "type": "status",
                "content": f"Содержимое Excel:\n{content}",
                "timestamp": datetime.now().isoformat()
            })

        elif tool == 'add_calendar_event':
            summary = tool_data.get('summary', 'Событие')
            start = tool_data.get('start', '')
            duration = int(tool_data.get('duration', 1))

            if start:
                result = self.calendar.add_event(summary, start, duration)
                await websocket.send_json({
                    "type": "status",
                    "content": result,
                    "timestamp": datetime.now().isoformat()
                })

        elif tool == 'delete_calendar_event':
            summary = tool_data.get('summary', '')
            if summary:
                result = self.calendar.delete_event(summary)
                await websocket.send_json({
                    "type": "status",
                    "content": result,
                    "timestamp": datetime.now().isoformat()
                })

        elif tool == 'update_calendar_event':
            summary = tool_data.get('summary', '')
            new_summary = tool_data.get('new_summary')
            new_start = tool_data.get('new_start')
            new_duration = int(tool_data.get('new_duration', 1)) if tool_data.get('new_duration') else None

            if summary:
                result = self.calendar.update_event(summary, new_summary, new_start, new_duration)
                await websocket.send_json({
                    "type": "status",
                    "content": result,
                    "timestamp": datetime.now().isoformat()
                })
