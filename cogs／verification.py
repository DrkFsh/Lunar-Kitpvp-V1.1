"""
Voice verification — user joins a voice channel, bot speaks a one-time code.
Typing the code grants Verified role. Designed for raid resistance.
"""
from __future__ import annotations

import asyncio
import os
import random
import string
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

from utils import storage
from utils.style import embed, LUNAR, SUCCESS, DANGER, WARN

TEMP = Path(__file__).resolve().parent.parent / "temp_audio"
TEMP.mkdir(exist_ok=True)


def _code(n: int = 5) -> str:
    # Avoid ambiguous chars
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(random.choice(alphabet) for _ in range(n))


class Verification(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.pending: dict[int, str] = {}  # user_id -> code
        self.config = storage.load(
            "verification.json",
            {
                "role_name": "Verified",
                "voice_channel_id": None,
                "log_channel_id": None,
                "enabled": True,
            },
        )

    def _save(self):
        storage.save("verification.json", self.config)

    async def _tts_file(self, text: str, uid: int) -> Path:
        from gtts import gTTS

        path = TEMP / f"verify_{uid}.mp3"
        # Run TTS in executor so we don't block
        def make():
            tts = gTTS(text=text, lang="en")
            tts.save(str(path))

        await asyncio.to_thread(make)
        return path

    @app_commands.command(name="verify", description="Start voice verification")
    async def verify(self, interaction: discord.Interaction):
        if not self.config.get("enabled", True):
            await interaction.response.send_message(embed=embed("Verification disabled", colour=WARN), ephemeral=True)
            return
        if not interaction.guild or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("Use this in a server.", ephemeral=True)
            return

        member = interaction.user
        role_name = self.config.get("role_name", "Verified")
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if role and role in member.roles:
            await interaction.response.send_message(embed=embed("Already verified", "You already have access.", SUCCESS), ephemeral=True)
            return

        if not member.voice or not member.voice.channel:
            await interaction.response.send_message(
                embed=embed("Join voice first", "Enter a voice channel, then run `/verify` again.", WARN),
                ephemeral=True,
            )
            return

        code = _code(5)
        self.pending[member.id] = code
        spoken = f"Your verification code is: {' '.join(code)}"

        await interaction.response.defer(ephemeral=True)
        try:
            path = await self._tts_file(spoken, member.id)
        except Exception as e:
            await interaction.followup.send(f"TTS failed: `{e}` — type this code: **`{code}`**", ephemeral=True)
            return

        vc = member.voice.channel
        try:
            if interaction.guild.voice_client:
                await interaction.guild.voice_client.disconnect(force=True)
            voice = await vc.connect(reconnect=False, timeout=15)
        except Exception as e:
            await interaction.followup.send(
                f"Could not join voice (`{e}`). Your code is **`{code}`** — use `/verify_code`.",
                ephemeral=True,
            )
            return

        try:
            source = discord.FFmpegPCMAudio(str(path))
            done = asyncio.Event()

            def after(err):
                done.set()

            voice.play(source, after=after)
            await asyncio.wait_for(done.wait(), timeout=30)
        except Exception:
            await interaction.followup.send(
                f"Playback issue. Your code is **`{code}`** — use `/verify_code`.",
                ephemeral=True,
            )
        else:
            await interaction.followup.send(
                "Listen for your code in voice, then run `/verify_code code:XXXXX`.",
                ephemeral=True,
            )
        finally:
            try:
                await voice.disconnect()
            except Exception:
                pass
            try:
                path.unlink(missing_ok=True)
            except Exception:
                pass

    @app_commands.command(name="verify_code", description="Submit the code you heard")
    @app_commands.describe(code="5-character code spoken by the bot")
    async def verify_code(self, interaction: discord.Interaction, code: str):
        if not interaction.guild or not isinstance(interaction.user, discord.Member):
            return
        expected = self.pending.get(interaction.user.id)
        if not expected:
            await interaction.response.send_message("No pending verification. Run `/verify` first.", ephemeral=True)
            return
        if code.strip().upper() != expected:
            await interaction.response.send_message("Incorrect code. Run `/verify` for a new one.", ephemeral=True)
            return

        self.pending.pop(interaction.user.id, None)
        role_name = self.config.get("role_name", "Verified")
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if not role:
            try:
                role = await interaction.guild.create_role(name=role_name, colour=discord.Colour.green(), reason="Verify setup")
            except Exception:
                await interaction.response.send_message("Verified role missing and could not be created.", ephemeral=True)
                return
        try:
            await interaction.user.add_roles(role, reason="Voice verification passed")
        except discord.Forbidden:
            await interaction.response.send_message("I can't assign the Verified role (move my role higher).", ephemeral=True)
            return

        await interaction.response.send_message(embed=embed("Verified", "Welcome to the server. You're clear.", SUCCESS), ephemeral=True)
        log_id = self.config.get("log_channel_id")
        if log_id:
            ch = interaction.guild.get_channel(log_id)
            if ch:
                await ch.send(f"Verified {interaction.user.mention} (`{interaction.user.id}`) via voice.")

    @app_commands.command(name="verify_config", description="Admin: configure verification")
    @app_commands.describe(role_name="Role to grant", enabled="Enable system")
    async def verify_config(
        self,
        interaction: discord.Interaction,
        role_name: str = "Verified",
        enabled: bool = True,
        log_channel: discord.TextChannel = None,
    ):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Admin only.", ephemeral=True)
            return
        self.config["role_name"] = role_name
        self.config["enabled"] = enabled
        if log_channel:
            self.config["log_channel_id"] = log_channel.id
        self._save()
        await interaction.response.send_message(
            f"Verification config saved · role `{role_name}` · enabled `{enabled}`",
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Verification(bot))
