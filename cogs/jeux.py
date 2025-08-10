import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, Button
import random
import asyncio

import json
import os

def load_questions():
    with open(os.path.join("json", "questions.json"), "r", encoding="utf-8") as f:
        return json.load(f)

class Jeux(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="game_duel", description="Duel emoji entre deux membres")
    @app_commands.describe(adversaire="La personne que tu veux défier")
    async def duel(self, interaction: discord.Interaction, adversaire: discord.Member):
        emojis = ["🔥", "💥", "⚡", "🎯", "🪄"]
        selected = random.choice(emojis)

        await interaction.response.send_message(
            f"{interaction.user.mention} a défié {adversaire.mention} !\n"
            f"Premier à envoyer **{selected}** gagne !"
        )

        def check(msg):
            return msg.content.strip() == selected and msg.author in [interaction.user, adversaire]

        try:
            msg = await self.bot.wait_for("message", check=check, timeout=15)
            await interaction.followup.send(f"🏆 {msg.author.mention} a gagné le duel !")
        except asyncio.TimeoutError:
            await interaction.followup.send("⏱️ Personne n’a répondu à temps, match nul !")

    @app_commands.command(name="game_tirage", description="Tirage au sort entre participants")
    @app_commands.describe(participants="Liste des noms séparés par virgule")
    async def tirage(self, interaction: discord.Interaction, participants: str):
        noms = [p.strip() for p in participants.split(",") if p.strip()]
        if len(noms) < 2:
            await interaction.response.send_message("🧐 Donne au moins 2 participants.")
            return
        gagnant = random.choice(noms)
        await interaction.response.send_message(f"🎉 Le gagnant est... **{gagnant}** ! Bravo !")

    @app_commands.command(name="game_reactionrapide", description="Sois le plus rapide à cliquer !")
    async def reactionrapide(self, interaction: discord.Interaction):
        class RapidButton(View):
            def __init__(self):
                super().__init__(timeout=5)
                self.winner = None

            @discord.ui.button(label="CLIQUE !", style=discord.ButtonStyle.success)
            async def click(self, button, inter: discord.Interaction):
                if self.winner is None:
                    self.winner = inter.user
                    await inter.response.send_message(f"🏆 {inter.user.mention} a gagné !")
                    self.stop()

        await interaction.response.send_message("Prépare-toi... 👀")
        await asyncio.sleep(random.randint(3, 7))
        view = RapidButton()
        await interaction.edit_original_response(content="CLIQUE VITE !!! 🐇", view=view)

    @app_commands.command(name="game_quiz", description="Lance un quiz aléatoire")
    async def quiz(self, interaction: discord.Interaction):
        q = random.choice(load_questions())
        question, choices, correct_index = q["question"], q["choices"], q["answer"]

        class QuizView(View):
            def __init__(self):
                super().__init__(timeout=30)
                self.answered = False

        view = QuizView()

        for i, choice in enumerate(choices):
            async def button_callback(inter, idx=i):
                if view.answered:
                    await inter.response.send_message("⏳ Quelqu’un a déjà répondu !", ephemeral=True)
                    return
                view.answered = True
                for child in view.children:
                    child.disabled = True

                if idx == correct_index:
                    await inter.response.edit_message(content=f"✅ Bonne réponse, {inter.user.mention} !", view=view)
                else:
                    await inter.response.edit_message(
                        content=f"❌ Mauvaise réponse, {inter.user.mention} ! La bonne réponse était **{choices[correct_index]}**.",
                        view=view
                    )

            bouton = Button(label=choice, style=discord.ButtonStyle.primary)
            bouton.callback = button_callback
            view.add_item(bouton)

        await interaction.response.send_message(f"🎲 **Quiz :** {question}", view=view)

async def setup(bot):
    await bot.add_cog(Jeux(bot))
