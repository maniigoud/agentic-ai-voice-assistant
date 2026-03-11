import os
import webbrowser
import datetime
import subprocess
import pyautogui
import psutil
import json
import speech_recognition as sr
import pyttsx3

from deep_translator import GoogleTranslator
from langchain_google_genai import ChatGoogleGenerativeAI


# =================================
# GEMINI AI MODEL
# =================================

API_KEY = "AIzaSyA0l5sXaz7LaxjoKDiNqzB-vhUtb_XhkaE"  # Set your API key in environment

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.4,
    google_api_key=API_KEY
)


# =================================
# MEMORY STORAGE
# =================================

MEMORY_FILE = "jaanu_memory.json"


def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {}


def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f)


memory = load_memory()


# =================================
# TEXT TO SPEECH
# =================================

engine = pyttsx3.init()
voices = engine.getProperty("voices")

engine.setProperty("rate", 170)
engine.setProperty("voice", voices[1].id)


def speak(text):
    print("JAANU:", text)
    engine.say(text)
    engine.runAndWait()


# =================================
# SPEECH INPUT
# =================================

def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
        except:
            return ""

    try:
        command = recognizer.recognize_google(audio, language="en-IN")
        print("YOU:", command)
        return command.lower()

    except:
        return ""


# =================================
# LANGUAGE DETECTION
# =================================

def detect_language(text):

    hindi_words = ["kya", "kaise", "hai", "tum", "mera"]
    telugu_words = ["enti", "ela", "chey", "namaskaram", "ledu"]

    if any(word in text for word in hindi_words):
        return "hi"

    if any(word in text for word in telugu_words):
        return "te"

    return "en"


# =================================
# TRANSLATION
# =================================

def translate(text, lang):

    try:
        if lang == "en":
            return text

        return GoogleTranslator(source="auto", target=lang).translate(text)

    except:
        return text


# =================================
# SYSTEM TOOLS
# =================================

def open_chrome():
    webbrowser.open("https://google.com")
    speak("Opening Chrome")


def open_youtube():
    webbrowser.open("https://youtube.com")
    speak("Opening YouTube")


def search_agentic_ai():
    webbrowser.open("https://www.google.com/search?q=agentic+ai")
    speak("Searching Agentic AI")


def play_song():
    webbrowser.open(
        "https://www.youtube.com/results?search_query=jaane+na+tu+male+version"
    )
    speak("Playing music")


def screenshot():

    file = f"screenshot_{datetime.datetime.now().timestamp()}.png"

    pyautogui.screenshot(file)

    speak("Screenshot taken")


def open_notepad():
    subprocess.Popen("notepad.exe")


def open_calculator():
    subprocess.Popen("calc.exe")


def open_task_manager():
    subprocess.Popen("taskmgr.exe")


def system_info():

    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    speak(f"CPU usage is {cpu} percent and RAM usage is {ram} percent")


def create_java_file():

    code = """
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello World");
    }
}
"""

    with open("HelloWorld.java", "w") as f:
        f.write(code)

    speak("Java file created")


def open_file():

    speak("Tell file name")

    file = listen()

    try:
        os.startfile(file)
        speak("Opening file")

    except:
        speak("File not found")


def delete_file():

    speak("Tell file name")

    file = listen()

    try:
        os.remove(file)
        speak("File deleted")

    except:
        speak("Unable to delete file")


def empty_recycle_bin():

    os.system("PowerShell.exe -Command Clear-RecycleBin -Force")

    speak("Recycle bin emptied")


def lock_laptop():
    subprocess.run("rundll32.exe user32.dll,LockWorkStation")


def shutdown_pc():
    subprocess.run("shutdown /s /t 1")


def restart_pc():
    subprocess.run("shutdown /r /t 1")


def google_search():

    speak("What should I search")

    query = listen()

    if query != "":
        webbrowser.open(f"https://www.google.com/search?q={query}")


# =================================
# AI CHAT
# =================================

def ai_chat(user):

    prompt = f"""
You are JAANU, a friendly personal AI assistant.

Speak like a real human friend.

You can talk in English, Hindi and Telugu.

User: {user}
"""

    response = llm.invoke(prompt)

    return response.content


# =================================
# COMMAND ROUTER
# =================================

def process(command):

    lang = detect_language(command)

    # MEMORY

    if "remember" in command:

        speak("What should I remember")

        note = listen()

        memory["note"] = note

        save_memory(memory)

        speak("I will remember that")

        return

    if "what did i tell you" in command:

        if "note" in memory:
            speak("You told me " + memory["note"])
        else:
            speak("You have not told me anything")

        return

    # SYSTEM COMMANDS

    if "open chrome" in command:
        open_chrome()

    elif "open youtube" in command:
        open_youtube()

    elif "search agentic ai" in command:
        search_agentic_ai()

    elif "play song" in command:
        play_song()

    elif "screenshot" in command:
        screenshot()

    elif "open notepad" in command:
        open_notepad()

    elif "calculator" in command:
        open_calculator()

    elif "task manager" in command:
        open_task_manager()

    elif "system info" in command:
        system_info()

    elif "create java" in command:
        create_java_file()

    elif "open file" in command:
        open_file()

    elif "delete file" in command:
        delete_file()

    elif "empty recycle bin" in command:
        empty_recycle_bin()

    elif "lock laptop" in command:
        lock_laptop()

    elif "shutdown" in command:
        shutdown_pc()

    elif "restart" in command:
        restart_pc()

    elif "search google" in command:
        google_search()

    elif "time" in command:

        time = datetime.datetime.now().strftime("%H:%M")

        speak("Current time is " + time)

    elif "date" in command:

        date = datetime.datetime.now().strftime("%d %B %Y")

        speak("Today is " + date)

    elif "stop" in command:

        speak("Goodbye Manny")

        exit()

    else:

        response = ai_chat(command)

        translated = translate(response, lang)

        speak(translated)


# =================================
# WAKE WORD
# =================================

def wait_for_wake():

    speak("Jaanu assistant sleeping")

    wake_words = [
        "hello jaanu",
        "hello janu",
        "hey jaanu",
        "hi jaanu",
        "ok jaanu",
        "jaanu",
        "janu"
    ]

    while True:

        command = listen()

        if command == "":
            continue

        for word in wake_words:

            if word in command:

                speak("Hello Manny, your assistant is activated")

                return


# =================================
# MAIN PROGRAM
# =================================

wait_for_wake()

while True:

    cmd = listen()

    if cmd != "":
        process(cmd)