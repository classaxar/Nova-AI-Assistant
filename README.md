# Nova AI 🎙️🧠

Nova is a next-generation, locally hosted AI voice and text assistant built purely in Python. It goes completely beyond typical API wrappers by deeply integrating **System Controls**, **Multimodal Vision**, **Persistent Conversation Memory**, and **Local File Ingestion** using Google's `gemini-2.5-flash` model.

## ✨ Next-Gen Features

- **👁️ Screen Vision AI:** Say *"Analyze my screen"* and Nova quietly captures your display and uses Gemini Vision to describe what you're looking at.
- **🧠 Persistent Conversation Memory:** Nova uses active `ChatSessions` to remember the context of your conversation, allowing for natural follow-up questions.
- **📄 Local Document Reader:** Place any `.txt` file on your Desktop, say *"Read document [name]"*, and Nova will securely ingest and summarize it for you aloud.
- **💻 System Controls:** Complete command over your Windows machine. Put it to sleep, lock it, shut it down, or adjust the volume instantly.
- **🚀 Universal App Launcher:** Say *"Open Spotify"* or *"Close Excel"* and Nova dynamically searches your Windows registry to control natively installed applications.
- **🌍 Smart Weather & Geolocation:** Ask for weather in a specific city, or default to automatically pinging your computer's IP to give you local weather.
- **📰 Google News RSS & Live Currency:** Fetches the top 5 live text headlines or converts live foreign exchange rates on command.
- **🌐 Native Audio Translation:** Translates any text into native conversational speech using `gTTS` and `pygame`.
- **📸 Screenshot Utility:** Instantly captures your screen and saves it to your Desktop with a precise timestamp.
- **🎵 YouTube & Wikipedia:** Plays instant songs or searches facts directly on the web.
- **🔑 Secure API Setup:** Prompts once for your free Gemini API key and securely saves it locally in a hidden config file across all future sessions.

## 🚀 Getting Started

### 1. Prerequisites
You need **Python 3.x** installed on your system. This project uses several third-party libraries for hardware integration and AI intelligence. Install them via `pip`:

```bash
pip install SpeechRecognition pyttsx3 pywhatkit wikipedia pyjokes google-genai pygame gTTS AppOpener geocoder pyautogui requests opencv-python Pillow pycaw comtypes psutil
```

*(Note: PyAudio is required for `SpeechRecognition` to use your computer's microphone. On Windows, it usually installs automatically with pip).*

### 2. Get a Free Gemini API Key
To power the Vision AI and Conversation Memory features, you need a free API key from Google.
1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account.
3. Click **"Get API Key"** and copy it.

### 3. Run Nova
Clone this repository or download the files, then run the script:

```bash
python nova.py
```

Upon running for the first time, Nova will prompt you to paste your API key into the terminal. Once provided, it gets saved permanently (`~/.nova_config.txt`) so you never have to enter it again!

## 🎮 How to use Nova

Upon running the script, Nova will prompt you to choose how you want to interact:
1. **Voice Mode:** Uses your microphone to listen to commands continuously.
2. **Text Mode:** Allows you to type commands into the terminal (Nova will still speak the answers aloud!).

Wait for the `Listening...` (or `You:`) prompt and try commands like:
- *"Analyze my screen"*
- *"Read document essay"*
- *"What is the weather in Tokyo?"* / *"Weather"*
- *"Open Discord"* / *"Close Discord"*
- *"Sleep laptop"* / *"Lock computer"*
- *"Give me the news"*
- *"Take a screenshot"*
- *"Translate Hello how are you to Spanish"*
- *"Convert 50 USD to EUR"*
- *"Who is the CEO of Apple?"* followed by *"How old is he?"* (Demonstrates Memory)

## 🛠️ Built With Architecture
- `google-genai` - Multimodal Vision and ChatSession engine.
- `AppOpener` & `os` - Windows Registry injection and System State controls.
- `geocoder` & `requests` - Intelligent IP tracking and live web API harvesting.
- `speech_recognition` & `pyttsx3` - Audio transcription and offline synthesized TTS.
- `PIL.Image` & `pyautogui` - Display frame capturing and simulated keystrokes.
- `pygame` & `gTTS` - Native language byte-stream audio playback.
