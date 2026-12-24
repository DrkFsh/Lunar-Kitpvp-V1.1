from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from utils import storage
from utils.style import embed, LUNAR, SUCCESS


class Welcome(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.config = storage.load("welcome.json", {
            "channel_id": None,
            "enabled": True,
            "message": "Welcome {user} to **{server}**. Read the rules and run `/verify` if required.",
        })

    def _save(self):
        storage.save("welcome.json", self.config)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if not self.config.get("enabled", True):
            return
        ch_id = self.config.get("channel_id")
        ch = member.guild.get_channel(ch_id) if ch_id else None
        if not ch:
            return
        text = (self.config.get("message") or "").format(
            user=member.mention, server=member.guild.name, name=member.display_name
        )
        e = embed("New member", text, SUCCESS)
        e.set_thumbnail(url=member.display_avatar.url)
        e.add_field(name="Account", value=f"`{member.id}`", inline=True)
        try:
            await ch.send(embed=e)
        except Exception:
            pass

    @app_commands.command(name="welcome_config", description="Configure welcome messages")
    @app_commands.default_permissions(administrator=True)
    async def welcome_config(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel = None,
        enabled: bool = True,
        message: str = None,
    ):
        if channel:
            self.config["channel_id"] = channel.id
        self.config["enabled"] = enabled
        if message:
            self.config["message"] = message[:500]
        self._save()
        await interaction.response.send_message(
            embed=embed("Welcome updated", f"Enabled: `{enabled}`", LUNAR), ephemeral=True
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Welcome(bot))
