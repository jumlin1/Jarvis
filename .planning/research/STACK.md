# Technology Stack Research

**Focus:** Libraries and tools for web search and Windows PC control

**Last Updated:** 2026-05-07

## Web Search Integration

### Option 1: DuckDuckGo (duckduckgo-search)
- **Package:** `duckduckgo-search` (latest: 4.x+)
- **Pros:**
  - No API key required
  - Free unlimited searches
  - Privacy-focused
  - Simple Python API
  - Returns text results, news, images
- **Cons:**
  - Rate limiting possible
  - Less control over result quality
  - No official support
- **Use case:** Quick integration, no API costs

### Option 2: Google Custom Search API
- **Package:** `google-api-python-client`
- **Pros:**
  - High-quality results
  - Official Google support
  - Structured JSON responses
  - Customizable search engine
- **Cons:**
  - Requires API key + Search Engine ID
  - 100 free queries/day, then $5/1000 queries
  - Setup complexity
- **Use case:** Production quality, budget available

### Option 3: SerpAPI
- **Package:** `google-search-results`
- **Pros:**
  - Unified API for Google, Bing, DuckDuckGo
  - Handles rate limits, proxies
  - Rich result parsing
- **Cons:**
  - Paid service ($50/month for 5000 searches)
  - External dependency
- **Use case:** Multi-engine support, enterprise

### Option 4: Requests + BeautifulSoup (scraping)
- **Packages:** `requests`, `beautifulsoup4`
- **Pros:**
  - Full control
  - No API limits
- **Cons:**
  - Fragile (HTML changes break code)
  - Legal gray area
  - Captchas, IP blocks
  - High maintenance
- **Use case:** Last resort only

**Recommendation for Jarvis:** Start with `duckduckgo-search` (free, simple), add Google Custom Search as fallback later.

## Windows PC Control

### Option 1: pyautogui
- **Package:** `pyautogui` (0.9.54+)
- **Capabilities:**
  - Mouse control (move, click, drag)
  - Keyboard input (type, hotkeys)
  - Screenshot capture
  - Image recognition (locate on screen)
- **Pros:**
  - Cross-platform (Windows, macOS, Linux)
  - Simple API
  - Well-documented
- **Cons:**
  - No window management
  - Coordinate-based (fragile)
  - No accessibility tree access
- **Use case:** Basic automation, hotkeys, media control

### Option 2: pywinauto
- **Package:** `pywinauto` (0.6.8+)
- **Capabilities:**
  - Window enumeration and control
  - UI element inspection (buttons, menus, text fields)
  - Application launching
  - Dialog handling
- **Pros:**
  - Windows-native (Win32, UIA backends)
  - Robust element identification
  - Accessibility API support
- **Cons:**
  - Windows-only
  - Steeper learning curve
  - Slower than pyautogui
- **Use case:** Complex UI automation, window management

### Option 3: pywin32 (win32api, win32gui, win32con)
- **Package:** `pywin32` (306+)
- **Capabilities:**
  - Low-level Windows API access
  - Window manipulation (minimize, maximize, close)
  - Process management
  - Registry access
  - System information
- **Pros:**
  - Full Windows API power
  - Fast and reliable
  - No dependencies
- **Cons:**
  - Low-level (verbose code)
  - Windows-only
  - Requires Win32 API knowledge
- **Use case:** System-level operations, window management

### Option 4: keyboard + mouse
- **Packages:** `keyboard` (0.13.5+), `mouse` (0.7.1+)
- **Capabilities:**
  - Global hotkey hooks
  - Keyboard event simulation
  - Mouse event simulation
- **Pros:**
  - Lightweight
  - Event-driven (hooks)
  - Simple API
- **Cons:**
  - Requires admin rights for hooks
  - No window/UI management
- **Use case:** Hotkey listeners, simple input

### Option 5: subprocess (built-in)
- **Package:** Built-in Python module
- **Capabilities:**
  - Launch programs
  - Execute shell commands
  - Capture output
- **Pros:**
  - No dependencies
  - Simple for program launching
- **Cons:**
  - No UI control
  - Security risks (command injection)
- **Use case:** Program launching, system commands

**Recommendation for Jarvis:** Hybrid approach:
- `pyautogui` for media control (play/pause, volume)
- `pywinauto` for window management (minimize, maximize, switch)
- `subprocess` for launching programs
- `pywin32` for system operations (shutdown, restart)

## Multimedia Control

### Option 1: pycaw (Windows Audio)
- **Package:** `pycaw` (20240210+)
- **Capabilities:**
  - Volume control (master, per-app)
  - Mute/unmute
  - Audio device enumeration
- **Pros:**
  - Windows Core Audio API wrapper
  - Precise control
- **Cons:**
  - Windows-only
  - Complex API
- **Use case:** Volume control

### Option 2: keyboard (media keys)
- **Package:** `keyboard`
- **Capabilities:**
  - Simulate media keys (play/pause, next, prev, volume)
- **Pros:**
  - Simple
  - Works with any media player
- **Cons:**
  - No feedback (can't check current state)
- **Use case:** Media playback control

**Recommendation:** `keyboard` for media keys, `pycaw` for volume control.

## Dependencies Summary

**New packages for v1:**
```
duckduckgo-search>=4.0.0    # Web search
pyautogui>=0.9.54           # Mouse/keyboard automation
pywinauto>=0.6.8            # Window management
pywin32>=306                # Windows API
keyboard>=0.13.5            # Media keys
pycaw>=20240210             # Volume control
beautifulsoup4>=4.12.0      # HTML parsing (for search results)
```

**Total new dependencies:** 7 packages

## Integration Complexity

| Feature | Complexity | Estimated LOC | Risk |
|---------|-----------|---------------|------|
| Web search | Low | 50-100 | Low (external API) |
| Program launching | Low | 20-50 | Low (subprocess) |
| Window management | Medium | 100-150 | Medium (pywinauto learning curve) |
| Media control | Low | 30-60 | Low (keyboard simulation) |
| Volume control | Medium | 50-80 | Medium (pycaw complexity) |
| System commands | Low | 20-40 | High (security) |

**Total estimated LOC for v1 features:** 270-480 lines
