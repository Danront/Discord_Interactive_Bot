import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

load_dotenv()

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Chargement des cogs AU DÉMARRAGE
@bot.event
async def on_ready():
    print(f"{bot.user} est prêt !")

    # Charger les cogs D'ABORD
    try:
        await bot.load_extension("cogs.sondages")
        await bot.load_extension("cogs.jeux")
        print("✅ Cogs chargés.")
    except Exception as e:
        print(f"❌ Erreur lors du chargement des cogs : {e}")

    # Puis synchroniser les commandes
    try:
        synced = await bot.tree.sync()
        print(f"🔁 Commandes slash synchronisées : {len(synced)}")
    except Exception as e:
        print(f"❌ Erreur de synchronisation : {e}")

# Démarrage du bot
bot.run(os.getenv("DISCORD_TOKEN"))