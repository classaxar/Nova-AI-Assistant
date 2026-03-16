import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
import datetime
import sys
import os
import subprocess
import requests
import urllib.request
import xml.etree.ElementTree as ET
import pyautogui
from google import genai
from gtts import gTTS
import pygame
from AppOpener import open as open_app, close as close_app
import geocoder

# ============================================================
#  CONFIGURATION — Edit these settings
# ============================================================

# 👉 Paste your FREE Gemini API key here (get it at aistudio.google.com)
GEMINI_API_KEY = "[ENCRYPTION_KEY]"

# Voice: voices[1] = Female, voices[0] = Male
VOICE_INDEX = 1

# Speech speed: 160 = calm, 170 = normal, 180 = faster
SPEECH_RATE = 170

# ============================================================
#  SETUP — Text-to-speech & speech recognition
# ============================================================

engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[VOICE_INDEX].id)
engine.setProperty('rate', SPEECH_RATE)

listener = sr.Recognizer()

# Setup Gemini AI client
gemini_ready = False
gemini_client = None
gemini_chat = None

# Check for saved API key config
config_path = os.path.join(os.path.expanduser('~'), '.nova_config.txt')

if GEMINI_API_KEY in ["YOUR_GEMINI_API_KEY_HERE", "[ENCRYPTION_KEY]", ""]:
    # Try reading from config file
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            saved_key = f.read().strip()
            if saved_key:
                GEMINI_API_KEY = saved_key
    
    # If still not set, prompt the user and save it
    if GEMINI_API_KEY in ["YOUR_GEMINI_API_KEY_HERE", "[ENCRYPTION_KEY]", ""]:
        print("\n" + "="*50)
        print("🤖 GEMINI AI SETUP")
        print("="*50)
        print("I noticed your Gemini API key isn't set.")
        print("This key is required for AI answers, translations, and currency.")
        print("You can get a FREE key at: https://aistudio.google.com")
        print("If you enter it now, it will be saved permanently so you never have to type it again.")
        user_key = input("Enter your Gemini API key (or press Enter to skip): ").strip()
        if user_key:
            GEMINI_API_KEY = user_key
            try:
                with open(config_path, 'w') as f:
                    f.write(user_key)
                print(f"API Key saved to {config_path} successfully!")
            except:
                pass

if GEMINI_API_KEY and GEMINI_API_KEY not in ["YOUR_GEMINI_API_KEY_HERE", "[ENCRYPTION_KEY]", ""]:
    try:
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        gemini_chat = gemini_client.chats.create(model='gemini-2.5-flash')
        gemini_ready = True
        print("\n✅ Gemini AI is ready with Conversation Memory.")
    except Exception as e:
        print(f"\n⚠️  Gemini AI setup failed: {e}")
else:
    print("\n⚠️  Gemini API key not provided. AI fallback disabled.")

# Setup Input Mode
print("\n" + "="*50)
print("🎙️  SELECT INPUT MODE")
print("="*50)
print("1: Voice Mode (Microphone)")
print("2: Text Mode (Keyboard)")
while True:
    mode_choice = input("Enter your choice (1 or 2): ").strip()
    if mode_choice == '1':
        INPUT_MODE = 'voice'
        break
    elif mode_choice == '2':
        INPUT_MODE = 'text'
        break
    else:
        print("Invalid choice. Please enter 1 or 2.")

# ============================================================
#  QUESTION KEYWORDS — Triggers for Wikipedia / AI search
# ============================================================
#
# Any command that STARTS WITH one of these words will be
# treated as a question and sent to Wikipedia or Gemini AI.
#
QUESTION_TRIGGERS = [
    'who is', 'who was', 'who are',
    'what is', 'what are', 'what was', 'what were',
    'when is', 'when was', 'when did', 'when were',
    'where is', 'where was', 'where are',
    'which is', 'which was', 'which are',
    'why is', 'why was', 'why did', 'why are',
    'how is', 'how was', 'how did', 'how are', 'how does', 'how do',
    'explain', 'describe', 'tell me about', 'define', 'name',
]

# ============================================================
#  CORE FUNCTIONS
# ============================================================

def talk(text):
    """Prints and speaks the provided text."""
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

def wish_me():
    """Greet the user based on the time of day."""
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        talk("Good Morning!")
    elif 12 <= hour < 18:
        talk("Good Afternoon!")
    else:
        talk("Good Evening!")
        
    if INPUT_MODE == 'voice':
        talk("I am your Nova assistant. Say 'Nova' followed by your command.")
    else:
        talk("I am your Nova assistant. Please type your command below.")
        
    if not gemini_ready:
        talk("Tip: Add your Gemini API key to unlock the AI assistant feature.")

def take_command():
    """Gets command from user via voice or keyboard (starts with 'nova' if voice)."""
    if INPUT_MODE == 'text':
        command = input("\nYou: ").strip().lower()
        # Allows optional "nova " before text input for natural typing
        if command.startswith('nova'):
             command = command.replace('nova', '', 1).strip()
        return command

    command = ""
    try:
        with sr.Microphone() as source:
            print("\nListening...")
            listener.adjust_for_ambient_noise(source, duration=1)
            voice = listener.listen(source)
            command = listener.recognize_google(voice).lower()

            if 'nova' in command:
                command = command.replace('nova', '', 1).strip()
                print(f"You said: '{command}'")
            else:
                return ""  # Ignore anything not addressed to Nova

    except sr.UnknownValueError:
        pass  # Couldn't understand — stay silent
    except sr.RequestError:
        talk("I can't connect to the internet right now.")
    except Exception as e:
        print(f"Microphone error: {e}")

    return command

def wikipedia_search(query, num_sentences=2):
    """
    Searches Wikipedia smartly:
    1. Uses wikipedia.search() to find the best matching article title.
    2. Returns a summary of that article (default 2 sentences).
    Returns None if nothing useful was found.
    """
    try:
        # Step 1: Find the best matching article title
        search_results = wikipedia.search(query, results=3)
        if not search_results:
            return None

        # Step 2: Try each result until we get a clean summary
        for title in search_results:
            try:
                summary = wikipedia.summary(title, sentences=num_sentences, auto_suggest=False)
                return summary
            except wikipedia.exceptions.DisambiguationError as e:
                # Try the first suggested option
                try:
                    summary = wikipedia.summary(e.options[0], sentences=num_sentences, auto_suggest=False)
                    return summary
                except Exception:
                    continue
            except wikipedia.exceptions.PageError:
                continue

    except Exception as e:
        print(f"Wikipedia error: {e}")

    return None

def ask_gemini(question):
    """
    Asks Gemini AI for an answer using the persistent ChatSession.
    This gives Nova "Memory" of the current conversation.
    Returns the answer as a string, or None on failure.
    """
    if not gemini_ready or not gemini_chat:
        return None
    try:
        prompt = (
            f"Answer this question in 2-3 short, simple sentences that can be read "
            f"aloud by a voice assistant. Be direct and clear. Question: {question}"
        )
        response = gemini_chat.send_message(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Gemini AI error: {e}")
        return None

def extract_query(command):
    """
    Checks if the command is a question.
    If yes, returns the core subject to search for (removes 'who is', 'what is', etc.).
    If no, returns None.
    """
    for trigger in QUESTION_TRIGGERS:
        if command.startswith(trigger):
            query = command.replace(trigger, '', 1).strip()
            
            # Remove common articles that confuse search
            for article in [' a ', ' an ', ' the ']:
                if query.startswith(article.strip() + ' '):
                    query = query[len(article.strip()):].strip()
                    
            # If the query is empty (e.g., user just said "what is"), return the original command
            return query if query else command
    return None

# ============================================================
#  COMMAND HANDLER
# ============================================================

def run_nova():
    """Listen for one command and respond."""
    command = take_command()

    if not command:
        return

    # --- 1. PLAY MUSIC ---
    if command.startswith('play'):
        song = command.replace('play', '').strip()
        talk(f"Playing {song} on YouTube.")
        pywhatkit.playonyt(song)

    # --- 2. TIME ---
    elif 'time' in command:
        time = datetime.datetime.now().strftime('%I:%M %p')
        talk(f"The current time is {time}.")

    # --- 3. DATE ---
    elif 'date' in command:
        date = datetime.datetime.now().strftime('%A, %d %B %Y')
        talk(f"Today is {date}.")

    # --- 4. JOKE ---
    elif 'joke' in command:
        talk(pyjokes.get_joke())

    # --- 5. WEB SEARCH ---
    elif command.startswith('search'):
        query = command.replace('search', '').strip()
        talk(f"Searching Google for {query}.")
        pywhatkit.search(query)

    # --- 6. PERSONAL QUESTIONS ---
    elif 'how are you' in command:
        talk("I'm doing great, thanks for asking! How about you?")
    elif 'are you single' in command:
        talk("I'm in a committed relationship with the internet.")
    elif 'your name' in command:
        talk("I am Nova, your personal voice assistant.")

    # --- 7. TRANSLATOR ---
    elif command.startswith('translate'):
        if not gemini_ready:
            talk("I need the Gemini API key to translate languages.")
            return

        talk("Translating...")
        try:
            # Ask Gemini for the exact translation and the 2-letter ISO language code
            prompt = f"I want to translate a phrase. Return exactly two lines. Line 1: The translated text only. Line 2: The 2-letter ISO 639-1 language code of the target language (e.g., es, fr, hi, ja, de). Do not write anything else. Text to translate: '{command}'"
            response = ask_gemini(prompt)
            
            if response:
                lines = response.strip().split('\n')
                if len(lines) >= 2:
                    translated_text = lines[0].strip()
                    lang_code = lines[1].strip()
                    
                    print(f"Translation Output: {translated_text}")
                    talk(f"Here is the translation:")
                    
                    # Generate native pronunciation using gTTS
                    tts = gTTS(text=translated_text, lang=lang_code)
                    tts.save("temp_translation.mp3")
                    
                    # Play the audio
                    pygame.mixer.init()
                    pygame.mixer.music.load("temp_translation.mp3")
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10)
                    pygame.mixer.quit()
                    
                    try:
                        os.remove("temp_translation.mp3")
                    except:
                        pass
                else:
                    talk("Sorry, I could not parse the language properly.")
            else:
                talk("I couldn't get a translation.")
        except Exception as e:
            talk("There was an error with the translation service.")
            print(f"Translation Error: {e}")

    # --- 8. CURRENCY CONVERTER ---
    elif command.startswith('convert') and ('to' in command or 'into' in command):
        talk("Checking live exchange rates...")
        try:
            if gemini_ready:
                # Use AI to cleanly extract currency codes cleanly from conversational speech
                prompt = f"Extract the currency conversion details. Return exactly one line in this format: AMOUNT FROM_CODE TO_CODE (e.g., 100 USD INR). Only return 3-letter ISO currency codes. Do not write anything else. Text: '{command}'"
                extracted = ask_gemini(prompt)
                
                parts = extracted.strip().split()
                if len(parts) == 3:
                    amount = float(parts[0])
                    from_curr = parts[1].upper()
                    to_curr = parts[2].upper()
                    
                    # Call open exchange API
                    res = requests.get(f"https://open.er-api.com/v6/latest/{from_curr}")
                    data = res.json()
                    
                    if data['result'] == 'success':
                        rate = data['rates'].get(to_curr)
                        if rate:
                            converted = round(amount * rate, 2)
                            result_text = f"{amount} {from_curr} is equal to {converted} {to_curr}."
                            talk(result_text)
                            print(f"Currency Match: {result_text}")
                        else:
                            talk("Sorry, I don't know that currency.")
                    else:
                        talk("I could not fetch live exchange rates right now.")
                else:
                    talk("Sorry, I couldn't understand the currencies you mentioned.")
            else:
                talk("I need the Gemini API key to understand what currencies you are trying to convert.")
        except Exception as e:
            talk("There was an error converting the currency.")
            print(f"Currency Error: {e}")

    # --- 9. SYSTEM CONTROLS & APPS ---
    elif command.startswith('open '):
        app_name = command.replace('open ', '').strip()
        talk(f"Opening {app_name}.")
        try:
            # Match closest app name in the Windows registry
            open_app(app_name, match_closest=True, throw_error=True)
        except Exception as e:
            talk(f"I couldn't find an app named {app_name}.")
            print(f"App Opener Error: {e}")

    elif command.startswith('close '):
        app_name = command.replace('close ', '').strip()
        talk(f"Closing {app_name}.")
        try:
            close_app(app_name, match_closest=True, throw_error=True)
        except Exception as e:
            talk(f"I couldn't close {app_name}.")
            print(f"App Closer Error: {e}")

    elif 'volume up' in command:
        talk("Turning volume up.")
        pyautogui.press('volumeup', presses=5)
    elif 'volume down' in command:
        talk("Turning volume down.")
        pyautogui.press('volumedown', presses=5)
    elif 'mute volume' in command or 'mute' in command:
        talk("Muting volume.")
        pyautogui.press('volumemute')
    elif 'shutdown pc' in command or 'turn off computer' in command:
        talk("Shutting down the computer in 10 seconds. Save your work!")
        os.system('shutdown /s /t 10')
    elif 'sleep computer' in command or 'sleep laptop' in command:
        talk("Putting the computer to sleep. Goodnight!")
        os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')
    elif 'lock computer' in command or 'lock laptop' in command or 'lock screen' in command:
        talk("Locking the computer.")
        os.system('rundll32.exe user32.dll,LockWorkStation')

    # --- 10. WEATHER ---
    elif 'weather' in command:
        talk("Checking the weather...")
        try:
            city = None
            
            # Smart location extraction using Gemini AI
            if gemini_ready and command.strip() != 'weather':
                prompt = f"Extract the city name for the weather from this text. If no specific city is requested, reply 'None'. Return ONLY the city name or 'None'. Text: '{command}'"
                extracted = ask_gemini(prompt)
                if extracted and extracted.strip() != 'None':
                    city = extracted.strip()
            
            # If no city requested, default to device's live IP location via geocoder
            if not city:
                g = geocoder.ip('me')
                if g.city:
                    city = g.city
                else:
                    city = "" # Default to wttr's IP routing

            # wttr.in format: %C (Condition) + %t (Temperature)
            url = f"https://wttr.in/{urllib.parse.quote(city)}?format=%C+and+%t" if city else "https://wttr.in/?format=%C+and+%t"
            res = requests.get(url)
            weather_data = res.text.strip()
            
            if city:
                talk(f"The weather in {city} is currently: {weather_data}")
                print(f"Weather in {city}: {weather_data}")
            else:
                talk(f"The local weather is currently: {weather_data}")
                print(f"Weather: {weather_data}")
        except Exception as e:
            talk("I couldn't fetch the weather right now.")
            print(f"Weather Error: {e}")

    # --- 11. NEWS (Google News RSS) ---
    elif 'news' in command:
        talk("Fetching the top news headlines...")
        try:
            url = "https://news.google.com/rss"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            xml_data = urllib.request.urlopen(req).read()
            root = ET.fromstring(xml_data)
            
            talk("Here are the top 5 news headlines:")
            count = 0
            # Iterate through the RSS feed items
            for item in root.findall('./channel/item'):
                title = item.find('title').text
                print(f"- {title}")
                talk(f"Headline {count+1}: {title}")
                count += 1
                if count >= 5:
                    break
        except Exception as e:
            talk("Sorry, I had trouble reading the news.")

    # --- 12. SCREEN VISION AI ---
    elif 'analyze screen' in command or 'what is on my screen' in command:
        talk("Taking a look at your screen...")
        try:
            if gemini_ready:
                # Take a hidden screenshot
                screenshot = pyautogui.screenshot()
                screenshot.save("temp_vision.png")
                
                # Send multimodal request
                prompt = "Analyze this screenshot. Give me a helpful, 3-sentence summary of what is currently on my screen."
                from PIL import Image
                img = Image.open("temp_vision.png")
                
                response = gemini_client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[img, prompt]
                )
                
                if response:
                    talk(response.text.strip())
                else:
                    talk("I couldn't figure out what is on the screen.")
                
                try:
                    os.remove("temp_vision.png")
                except:
                    pass
            else:
                talk("I need the Gemini API key to use vision capabilities.")
        except Exception as e:
            talk("There was an error analyzing your screen.")
            print(f"Vision Error: {e}")

    # --- 13. LOCAL DOCUMENT READER ---
    elif command.startswith('read document'):
        if not gemini_ready:
            talk("I need the Gemini API key to summarize documents.")
            return

        doc_name = command.replace('read document', '').strip()
        if not doc_name:
            talk("Please specify the name of the document you want me to read.")
            return

        talk(f"Looking for a document named {doc_name} on your desktop...")
        try:
            desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop')
            found_file = None
            
            # Simple search for .txt files on the Desktop 
            for root, dirs, files in os.walk(desktop_path):
                for file in files:
                    if doc_name.lower() in file.lower() and file.endswith('.txt'):
                        found_file = os.path.join(root, file)
                        break
                if found_file:
                    break

            if found_file:
                with open(found_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                talk("Document found. Reading and summarizing...")
                # Truncate content slightly if too massive to save tokens
                prompt = f"Please read the following document and provide a 4-sentence spoken summary. Document text:\n{content[:15000]}"
                response = ask_gemini(prompt)
                
                if response:
                    talk(response)
                else:
                    talk("I couldn't summarize that document.")
            else:
                talk(f"I couldn't find a text document named {doc_name} on your Desktop.")
        except Exception as e:
            talk("I ran into an error reading the document.")
            print(f"Document Reader Error: {e}")

    # --- 14. SCREENSHOT ---
    elif 'screenshot' in command:
        talk("Taking a screenshot.")
        try:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            # Save to user's Desktop
            desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
            filename = os.path.join(desktop, f"screenshot_{timestamp}.png")
            
            # Capture and save
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            talk("Screenshot saved to your Desktop.")
            print(f"Screenshot saved: {filename}")
        except Exception as e:
            talk("I couldn't take a screenshot right now.")
            print(f"Screenshot Error: {e}")

    # --- 15. EXIT ---
    elif any(word in command for word in ['stop', 'exit', 'bye', 'quit', 'goodbye']):
        talk("Goodbye! Have a wonderful day.")
        sys.exit()

    # --- 16. QUESTIONS (Wikipedia + Gemini AI) ---
    else:
        # Check if it's a structured question (who, what, when, etc.)
        search_query = extract_query(command)
        
        # If we have a clear Wikipedia subject
        if search_query is not None:
            ai_only_keywords = ['caste', 'meaning', 'difference', 'vs', 'how to', 'why do', 'why are']
            needs_ai = any(kw in command for kw in ai_only_keywords)
            
            wants_detail = any(kw in command for kw in ['describe', 'detail', 'explain in detail'])
            sentence_count = 5 if wants_detail else 2

            wiki_answer = None
            if not needs_ai:
                talk("Let me find that for you...")
                wiki_answer = wikipedia_search(search_query, num_sentences=sentence_count)

            if wiki_answer:
                talk(wiki_answer)
            elif gemini_ready:
                if needs_ai:
                    talk("Asking AI for the best answer...")
                else:
                    talk("Wikipedia doesn't have a clear answer. Let me ask AI...")
                
                ai_answer = ask_gemini(command + (" (Give a detailed 5-sentence explanation)" if wants_detail else ""))
                if ai_answer:
                    talk(ai_answer)
                else:
                    talk("I'm sorry, I couldn't find an answer to that.")
            else:
                talk("I couldn't find anything on Wikipedia. Add a Gemini API key to enable AI answers.")

        # --- 17. BROAD AI FALLBACK (No trigger word, e.g. "list me...") ---
        elif gemini_ready:
            talk("Asking AI...")
            wants_detail = any(kw in command for kw in ['describe', 'detail', 'explain', 'list'])
            prompt = command + (" (Give a detailed explanation)" if wants_detail else "")
            
            ai_answer = ask_gemini(prompt)
            if ai_answer:
                talk(ai_answer)
            else:
                talk("I'm sorry, I couldn't process that request.")

        # --- 18. UNRECOGNIZED (No AI, not a question) ---
        else:
            talk("I'm not sure how to help with that. Add a Gemini API key to enable broad AI capabilities, or start questions with who, what, when, where, how, or why.")

# ============================================================
#  MAIN ENTRY POINT
# ============================================================

if __name__ == "__main__":
    wish_me()
    while True:
        try:
            run_nova()
        except KeyboardInterrupt:
            talk("Stopping assistant. Goodbye.")
            sys.exit()