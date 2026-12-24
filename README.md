# Lunar Advanced Discord Bot

Polished modular Discord bot with an included admin website.

## Features
- **Voice verification** — TTS code in voice → Verified role
- **Honeypot** — decoy channels (ban / kick / timeout)
- **Games** — Blackjack, Trivia, Hangman, Connect Four, RPS, Coinflip, Daily coins
- **Moderation** — purge, kick, ban, timeout, slowmode
- **Welcome** — configurable join embeds
- **Admin panel** — `/panel` uptime, latency, modules
- **Paged `/help`** — button navigation
- **`website/`** — static GitHub Pages admin dashboard

## Run
```bash
pip install -r requirements.txt
cp .env.example .env   # DISCORD_TOKEN, OWNER_IDS
python bot.py
```

Needs **FFmpeg** for voice verify. Enable **Message Content** + **Server Members** intents.

## Website
Host `website/` on GitHub Pages (Settings → Pages).
