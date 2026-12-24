"""
Advanced mini-games: Blackjack, Hangman, Trivia, Connect Four, Rock-Paper-Scissors streak, Coinflip economy hooks.
"""
from __future__ import annotations

import asyncio
import random
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from utils import storage
from utils.style import embed, LUNAR, SUCCESS, GOLD, PURPLE

TRIVIA = [
    ("What year did Discord launch?", ["2015", "2014", "2016", "2013"], 0),
    ("How many lives does a cat mythically have?", ["7", "9", "5", "3"], 1),
    ("What is the capital of the Netherlands?", ["Amsterdam", "Rotterdam", "The Hague", "Utrecht"], 0),
    ("In Minecraft, what ore is needed for an anvil?", ["Iron", "Diamond", "Gold", "Netherite"], 0),
    ("What does PvP stand for?", ["Player versus Player", "Power versus Power", "Point versus Point", "Play versus Play"], 0),
    ("Binary of decimal 2?", ["10", "11", "01", "100"], 0),
    ("Largest planet in our solar system?", ["Jupiter", "Saturn", "Earth", "Neptune"], 0),
    ("HTML stands for?", ["HyperText Markup Language", "HighText Machine Language", "HyperTool Multi Language", "None"], 0),
]

HANG_WORDS = [
    "minecraft", "diamond", "nether", "discord", "lunar", "assassin", "warrior",
    "pyramid", "galaxy", "phantom", "crystal", "shadow", "blizzard", "ember",
]


class BlackjackView(discord.ui.View):
    def __init__(self, player: discord.Member, deck: list, p_hand: list, d_hand: list):
        super().__init__(timeout=60)
        self.player = player
        self.deck = deck
        self.p_hand = p_hand
        self.d_hand = d_hand
        self.finished = False

    def value(self, hand: list) -> int:
        total, aces = 0, 0
        for c in hand:
            if c in ("J", "Q", "K"):
                total += 10
            elif c == "A":
                aces += 1
                total += 11
            else:
                total += int(c)
        while total > 21 and aces:
            total -= 10
            aces -= 1
        return total

    def hand_str(self, hand: list, hide=False) -> str:
        if hide:
            return f"{hand[0]} · ??"
        return " · ".join(hand)

    async def end(self, interaction: discord.Interaction, title: str):
        self.finished = True
        for c in self.children:
            c.disabled = True
        pv, dv = self.value(self.p_hand), self.value(self.d_hand)
        embed = discord.Embed(title=title, colour=discord.Colour.from_rgb(251, 191, 36))
        embed.set_footer(text="Lunar Advanced · Games")
        embed.add_field(name=f"You ({pv})", value=self.hand_str(self.p_hand), inline=False)
        embed.add_field(name=f"Dealer ({dv})", value=self.hand_str(self.d_hand), inline=False)
        await interaction.response.edit_message(embed=embed, view=self)
        self.stop()

    @discord.ui.button(label="Hit", style=discord.ButtonStyle.primary)
    async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player.id or self.finished:
            await interaction.response.defer()
            return
        self.p_hand.append(self.deck.pop())
        if self.value(self.p_hand) > 21:
            await self.end(interaction, "Bust — dealer wins")
            return
        embed = discord.Embed(title="♠ Blackjack", colour=discord.Colour.from_rgb(122, 162, 255))
        embed.set_footer(text="Lunar Advanced · Games")
        embed.add_field(name=f"You ({self.value(self.p_hand)})", value=self.hand_str(self.p_hand), inline=False)
        embed.add_field(name="Dealer", value=self.hand_str(self.d_hand, hide=True), inline=False)
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Stand", style=discord.ButtonStyle.secondary)
    async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player.id or self.finished:
            await interaction.response.defer()
            return
        while self.value(self.d_hand) < 17:
            self.d_hand.append(self.deck.pop())
        pv, dv = self.value(self.p_hand), self.value(self.d_hand)
        if dv > 21 or pv > dv:
            title = "You win"
        elif pv == dv:
            title = "Push"
        else:
            title = "Dealer wins"
        await self.end(interaction, title)


class TriviaView(discord.ui.View):
    def __init__(self, answer_idx: int, options: list[str], author_id: int):
        super().__init__(timeout=30)
        self.answer_idx = answer_idx
        self.author_id = author_id
        self.locked = False
        for i, opt in enumerate(options):
            self.add_item(TriviaButton(i, opt, self))


class TriviaButton(discord.ui.Button):
    def __init__(self, idx: int, label: str, parent: TriviaView):
        super().__init__(label=label[:80], style=discord.ButtonStyle.secondary)
        self.idx = idx
        self.parent_view = parent

    async def callback(self, interaction: discord.Interaction):
        if self.parent_view.locked:
            await interaction.response.defer()
            return
        if interaction.user.id != self.parent_view.author_id:
            await interaction.response.send_message("This isn't your trivia round.", ephemeral=True)
            return
        self.parent_view.locked = True
        correct = self.idx == self.parent_view.answer_idx
        for c in self.parent_view.children:
            c.disabled = True
            if isinstance(c, TriviaButton) and c.idx == self.parent_view.answer_idx:
                c.style = discord.ButtonStyle.success
            elif isinstance(c, TriviaButton) and c.idx == self.idx and not correct:
                c.style = discord.ButtonStyle.danger
        msg = "Correct." if correct else "Wrong."
        await interaction.response.edit_message(content=msg, view=self.parent_view)


class ConnectFour:
    def __init__(self):
        self.board = [[0] * 7 for _ in range(6)]
        self.turn = 1

    def drop(self, col: int, player: int) -> bool:
        if col < 0 or col > 6:
            return False
        for r in range(5, -1, -1):
            if self.board[r][col] == 0:
                self.board[r][col] = player
                return True
        return False

    def render(self) -> str:
        sym = {0: "⚫", 1: "🔴", 2: "🟡"}
        lines = ["".join(sym[c] for c in row) for row in self.board]
        return "\n".join(lines) + "\n1️⃣2️⃣3️⃣4️⃣5️⃣6️⃣7️⃣"

    def winner(self) -> int:
        b = self.board
        for r in range(6):
            for c in range(7):
                p = b[r][c]
                if not p:
                    continue
                for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    if all(0 <= r + dr * i < 6 and 0 <= c + dc * i < 7 and b[r + dr * i][c + dc * i] == p for i in range(4)):
                        return p
        if all(b[0][c] for c in range(7)):
            return -1
        return 0


class C4View(discord.ui.View):
    def __init__(self, p1: discord.Member, p2: discord.Member):
        super().__init__(timeout=180)
        self.p1, self.p2 = p1, p2
        self.game = ConnectFour()
        for i in range(7):
            self.add_item(C4Button(i, self))

    def current(self):
        return self.p1 if self.game.turn == 1 else self.p2


class C4Button(discord.ui.Button):
    def __init__(self, col: int, parent: C4View):
        super().__init__(label=str(col + 1), style=discord.ButtonStyle.primary, row=0 if col < 5 else 1)
        self.col = col
        self.parent_view = parent

    async def callback(self, interaction: discord.Interaction):
        g = self.parent_view
        if interaction.user.id != g.current().id:
            await interaction.response.send_message("Not your turn.", ephemeral=True)
            return
        if not g.game.drop(self.col, g.game.turn):
            await interaction.response.send_message("Column full.", ephemeral=True)
            return
        w = g.game.winner()
        board = g.game.render()
        if w:
            for c in g.children:
                c.disabled = True
            if w == -1:
                text = f"Draw.\n{board}"
            else:
                winner = g.p1 if w == 1 else g.p2
                text = f"**{winner.display_name}** wins.\n{board}"
            await interaction.response.edit_message(content=text, view=g)
            g.stop()
            return
        g.game.turn = 2 if g.game.turn == 1 else 1
        await interaction.response.edit_message(
            content=f"Connect Four — turn: **{g.current().display_name}**\n{board}",
            view=g,
        )


class Games(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.hang: dict[int, dict] = {}
        self.bal = storage.load("economy.json", {})

    def _save_econ(self):
        storage.save("economy.json", self.bal)

    def money(self, uid: int) -> int:
        return int(self.bal.get(str(uid), 100))

    def add_money(self, uid: int, amt: int):
        self.bal[str(uid)] = self.money(uid) + amt
        self._save_econ()

    @app_commands.command(name="blackjack", description="Play blackjack vs the dealer")
    async def blackjack(self, interaction: discord.Interaction):
        ranks = [str(x) for x in range(2, 11)] + ["J", "Q", "K", "A"]
        deck = ranks * 4
        random.shuffle(deck)
        p = [deck.pop(), deck.pop()]
        d = [deck.pop(), deck.pop()]
        view = BlackjackView(interaction.user, deck, p, d)
        embed = discord.Embed(title="♠ Blackjack", colour=discord.Colour.from_rgb(122, 162, 255))
        embed.set_footer(text="Lunar Advanced · Games")
        embed.add_field(name=f"You ({view.value(p)})", value=view.hand_str(p), inline=False)
        embed.add_field(name="Dealer", value=view.hand_str(d, hide=True), inline=False)
        await interaction.response.send_message(embed=embed, view=view)

    @app_commands.command(name="trivia", description="Multiple-choice trivia")
    async def trivia(self, interaction: discord.Interaction):
        q, opts, ans = random.choice(TRIVIA)
        view = TriviaView(ans, opts, interaction.user.id)
        await interaction.response.send_message(f"**Trivia**\n{q}", view=view)

    @app_commands.command(name="hangman", description="Guess the word")
    async def hangman(self, interaction: discord.Interaction):
        word = random.choice(HANG_WORDS)
        self.hang[interaction.user.id] = {"word": word, "guessed": set(), "left": 6}
        hidden = " ".join("_" for _ in word)
        await interaction.response.send_message(
            f"**Hangman** — 6 lives\n`{hidden}`\nGuess with `/guess letter:`"
        )

    @app_commands.command(name="guess", description="Hangman letter guess")
    async def guess(self, interaction: discord.Interaction, letter: str):
        st = self.hang.get(interaction.user.id)
        if not st:
            await interaction.response.send_message("Start with `/hangman`.", ephemeral=True)
            return
        letter = letter.lower().strip()[:1]
        if not letter.isalpha():
            await interaction.response.send_message("Letter only.", ephemeral=True)
            return
        if letter in st["guessed"]:
            await interaction.response.send_message("Already guessed.", ephemeral=True)
            return
        st["guessed"].add(letter)
        if letter not in st["word"]:
            st["left"] -= 1
        disp = " ".join(c if c in st["guessed"] else "_" for c in st["word"])
        if all(c in st["guessed"] for c in st["word"]):
            self.hang.pop(interaction.user.id, None)
            self.add_money(interaction.user.id, 25)
            await interaction.response.send_message(f"You got it: **{st['word']}** (+25 coins)")
            return
        if st["left"] <= 0:
            self.hang.pop(interaction.user.id, None)
            await interaction.response.send_message(f"Dead. Word was **{st['word']}**")
            return
        await interaction.response.send_message(f"`{disp}` · lives **{st['left']}** · guessed {', '.join(sorted(st['guessed']))}")

    @app_commands.command(name="connect4", description="Challenge someone to Connect Four")
    async def connect4(self, interaction: discord.Interaction, opponent: discord.Member):
        if opponent.bot or opponent.id == interaction.user.id:
            await interaction.response.send_message("Pick a real opponent.", ephemeral=True)
            return
        view = C4View(interaction.user, opponent)
        await interaction.response.send_message(
            f"Connect Four: {interaction.user.mention} (🔴) vs {opponent.mention} (🟡)\n"
            f"Turn: **{interaction.user.display_name}**\n{view.game.render()}",
            view=view,
        )

    @app_commands.command(name="rps", description="Rock paper scissors")
    @app_commands.describe(choice="Your pick")
    @app_commands.choices(choice=[
        app_commands.Choice(name="Rock", value="rock"),
        app_commands.Choice(name="Paper", value="paper"),
        app_commands.Choice(name="Scissors", value="scissors"),
    ])
    async def rps(self, interaction: discord.Interaction, choice: app_commands.Choice[str]):
        bot_pick = random.choice(["rock", "paper", "scissors"])
        you = choice.value
        wins = {("rock", "scissors"), ("scissors", "paper"), ("paper", "rock")}
        if you == bot_pick:
            result = "Tie"
        elif (you, bot_pick) in wins:
            result = "You win"
            self.add_money(interaction.user.id, 10)
        else:
            result = "You lose"
        await interaction.response.send_message(f"You **{you}** vs **{bot_pick}** → **{result}**")

    @app_commands.command(name="coinflip", description="Flip a coin (optional bet)")
    @app_commands.describe(bet="Coins to bet (optional)", side="heads or tails")
    async def coinflip(self, interaction: discord.Interaction, side: str = "heads", bet: int = 0):
        side = side.lower()
        if side not in ("heads", "tails"):
            await interaction.response.send_message("heads or tails", ephemeral=True)
            return
        bal = self.money(interaction.user.id)
        if bet < 0 or bet > bal:
            await interaction.response.send_message(f"Invalid bet. Balance: {bal}", ephemeral=True)
            return
        outcome = random.choice(["heads", "tails"])
        if bet:
            if side == outcome:
                self.add_money(interaction.user.id, bet)
                msg = f"**{outcome}** — you win **{bet}** (bal {self.money(interaction.user.id)})"
            else:
                self.add_money(interaction.user.id, -bet)
                msg = f"**{outcome}** — you lose **{bet}** (bal {self.money(interaction.user.id)})"
        else:
            msg = f"**{outcome}**"
        await interaction.response.send_message(msg)

    @app_commands.command(name="balance", description="Check coin balance")
    async def balance(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        m = member or interaction.user
        e = discord.Embed(title="Balance", description=f"**{m.display_name}** · **{self.money(m.id)}** coins", colour=discord.Colour.teal())
        e.set_footer(text="Lunar Advanced")
        await interaction.response.send_message(embed=e)

    @app_commands.command(name="daily", description="Claim daily coins")
    async def daily(self, interaction: discord.Interaction):
        daily = storage.load("daily.json", {})
        import time
        uid = str(interaction.user.id)
        now = time.time()
        last = float(daily.get(uid, 0))
        if now - last < 86400:
            left = int(86400 - (now - last))
            await interaction.response.send_message(f"Come back in **{left // 3600}h {(left % 3600) // 60}m**", ephemeral=True)
            return
        daily[uid] = now
        storage.save("daily.json", daily)
        self.add_money(interaction.user.id, 100)
        e = discord.Embed(title="Daily claimed", description=f"**+100** coins\nBalance: **{self.money(interaction.user.id)}**", colour=discord.Colour.gold())
        e.set_footer(text="Lunar Advanced")
        await interaction.response.send_message(embed=e)


async def setup(bot: commands.Bot):
    await bot.add_cog(Games(bot))
