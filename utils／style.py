import discord

LUNAR = discord.Colour.from_rgb(122, 162, 255)
SUCCESS = discord.Colour.from_rgb(52, 211, 153)
WARN = discord.Colour.from_rgb(251, 191, 36)
DANGER = discord.Colour.from_rgb(248, 113, 113)
PURPLE = discord.Colour.from_rgb(167, 139, 250)
GOLD = discord.Colour.from_rgb(251, 191, 36)

def embed(title: str, description: str = "", colour: discord.Colour = LUNAR) -> discord.Embed:
    e = discord.Embed(title=title, description=description or None, colour=colour)
    e.set_footer(text="Lunar Advanced")
    return e
