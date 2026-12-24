from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands
from utils.style import embed, SUCCESS, DANGER, WARN


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="purge", description="Delete recent messages")
    @app_commands.describe(amount="1-100")
    @app_commands.default_permissions(manage_messages=True)
    async def purge(self, interaction: discord.Interaction, amount: app_commands.Range[int, 1, 100]):
        if not interaction.channel or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message("Text channels only.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(embed=embed("Purged", f"Deleted **{len(deleted)}** messages.", SUCCESS), ephemeral=True)

    @app_commands.command(name="kick", description="Kick a member")
    @app_commands.default_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
        if member.top_role >= interaction.user.top_role and interaction.user.id != interaction.guild.owner_id:
            await interaction.response.send_message("You can't kick that member.", ephemeral=True)
            return
        await member.kick(reason=reason)
        await interaction.response.send_message(embed=embed("Kicked", f"**{member}**\n{reason}", WARN))

    @app_commands.command(name="ban", description="Ban a member")
    @app_commands.default_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
        if member.top_role >= interaction.user.top_role and interaction.user.id != interaction.guild.owner_id:
            await interaction.response.send_message("You can't ban that member.", ephemeral=True)
            return
        await member.ban(reason=reason, delete_message_days=0)
        await interaction.response.send_message(embed=embed("Banned", f"**{member}**\n{reason}", DANGER))

    @app_commands.command(name="timeout", description="Timeout a member")
    @app_commands.default_permissions(moderate_members=True)
    async def timeout(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        minutes: app_commands.Range[int, 1, 40320],
        reason: str = "No reason",
    ):
        from datetime import timedelta
        await member.timeout(timedelta(minutes=minutes), reason=reason)
        await interaction.response.send_message(f"Timed out **{member}** for **{minutes}m** · {reason}")

    @app_commands.command(name="untimeout", description="Remove timeout")
    @app_commands.default_permissions(moderate_members=True)
    async def untimeout(self, interaction: discord.Interaction, member: discord.Member):
        await member.timeout(None)
        await interaction.response.send_message(f"Removed timeout from **{member}**")

    @app_commands.command(name="slowmode", description="Set channel slowmode")
    @app_commands.default_permissions(manage_channels=True)
    async def slowmode(self, interaction: discord.Interaction, seconds: app_commands.Range[int, 0, 21600]):
        if not isinstance(interaction.channel, discord.TextChannel):
            return
        await interaction.channel.edit(slowmode_delay=seconds)
        await interaction.response.send_message(f"Slowmode set to **{seconds}s**")


async def setup(bot: commands.Bot):
    await bot.add_cog(Moderation(bot))
