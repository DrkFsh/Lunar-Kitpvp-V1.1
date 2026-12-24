from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from utils.style import LUNAR, SUCCESS, DANGER, PURPLE, GOLD


def page(title, desc, colour):
    e = discord.Embed(title=title, description=desc, colour=colour)
    e.set_footer(text="Lunar Advanced · use the buttons")
    return e


PAGES = [
    page(
        "Lunar Advanced",
        "Premium modular bot.\n\n"
        "**Modules**\n"
        "Verification · Honeypot · Games · Moderation · Welcome · Admin\n\n"
        "Navigate with the buttons below.",
        LUNAR,
    ),
    page(
        "Voice verification",
        "`/verify` — join VC first; bot speaks your code\n"
        "`/verify_code` — submit the code → **Verified** role\n"
        "`/verify_config` — admin settings\n\n"
        "Requires FFmpeg on the host + Connect/Speak permissions.",
        SUCCESS,
    ),
    page(
        "Honeypot",
        "`/honeypot_add` — arm a decoy channel\n"
        "`/honeypot_remove` — disarm\n"
        "`/honeypot_log` — private log channel\n\n"
        "Non-staff who post are banned, kicked, or timed out.",
        DANGER,
    ),
    page(
        "Games & economy",
        "`/blackjack` `/trivia` `/hangman` `/guess`\n"
        "`/connect4` `/rps` `/coinflip`\n"
        "`/balance` `/daily` (+100 coins / 24h)",
        PURPLE,
    ),
    page(
        "Staff tools",
        "`/purge` `/kick` `/ban` `/timeout` `/slowmode`\n"
        "`/panel` `/serverinfo` `/say` `/sync`\n"
        "`/welcome_config`",
        GOLD,
    ),
]


class HelpView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.i = 0

    def embed(self):
        e = PAGES[self.i]
        e.set_footer(text=f"Lunar Advanced · {self.i + 1}/{len(PAGES)}")
        return e

    @discord.ui.button(label="◀", style=discord.ButtonStyle.secondary)
    async def prev(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.i = (self.i - 1) % len(PAGES)
        await interaction.response.edit_message(embed=self.embed(), view=self)

    @discord.ui.button(label="▶", style=discord.ButtonStyle.primary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.i = (self.i + 1) % len(PAGES)
        await interaction.response.edit_message(embed=self.embed(), view=self)

    @discord.ui.button(label="Close", style=discord.ButtonStyle.danger)
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="Help closed.", embed=None, view=None)


class HelpCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="help", description="Beautiful paged help menu")
    async def help(self, interaction: discord.Interaction):
        view = HelpView()
        await interaction.response.send_message(embed=view.embed(), view=view, ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(HelpCog(bot))
