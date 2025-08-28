import pygame
import random
import asyncio
import edge_tts
import os
from dotenv import dotenv_values

# Load environment variables
env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice")

# Detect emotion from text
def detect_emotion(text):
    text = text.lower()
    if any(word in text for word in ["happy", "awesome", "great", "yay", "fun"]):
        return "happy"
    elif any(word in text for word in ["sad", "sorry", "upset", "cry", "pain"]):
        return "sad"
    elif any(word in text for word in ["angry", "furious", "hate", "mad"]):
        return "angry"
    else:
        return "neutral"

# Async function to convert text to audio with emotion
async def TextToAudioFile(text) -> None:
    file_path = r"Data/speech.mp3"
    if os.path.exists(file_path):
        os.remove(file_path)

    emotion = detect_emotion(text)
    if emotion == "happy":
        pitch = "+15Hz"
        rate = "+20%"
    elif emotion == "sad":
        pitch = "-10Hz"
        rate = "-15%"
    elif emotion == "angry":
        pitch = "+20Hz"
        rate = "+5%"
    else:
        pitch = "+0Hz"
        rate = "+0%"

    communicate = edge_tts.Communicate(text, AssistantVoice, pitch=pitch, rate=rate)
    await communicate.save(file_path)

# Play the generated speech
def TTS(text, func=lambda r=None: True):
    try:
        asyncio.run(TextToAudioFile(text))
        pygame.mixer.init()
        pygame.mixer.music.load("Data/speech.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            if func() is False:
                break
            pygame.time.Clock().tick(10)
        return True
    except Exception as e:
        print(f"Error in TTS: {e}")
    finally:
        try:
            func(False)
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception as e:
            print(f"Error in finally block: {e}")

# Long-text handler with chat responses
def TextToSpeech(text, func=lambda r=None: True):
    sentences = str(text).split(".")

    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

    if len(sentences) > 4 and len(text) >= 250:
        short_text = ".".join(sentences[0:2]) + ". " + random.choice(responses)
        TTS(short_text, func)
    else:
        TTS(text, func)

# Main loop for testing
if __name__ == "__main__":
    while True:
        user_input = input("Enter a text: ")
        TextToSpeech(user_input) # Use TTS instead of TextToSpeech for large texts
