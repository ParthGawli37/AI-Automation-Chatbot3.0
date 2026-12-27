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

## Enter your keys and mobile numbers

The first start makes a file named `my_details.py`. Open it and replace these texts:

| Text | Put in |
|---|---|
| `ENTER API KEY HERE` | An API key. One of Groq, Gemini, NVIDIA (`nim`) or OpenRouter is enough |
| `ENTER MOBILE NUMBER HERE` | The number of the person to message on WhatsApp, with its country code, such as `+91` |

Then start Jarvis again. Git ignores `my_details.py`, so your keys and numbers stay on your computer. Don't put them in
`my_details.example.py`, because that file is published.

`newsapi` is for the news command and needs a key from [newsapi.org](https://newsapi.org).

## Where the AI answers come from

Jarvis tries Groq, Gemini, NVIDIA and OpenRouter in that order, and uses the first one with a key that works. If there
is none, it uses the first model installed in [Ollama](https://ollama.com) on your computer. That is free and needs no
key: install Ollama, then run `ollama pull qwen3.5:4b`.

A key can also come from an environment variable (`GROQ_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`,
`OPENROUTER_API_KEY`, `NEWS_API_KEY`) or from the Windows password store:

```powershell
python -m keyring set sentinel groq
```

Keys saved by Sentinel are found automatically, because Jarvis reads the same place.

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
