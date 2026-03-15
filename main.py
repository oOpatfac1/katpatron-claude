import ollama
import asyncio
import edge_tts
import pygame
import tempfile
import os
import re

VOICE = "fr-FR-DeniseNeural"  # Voix française Microsoft, très naturelle

def clean_text(text):
    text = re.sub(r'[*_#`~]', '', text)
    text = re.sub(r'\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'[^\w\s,.!?;:\'\-àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

async def speak_async(text):
    text_clean = clean_text(text)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        mp3_path = f.name
    communicate = edge_tts.Communicate(text_clean, VOICE)
    await communicate.save(mp3_path)
    pygame.mixer.init()
    pygame.mixer.music.load(mp3_path)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.quit()
    os.unlink(mp3_path)

def speak(text):
    print(f"Robot : {text}\n")
    asyncio.run(speak_async(text))

def ask_robot(question):
    response = ollama.chat(
        model="gemma3:4b",
        messages=[
            {
                "role": "system",
                "content": "Tu es un robot assistant sympa. Réponds toujours en français, de façon courte et naturelle. Maximum 2-3 phrases."
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )
    return response["message"]["content"]

if __name__ == "__main__":
    print("Robot prêt. Tape 'quit' pour quitter.\n")
    while True:
        question = input("Toi : ")
        if question.lower() == "quit":
            break
        reponse = ask_robot(question)
        speak(reponse)