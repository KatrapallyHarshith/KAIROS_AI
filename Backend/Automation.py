from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

# Load environment variables
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")
useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

client = Groq(api_key=GroqAPIKey)
messages = []
SystemChatBot = [
    {"role": "system", "content": f"You are an AI content writer assistant for {os.environ.get('Username', 'User')}."}
]

# -------- FUNCTION DEFINITIONS -------- #
def GoogleSearch(topic):
    search(topic)
    return True

def Content(topic):
    def OpenNotepad(file):
        subprocess.Popen(['notepad.exe', file])

    def ContentWriterAI(prompt):
        messages.append({"role": "user", "content": prompt})
        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True
        )
        answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content
        messages.append({"role": "assistant", "content": answer})
        return answer.strip()

    clean = topic.replace("content", "").strip()
    ai_output = ContentWriterAI(clean)
    filepath = rf"Data\{clean.lower().replace(' ', '_')}.txt"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(ai_output)
    OpenNotepad(filepath)
    return True

def YouTubeSearch(topic):
    webopen(f"https://www.youtube.com/results?search_query={topic}")
    return True

def PlayYoutube(query):
    playonyt(query)
    return True

def OpenApp(app, sess=requests.session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except Exception:
        def extract_links(html):
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a')
            return [link.get('href') for link in links if link.get('href')]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)
            return response.text if response.status_code == 200 else None

        html = search_google(app)
        if html:
            links = extract_links(html)
            if links:
                webbrowser.open(links[0])
                return True
    return False

def CloseApp(app):
    try:
        if "chrome" not in app.lower():
            close(app, match_closest=True, output=True, throw_error=True)
        return True
    except Exception: 
        return False

def System(command):
    if command == "mute": 
        keyboard.press_and_release("volume mute")
    elif command == "unmute":
        keyboard.press_and_release("volume mute")
    elif command == "volume up": 
        keyboard.press_and_release("volume up")
    elif command == "volume down": 
        keyboard.press_and_release("volume down")
    return True

# -------- MAIN AUTOMATION FUNCTION -------- #
async def TranslateAndExecute(commands: list[str]):
    funcs = []
    for command in commands:
        cmd = command.lower().strip()
        if cmd.startswith("open ") and "file" not in cmd and "it" not in cmd:
            funcs.append(asyncio.to_thread(OpenApp, cmd[5:].strip()))
        elif cmd.startswith("close "):
            funcs.append(asyncio.to_thread(CloseApp, cmd[6:].strip()))
        elif cmd.startswith("play "):
            funcs.append(asyncio.to_thread(PlayYoutube, cmd[5:].strip()))
        elif cmd.startswith("content "):
            funcs.append(asyncio.to_thread(Content, cmd))
        elif cmd.startswith("google search "):
            funcs.append(asyncio.to_thread(GoogleSearch, cmd[14:].strip()))
        elif cmd.startswith("youtube search "):
            funcs.append(asyncio.to_thread(YouTubeSearch, cmd[15:].strip()))
        elif cmd.startswith("system "):
            funcs.append(asyncio.to_thread(System, cmd[7:].strip()))
        else:
            print(f"[red]No function matched:[/red] {command}")
    await asyncio.gather(*funcs)

async def Automation(commands: list[str]):
    await TranslateAndExecute(commands)
    return True
