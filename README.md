[![Python application](https://github.com/nsomnath124/phython-ai-assistant/actions/workflows/python-app.yml/badge.svg)](https://github.com/nsomnath124/phython-ai-assistant/actions/workflows/python-app.yml)

# Somnath's Python AI Assistant

A full-stack, offline-ready Python chatbot built with zero external dependencies. It works in both the **terminal** and a **web browser** using a clean, modern UI.

## Features
- **Web Interface (`web_app.py`)**: Responsive chat window on `localhost:8000` with Dark/Light mode toggle, Clear Chat button, Export download button, and quick-action chips.
- **Persistent Memory (`memory.json`)**: Remembers your name, custom learned Q&A pairs, to-do notes, and active quiz question across sessions.
- **Learning Mode**: Teach new responses (`learn: question -> answer`) and view all learned items (`learned`).
- **Chat History & Export (`chat_history.txt`)**: Automatically logs every conversation with timestamps and exports to a downloadable file (`export`).
- **Built-in Utilities**:
  - Password generator (`password` or `password 16`)
  - Quiz / Trivia game (`quiz`)
  - Coin flip & Dice roll (`flip coin`, `roll dice`)
  - Unit converter (`convert 10 km to miles`, `convert 25 c to f`, `kg<->lbs`, `m<->ft`)
  - 15 random jokes & fun facts (`joke`, `fact`)
  - Live date & time (`time`, `date`)
  - Safe calculator (`calc 25 * 4`)
  - Word & character counter (`count: hello world`)
  - To-do / Notes manager (`note: task`, `notes`, `delete note 1`, `clear notes`)
  - Simple mood detection (`happy`, `sad`, `tired`, `stressed`)

## Project Structure
- `chatbot.py` — Core backend logic, utilities, memory, and history functions.
- `web_app.py` — Built-in HTTP server and HTML/CSS/JS frontend.
- `memory.json` — Auto-generated JSON file storing user name, custom Q&A, notes, and quiz state.
- `chat_history.txt` — Auto-generated timestamped log of all messages.
- `somnath/` — Python virtual environment.

## How to Run
1. Activate the virtual environment: `source somnath/bin/activate`
2. Run the Web App: `python3 web_app.py` (open http://localhost:8000)
3. Run the Terminal Version: `python3 chatbot.py`
