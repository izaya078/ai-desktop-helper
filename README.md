# Ai desktop helper

A customizable desktop companion for Windows. The public source starts without personal settings, saved conversations, or an API key. The interface and Gemini replies support Ukrainian and English.
<img width="664" height="336" alt="Video-ezgif com-video-to-gif-converter" src="https://github.com/user-attachments/assets/f6dafd5f-bf62-4e9b-b3e0-034ab45c50e4" />

## Run with Python 3.12

Install Python 3.12, then open PowerShell in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m main
```

Run the tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Gemini API key

Create a key in [Google AI Studio](https://aistudio.google.com/apikey). Start the assistant, right-click the desktop companion, open **Settings**, then open the **System** tab and paste the key in **Gemini connection**. Save changes. The key is stored locally in the ignored `user_settings.json`; never commit that file. `settings.example.json` is a key-free template.

The assistant displays an in-app instruction to open settings if no key has been provided. A key can also be supplied through the `GEMINI_API_KEY` environment variable.

## Language and voices

In the settings panel, select Ukrainian or English. Changing the language also changes Gemini's response language, speech recognition locale (`uk-UA` / `en-US`), and the default voice. The voice list offers a male and female `edge-tts` voice in each language.

## Build a standalone executable

On Windows with Python 3.12 installed, run:

```powershell
.\build_exe.bat
```

The script installs build dependencies and creates `dist\TaskbarHelper.exe`. Copy the executable to a writable folder before running it. User settings and memory are stored beside the executable, not in PyInstaller's temporary extraction directory. The exe can be started without a Python installation once built.

The microphone uses SpeechRecognition with PyAudio (sounddevice/numpy are fallback dependencies). Voice output uses `edge-tts`, with Windows speech as a fallback. Screen OCR is optional and requires Tesseract to be installed separately.

## Project layout

- `main.py` — application entry point.
- `config/` — defaults and runtime paths.
- `core/` — settings, local memory, context, and Gemini integration.
- `ui/` — taskbar companion, menus, popups, and settings panel.
- `voice/` — speech recognition and speech output.
- `skills/` — local commands and source backup helpers.
- `utils/` — text helpers and interface localization.

Settings and memory files are created locally on first run and excluded from Git.
