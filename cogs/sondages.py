import discord
from discord.ext import commands
from discord import app_commands

number_emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

class Sondages(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="sondage", description="Créer un sondage rapide avec oui/non")
    @app_commands.describe(question="La question du sondage")
    async def sondage(self, interaction: discord.Interaction, question: str):
        embed = discord.Embed(
            title="📊 Nouveau sondage",
            description=question,
            color=discord.Color.blurple()
        )
        embed.set_footer(text=f"Sondage proposé par {interaction.user.display_name}")
        msg = await interaction.channel.send(embed=embed)
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")
        await interaction.response.send_message("Sondage créé avec succès !", ephemeral=True)

    @app_commands.command(name="sondage_multi", description="Créer un sondage avec plusieurs choix (jusqu’à 10)")
    @app_commands.describe(
        question="La question du sondage",
        options="Les choix séparés par des virgules",
        role="Nom du rôle autorisé à voter (optionnel)",
        image_url="URL d'une image (optionnel)"
    )
    async def sondage_multi(self, interaction: discord.Interaction, question: str, options: str, role: str = None, image_url: str = None):
        choix = [opt.strip() for opt in options.split(",") if opt.strip()]
        if not 2 <= len(choix) <= 10:
            await interaction.response.send_message("Tu dois fournir entre 2 et 10 choix.", ephemeral=True)
            return

        description = "\n".join(f"{number_emojis[i]} {opt}" for i, opt in enumerate(choix))
        embed = discord.Embed(
            title="📊 Sondage anonyme",
            description=f"**{question}**\n\n{description}",
            color=discord.Color.blurple()
        )
        embed.set_footer(text="Vote en cliquant sur une réaction")

        if image_url:
            embed.set_image(url=image_url)

        msg = await interaction.channel.send(embed=embed)
        for i in range(len(choix)):
            await msg.add_reaction(number_emojis[i])

        await interaction.response.send_message("✅ Sondage lancé avec succès !", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Sondages(bot))