"""
Lunar Advanced Discord Bot
Voice verification · Honeypot · Games · Moderation · Welcome · Admin
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("lunar")

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
OWNER_IDS = {
    int(x.strip())
    for x in os.getenv("OWNER_IDS", "").replace(" ", "").split(",")
    if x.strip().isdigit()
}

INTENTS = discord.Intents.default()
INTENTS.guilds = True
INTENTS.members = True
INTENTS.message_content = True
INTENTS.voice_states = True

COGS = [
    "cogs.verification",
    "cogs.honeypot",
    "cogs.games",
    "cogs.moderation",
    "cogs.admin",
    "cogs.help_cog",
    "cogs.welcome",
]


class LunarBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=commands.when_mentioned_or("!", "?"),
            intents=INTENTS,
            owner_ids=OWNER_IDS or None,
            help_command=None,
        )

    async def setup_hook(self) -> None:
        for ext in COGS:
            try:
                await self.load_extension(ext)
                log.info("module online  %s", ext.split(".")[-1])
            except Exception:
                log.exception("module failed %s", ext)
        try:
            synced = await self.tree.sync()
            log.info("synced %s slash commands", len(synced))
        except Exception:
            log.exception("slash sync failed")

    async def on_ready(self):
        log.info("────────────────────────────────")
        log.info("Lunar Advanced online")
        log.info("user   %s", self.user)
        log.info("id     %s", self.user.id if self.user else "?")
        log.info("guilds %s", len(self.guilds))
        log.info("────────────────────────────────")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="/help · Lunar Advanced",
            )
        )


def main():
    if not TOKEN:
        raise SystemExit("Set DISCORD_TOKEN in environment or .env")
    Path("temp_audio").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    LunarBot().run(TOKEN, log_handler=None)


if __name__ == "__main__":
    main()
