import os
from discord.ext import commands

def owner_ids():
    raw = os.getenv("OWNER_IDS", "")
    return {int(x.strip()) for x in raw.split(",") if x.strip().isdigit()}

def is_owner():
    async def pred(ctx: commands.Context):
        return ctx.author.id in owner_ids() or await ctx.bot.is_owner(ctx.author)
    return commands.check(pred)

def is_admin():
    async def pred(ctx: commands.Context):
        if ctx.author.id in owner_ids():
            return True
        if ctx.guild and ctx.author.guild_permissions.administrator:
            return True
        return False
    return commands.check(pred)
