from __future__ import annotations

import platform
import time

import discord
from discord import app_commands
from discord.ext import commands

from utils.checks import owner_ids
from utils.style import embed, LUNAR, SUCCESS


class Admin(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.started = time.time()

    @app_commands.command(name="panel", description="Lunar control panel")
    async def panel(self, interaction: discord.Interaction):
        if not (
            interaction.user.id in owner_ids()
            or (interaction.guild and interaction.user.guild_permissions.administrator)
        ):
            await interaction.response.send_message(
                embed=embed("Access denied", "Administrators only.", discord.Colour.red()),
                ephemeral=True,
            )
            return
        uptime = int(time.time() - self.started)
        h, m, s = uptime // 3600, (uptime % 3600) // 60, uptime % 60
        e = embed("Lunar Advanced — Control Panel", colour=LUNAR)
        e.add_field(name="Latency", value=f"`{round(self.bot.latency * 1000)}ms`", inline=True)
        e.add_field(name="Guilds", value=f"`{len(self.bot.guilds)}`", inline=True)
        e.add_field(name="Uptime", value=f"`{h}h {m}m {s}s`", inline=True)
        e.add_field(name="Python", value=f"`{platform.python_version()}`", inline=True)
        e.add_field(name="discord.py", value=f"`{discord.__version__}`", inline=True)
        e.add_field(name="Modules", value=", ".join(f"`{n}`" for n in sorted(self.bot.cogs)) or "`—`", inline=False)
        e.set_thumbnail(url=self.bot.user.display_avatar.url if self.bot.user else None)
        await interaction.response.send_message(embed=e, ephemeral=True)

    @app_commands.command(name="say", description="Speak as the bot")
    @app_commands.default_permissions(manage_messages=True)
    async def say(self, interaction: discord.Interaction, message: str):
        await interaction.response.send_message(embed=embed("Sent", colour=SUCCESS), ephemeral=True)
        await interaction.channel.send(message[:2000])

    @app_commands.command(name="sync", description="Owner: resync slash commands")
    @app_commands.command(name="serverinfo", description="Server snapshot")
    async def serverinfo(self, interaction: discord.Interaction):
        g = interaction.guild
        if not g:
            return
        e = embed("Server info", colour=LUNAR)
        e.add_field(name="Name", value=g.name, inline=True)
        e.add_field(name="Members", value=str(g.member_count), inline=True)
        e.add_field(name="Channels", value=str(len(g.channels)), inline=True)
        e.add_field(name="Roles", value=str(len(g.roles)), inline=True)
        e.add_field(name="Owner", value=str(g.owner), inline=True)
        if g.icon:
            e.set_thumbnail(url=g.icon.url)
        await interaction.response.send_message(embed=e)

    @app_commands.command(name="sync", description="Owner: resync slash commands")
    async def sync(self, interaction: discord.Interaction):
        if interaction.user.id not in owner_ids() and not await self.bot.is_owner(interaction.user):
            await interaction.response.send_message(embed=embed("Owner only"), ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        synced = await self.bot.tree.sync()
        await interaction.followup.send(embed=embed("Synced", f"**{len(synced)}** commands registered.", SUCCESS))


async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))
