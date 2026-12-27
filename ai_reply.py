"""Finds an AI model to answer with, using a key saved on this computer or a local model."""

import os

import keyring
from openai import OpenAI, OpenAIError

import details

INSTRUCTIONS = (
    "You are Jarvis, a friendly voice assistant. Answer in one or two short sentences "
    "of plain text, because your answer is read aloud."
)

# Tried from top to bottom. Each one has a free plan.
SERVICES = [
    {
        "key": ("GROQ_API_KEY", "groq"),
        "url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-20b",
        "extra": {"reasoning_effort": "low", "include_reasoning": False},
    },
    {
        "key": ("GEMINI_API_KEY", "gemini"),
        "url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-3.5-flash-lite",
        "extra": {"reasoning_effort": "low"},
    },
    {
        "key": ("NVIDIA_API_KEY", "nim"),
        "url": "https://integrate.api.nvidia.com/v1",
        "model": "nvidia/nemotron-3.5-lightning-30b-a3b",
        "extra": {"chat_template_kwargs": {"enable_thinking": False}},
    },
    {
        "key": ("OPENROUTER_API_KEY", "openrouter"),
        "url": "https://openrouter.ai/api/v1",
        "model": "openrouter/free",
        "extra": {},
    },
]

# Ollama runs AI models on this computer: https://ollama.com
LOCAL_URL = "http://127.0.0.1:11434/v1"

NOTHING_FOUND = "I have no AI model to answer with. Enter an API key in my_details.py, or start Ollama."


def saved_key(variable, name):
    """Return a key from my_details.py, the environment, or the password store that Sentinel also uses."""
    if details.api_key(name):
        return details.api_key(name)
    if os.environ.get(variable):
        return os.environ[variable]
    try:
        return keyring.get_password("sentinel", name)
    except keyring.errors.KeyringError:
        return None


def ask(client, model, question, extra):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": question},
        ],
        extra_body=extra,
    )
    return (response.choices[0].message.content or "").strip()


def ask_local(question):
    # The first answer can be slow, because the model has to load.
    client = OpenAI(api_key="ollama", base_url=LOCAL_URL, timeout=120, max_retries=0)
    models = client.models.list().data
    if not models:
        return ""
    return ask(client, models[0].id, question, {"reasoning_effort": "none"})


def Reply(question):
    if "thank you" in question:
        return "You're welcome."

    for service in SERVICES:
        key = saved_key(*service["key"])
        if not key:
            continue
        try:
            client = OpenAI(api_key=key, base_url=service["url"], timeout=20, max_retries=0)
            answer = ask(client, service["model"], question, service["extra"])
            if answer:
                return answer
        except OpenAIError as error:
            print(f"{service['key'][1]} did not answer ({type(error).__name__}). Trying the next one.")

    try:
        return ask_local(question) or NOTHING_FOUND
    except OpenAIError:
        return NOTHING_FOUND
