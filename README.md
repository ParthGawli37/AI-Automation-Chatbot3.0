# AI Automation Chatbot 3.0

Jarvis is a voice assistant for Windows. It listens, runs simple commands on your computer, and answers
everything else with an AI model.

## Set it up

You need Windows, a microphone and Python 3.12 or 3.13.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

`mainASSISTENTjarvis.py` is a second version that can also read the news.

## Where the AI answers come from

No key is stored in this project. Jarvis looks for one on your computer, in this order, and uses the first that works:

| Service | Name in the password store | Environment variable |
|---|---|---|
| Groq | `groq` | `GROQ_API_KEY` |
| Gemini | `gemini` | `GEMINI_API_KEY` |
| NVIDIA | `nim` | `NVIDIA_API_KEY` |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` |

If there is no key, or none of them works, Jarvis uses the first model installed in
[Ollama](https://ollama.com) on your computer. That is free and needs no key: install Ollama, then run
`ollama pull qwen3.5:4b`.

To save a key in the Windows password store, run this and paste the key when asked:

```powershell
python -m keyring set sentinel groq
```

Keys saved by Sentinel are found automatically, because Jarvis reads the same place. For the news command, save a
key from [newsapi.org](https://newsapi.org) in the same way under the name `newsapi`.

## What you can say

Open YouTube, Google, WhatsApp, Word, Excel, PowerPoint, Notepad, clock, calculator or settings. Google search,
YouTube search, send message, set alarm, tell me a joke, take a screenshot, take selfie, CPU, battery status,
introduce your self, bye.

"Shutdown" and "restart" act after one second, so save your work first.

## Good to know

- Everything Jarvis hears is saved in `voice_input.db`. Do not publish that file if it holds anything private.
- "Open code" expects PyCharm at one fixed path in `main.py`. Change it to match your computer.
- `face_test.py` is an unfinished experiment and does not run on its own.

To test the part that finds an AI model, run `python -m unittest`.
