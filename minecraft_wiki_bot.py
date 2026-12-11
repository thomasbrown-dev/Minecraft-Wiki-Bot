import os
import re
import sys
import time
import unicodedata

import pyautogui
import wikipediaapi

try:
    # pydirectinput works better for games on Windows
    import pydirectinput as keys
except ImportError:
    keys = pyautogui

TRIGGER = "!wikipedia"
USER_AGENT = "MinecraftWikiBot/1.0 (https://github.com/thomasbrown-dev/Minecraft-Wiki-Bot)"
MAX_CHAT = 256  # minecraft cuts off anything longer

wiki = wikipediaapi.Wikipedia(user_agent=USER_AGENT, language="en")


def get_log_path():
    if sys.platform.startswith("win"):
        return os.path.join(os.environ["APPDATA"], ".minecraft", "logs", "latest.log")
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/minecraft/logs/latest.log")
    return os.path.expanduser("~/.minecraft/logs/latest.log")


def get_summary(query):
    # wikipedia titles are case sensitive, so try "alan turing" and "Alan Turing"
    for name in (query, query.title()):
        page = wiki.page(name)
        if page.exists():
            return page.summary
    return None


def make_reply(query):
    try:
        summary = get_summary(query)
    except wikipediaapi.WikipediaException:
        return "Couldn't reach Wikipedia, try again in a bit."

    if not summary:
        return f'No article found for "{query}".'
    if "may refer to" in summary.split("\n")[0]:
        return f'"{query}" is ambiguous, try something more specific.'
    return summary


def clean(text):
    for old, new in (("–", "-"), ("—", "-"), ("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(old, new)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()

    # remove the trigger so the bot doesn't answer itself, and any leading / so
    # article text can't turn into a command
    text = re.sub(re.escape(TRIGGER), "", text, flags=re.IGNORECASE)
    text = " ".join(text.split()).lstrip("/ ")

    if len(text) > MAX_CHAT:
        text = text[:MAX_CHAT - 3].rsplit(" ", 1)[0] + "..."
    return text


def say(text):
    keys.press("t")
    time.sleep(0.1)
    pyautogui.write(text)
    keys.press("enter")
    time.sleep(1)  # don't spam the server


def main():
    path = get_log_path()
    pattern = re.compile(r"\[CHAT\].*?" + re.escape(TRIGGER) + r"\s+(.+)$", re.IGNORECASE)

    while not os.path.exists(path):
        print("Waiting for Minecraft to start...")
        time.sleep(2)

    print(f"Watching {path}, keep Minecraft focused. Ctrl+C to stop.")

    with open(path, encoding="utf-8", errors="replace") as f:
        f.seek(0, os.SEEK_END)  # skip old messages
        while True:
            pos = f.tell()
            line = f.readline()

            if not line.endswith("\n"):
                f.seek(pos)  # half written line, try again
                time.sleep(1)
                if os.path.getsize(path) < pos:
                    return main()  # new latest.log, minecraft restarted
                continue

            match = pattern.search(line)
            if match:
                query = match.group(1).strip()[:100]
                print("Request:", query)
                say(clean(make_reply(query)) or "Can't show that article in chat.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped.")
