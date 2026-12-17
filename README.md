# Minecraft Wikipedia Bot

A small Python tool that answers questions in Minecraft chat. Type `!wikipedia <topic>` in-game and the bot looks the topic up on Wikipedia and types a short summary back into the chat.

```
<Steve>  !wikipedia Iceland
<You>    Iceland is a Nordic island country ...
```

It works in singleplayer and on multiplayer servers, and anyone in chat can trigger it. It is a client-side script, so it doesn't need a mod or any server access.

## How it works

Minecraft writes every chat message to `latest.log`. The bot:

1. **Tails the log** and picks up only new lines.
2. **Detects requests**: chat messages containing the trigger phrase (`!wikipedia` by default).
3. **Queries Wikipedia** through the [Wikipedia-API](https://pypi.org/project/Wikipedia-API/) library.
4. **Cleans the summary** so it is safe and short enough for chat.
5. **Types the reply** into the game by opening chat, entering the text and pressing Enter.

## Getting started

**Requirements:** Python 3.9+ and Minecraft Java Edition. Works with the latest Minecraft version. Built and used on Windows. The macOS and Linux log locations are supported but have not been tested.

**Compatibility:** The bot has only been tested with vanilla Minecraft launched from the default launcher. Other launchers (Prism, MultiMC, etc.) and clients might work, but have not been tested. If it doesn't work for you, the bot is most likely looking for `latest.log` in the wrong place. Point it at the folder your game actually uses with the `--log-path` option (see [Options](#options)):

```bash
python minecraft_wiki_bot.py --log-path "C:\path\to\your\game\logs\latest.log"
```

```bash
pip install -r requirements.txt
python minecraft_wiki_bot.py
```

Then join a world, keep the Minecraft window focused, and send `!wikipedia <topic>` in chat. Press `Ctrl+C` in the terminal to stop the bot.


> **Before you run it:** Replace the `USER_AGENT` at the top of `minecraft_wiki_bot.py` with a link or email that helps Wikimedia reach you, such as:
> ```python
> USER_AGENT = "MinecraftWikiBot/1.0 (https://github.com/YOUR-USERNAME)"
> ```
> Wikimedia requires API clients to identify themselves.


## Options

| Option | Default | Description |
| --- | --- | --- |
| `--trigger` | `!wikipedia` | Chat phrase that triggers the bot |
| `--language` | `en` | Wikipedia language edition (`de`, `fr`, `es`, ...) |
| `--log-path` | auto-detected | Path to `latest.log` (useful for custom launchers such as Prism or MultiMC) |
| `--interval` | `1.0` | Seconds between log checks |
| `-v`, `--verbose` | off | Print every new log line, for debugging |

Example: `python minecraft_wiki_bot.py --language de --trigger "!wiki"`

Further settings (chat key, reply cooldown, and so on) are constants at the top of `minecraft_wiki_bot.py`.

## Design notes

A few things the bot handles that a naive version would get wrong:

- **Each request is answered once.** The log is read incrementally by file position, so a request isn't repeated every poll. History from before the bot started is ignored, and a restart of Minecraft (a fresh `latest.log`) is detected.
- **Safe chat output.** Summaries are flattened to one line because a newline would send a half message and type the rest as game key presses. Leading `/` characters are stripped so article text can never run as a command. The trigger phrase is removed from replies so the bot can't set itself off.
- **Fits Minecraft's 256-character chat limit.** Replies are cut at a sentence boundary where possible, otherwise at a word with `...`.
- **Graceful failures.** Network errors, missing articles and disambiguation pages ("Mercury may refer to...") each get a clear reply, and a failure never spams chat or keystrokes.

## Limitations

- Replies are typed with simulated key presses, so the Minecraft window must stay focused and the keyboard is in use while the bot types.
- Only characters that can be typed on a keyboard are sent. Accents are simplified (`é` becomes `e`), and languages with non-Latin scripts will not display properly.
- Automated chat may be against the rules on some servers. Check before using it on one.

## Ideas for future work

- Optionally split long summaries across several messages
- Per-player cooldowns to prevent spam
- Reading chat through a Fabric/Forge mod instead of the log and keyboard simulation
