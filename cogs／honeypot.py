"""
Honeypot system — decoy channels that ban/kick anyone who posts.
Designed to catch raiders and token grabbers who mass-join and spam.
"""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from utils import storage
from utils.checks import is_admin
from utils.style import embed, DANGER, SUCCESS


class Honeypot(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.config = storage.load("honeypot.json", {"channels": [], "action": "ban", "log_channel": None})

    def _save(self):
        storage.save("honeypot.json", self.config)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        if message.channel.id not in self.config.get("channels", []):
            return
        # Staff immune
        if isinstance(message.author, discord.Member):
            if message.author.guild_permissions.manage_guild or message.author.guild_permissions.administrator:
                return
        action = self.config.get("action", "ban")
        reason = "Honeypot trip — unauthorized channel access"
        log_id = self.config.get("log_channel")
        log_ch = message.guild.get_channel(log_id) if log_id else None

        embed = discord.Embed(
            title="Honeypot triggered",
            colour=discord.Colour.dark_red(),
            description=f"**User:** {message.author} (`{message.author.id}`)\n"
                        f"**Channel:** {message.channel.mention}\n"
                        f"**Content:** ```{message.content[:500] or '(empty/embed)'}```\n"
                        f"**Action:** {action}",
        )
        try:
            await message.delete()
        except Exception:
            pass
        try:
            if action == "ban":
                await message.author.ban(reason=reason, delete_message_days=0)
            elif action == "kick":
                await message.author.kick(reason=reason)
            elif action == "timeout":
                from datetime import timedelta
                await message.author.timeout(timedelta(days=7), reason=reason)
        except discord.Forbidden:
            if log_ch:
                await log_ch.send("Honeypot fired but missing permissions.", embed=embed)
            return
        except Exception:
            return
        if log_ch:
            try:
                await log_ch.send(embed=embed)
            except Exception:
                pass

    @app_commands.command(name="honeypot_add", description="Mark a channel as honeypot")
    @app_commands.describe(channel="Decoy channel", action="ban / kick / timeout")
    @app_commands.choices(action=[
        app_commands.Choice(name="ban", value="ban"),
        app_commands.Choice(name="kick", value="kick"),
        app_commands.Choice(name="timeout", value="timeout"),
    ])
    async def honeypot_add(self, interaction: discord.Interaction, channel: discord.TextChannel, action: app_commands.Choice[str] = None):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Admin only.", ephemeral=True)
            return
        self.config.setdefault("channels", [])
        if channel.id not in self.config["channels"]:
            self.config["channels"].append(channel.id)
        if action:
            self.config["action"] = action.value
        self._save()
        await interaction.response.send_message(embed=embed("Honeypot armed", f"{channel.mention} · `{self.config.get('action', 'ban')}`", DANGER), ephemeral=True)

    @app_commands.command(name="honeypot_remove", description="Disarm honeypot on a channel")
    async def honeypot_remove(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Admin only.", ephemeral=True)
            return
        self.config["channels"] = [c for c in self.config.get("channels", []) if c != channel.id]
        self._save()
        await interaction.response.send_message(f"Removed honeypot from {channel.mention}", ephemeral=True)

    @app_commands.command(name="honeypot_log", description="Set honeypot log channel")
    async def honeypot_log(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Admin only.", ephemeral=True)
            return
        self.config["log_channel"] = channel.id
        self._save()
        await interaction.response.send_message(f"Honeypot logs → {channel.mention}", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Honeypot(bot))
