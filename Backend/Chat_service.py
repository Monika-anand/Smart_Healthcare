import socket

_original_getaddrinfo = socket.getaddrinfo


def _ipv4_only(host, port, family=0, *args, **kwargs):
    return _original_getaddrinfo(host, port, socket.AF_INET, *args, **kwargs)


socket.getaddrinfo = _ipv4_only
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE_DIR / "chatbot"))
load_dotenv(BASE_DIR / ".env")

from pdf_processor import find_passages

MODEL = "gemini-3.5-flash-lite"

RULES = """You are a healthcare education assistant.
Give general information only. Do not diagnose or prescribe doses.
For emergency warning signs, tell the person to get emergency care now.
If reference text is given, use it and name the source.
If it does not cover the question, say so before answering from general knowledge."""


def answer_question(question):
    passages = find_passages(question)
    context = "\n\n".join(f"[{source}]\n{text}" for source, text in passages)

    client = genai.Client()  # reads GEMINI_API_KEY from the environment
    interaction = client.interactions.create(
        model=MODEL,
        input=f"{RULES}\n\nReference text:\n{context or 'None'}\n\nQuestion: {question}",
    )
    return interaction.output_text