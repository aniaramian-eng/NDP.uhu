
import discord, random, os
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

BASE = "https://raw.githubusercontent.com/aniaramian-eng/NDP.uhu/main/"
IMAGES = {
    "Fleur Magique": BASE + "Meta_AI_fleur_cutout_20261129_011411.png",
    "Petit Dragon": BASE + "Meta_AI_dragon_cutout_20261129_011414.png",
    "Lapin": BASE + "Meta_AI_lapin_cutout_20261129_011418.png",
    "Phoenix": BASE + "Meta_AI_phoenix_cutout_20261129_011421.png",
    "Lune de Reve": BASE + "Meta_AI_AQMuXAv5SdNZfdUY1q9Wu2AR4mGSS2vrqSl1Qj_RAQt_D3VU5Pj2RmqK_Jcp5f6Zd5g8Uawide4iAWSGr8naeaND_20261129_014121.jpg",
    "Trefle Neon": BASE + "Meta_AI_AQNcjxSoATujfQV6tXtHdndnOyGgw2dBNMlqqIH-TBn3mPTJl1ASxQl8iZdPOfSQRRYk_HaK18zYHQ9xS0Z5wVS6_20261129_014131.jpg",
    "Nuage Doux": BASE + "Meta_AI_AQOMQ8-4ToXnQln7OjJmZbQ_4cVmAcgdjWlHVjM-wGk76zrsFPNYoI2zNKcpklzSLpIn1SAcduBuhVDSp73mkA-7_20261129_014128.jpg",
    "Etoile Filante": BASE + "Meta_AI_AQP-LwESrlnkf4M5JB3UGEgRYezLi3ncLXm0W9_f2lD1Ci5i5IMyOld6_PK9Ou91nQfN4SRE82RZ4L_n5HpCA6VI_20261129_014124.jpg",
    "Papillon Pastel": BASE + "Meta_AI_AQPI2ppQGISANozcrV0vw5aXCOJzc7OJnjCeF6UDK5ycr-tdWSH2lRw4gG7RmSwzSP5vKI4xYCTfvszdrZFrcFA-_20261129_014117.jpg",
    "Coquillage Rose": BASE + "Meta_AI_AQNcjxSoATujfQV6tXtHdndnOyGgw2dBNMlqqIH-TBn3mPTJl1ASxQl8iZdPOfSQRRYk_HaK18zYHQ9xS0Z5wVS6_20261129_014131.jpg",
}
COMMONS = list(IMAGES.keys())
tours = {}

@bot.event
async def on_ready():
    print(f"Connecte {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} commandes")
    except Exception as e:
        print(e)

@bot.tree.command(name="explorer", description="Explorer le Nid de Paix - V2 avec images")
async def explorer(interaction: discord.Interaction):
    uid = interaction.user.id
    left = tours.get(uid, 3)
    if left <= 0:
        await interaction.response.send_message("Plus de tours ! Reviens dans 1h 💜", ephemeral=True)
        return
    tours[uid] = left - 1
    gains = random.sample(COMMONS, 2)
    embed = discord.Embed(title="🌸 Nid de Paix - Exploration", description=f"Tu gagnes 2 communes : **{gains[0]}**, **{gains[1]}**\nTours restants : {left-1}/3", color=0xFFB6D9)
    # Taille autocollant : petit, pas grande image
    embed.set_thumbnail(url=IMAGES[gains[0]])
    await interaction.response.send_message(embed=embed)

bot.run(TOKEN)
