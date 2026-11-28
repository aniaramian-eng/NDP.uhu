import 【entity-discord¦canonical_name=discord】
from 【entity-discord¦canonical_name=discord】.ext import commands
import json, os, random, time
from datetime import datetime, timedelta

TOKEN = os.getenv("DISCORD_TOKEN") or os.getenv("TOKEN")

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def load_json(name, default):
    if os.path.exists(name):
        try:
            with open(name, "r", encoding="utf-8") as f:
                return json.load(f)
        except: return default
    return default
def save_json(name, data):
    with open(name, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

users = load_json("nid_users.json", {})
jackpots = load_json("nid_jackpots.json", {})
config = load_json("nid_config.json", {})

COMMUNS = ["Fleur magique neon","Trefle neon","Plume magique","Galet lumineux","Lapin neon","Potion cosmique","Papillon de cristal","Grimoire enchante","Lanterne feerique","Lune de reve"]
RARES = ["Larme d'etoile","Souffle de fee","Couronne des etoiles","Oeuf de dragon astral","Sablier d'eternite","Esprit des bois","Cle enchantee","Grain de reve","Champignon celeste","Carte des murmures"]
EPIQUES = ["Cristal astral","Renard des etoiles","Orbe enchante","Aile celeste","Rose eternelle","Gardienne feerique","Chateau des reves","Licorne cosmique","Fragment de lune","Poussiere d'etoile"]
LEGENDS = ["Dragon Celeste","Reine des Fees","Ange de l'Aube","Gardien du Nid","Etoile Supreme","Phenix Astral","Sirene Celeste","Loup de Lumiere","Papillon Supreme","Fleur Divine"]

TRANSFO = {
    "Fleur magique neon": (10, "Fleur Eternelle"),
    "Trefle neon": (10, "Trefle porte-bonheur"),
    "Plume magique": (7, "Phoenix"),
    "Galet lumineux": (7, "Diamant"),
    "Lapin neon": (5, "Lapin Royal"),
    "Potion cosmique": (7, "Potion Eternelle"),
    "Papillon de cristal": (10, "Papillon d'Or"),
    "Grimoire enchante": (7, "Grimoire Legendaire"),
    "Lanterne feerique": (7, "Lanterne d'Or"),
    "Lune de reve": (10, "Lune Eternelle"),
}

def get_user(uid):
    uid = str(uid)
    if uid not in users:
        users[uid] = {"inv": {}, "tours": 3, "last_refill": time.time(), "specials": []}
    return users[uid]

def add_card(uid, name, n=1):
    u = get_user(uid)
    u["inv"][name] = u["inv"].get(name, 0) + n
    save_json("nid_users.json", users)

def refill(u):
    now = time.time()
    if now - u.get("last_refill", 0) >= 3600:
        u["tours"] = 3
        u["last_refill"] = now
        return True
    return False

def roll():
    r = random.random()*100
    if r < 2: return ("JACKPOT", random.choice(list(jackpots.keys())) if jackpots else "Carte Jackpot Mystere")
    if r < 7: return ("LEGENDAIRE", random.choice(LEGENDS))
    if r < 17: return ("EPIQUE", random.choice(EPIQUES))
    if r < 35: return ("RARE", random.choice(RARES))
    if r < 60: return ("BONUS", None)
    return ("COMMUN", random.choice(COMMUNS))

@bot.event
async def on_ready():
    print(f"Connecte: {bot.user}")
    try:
        await bot.tree.sync()
        print("Slash sync OK")
    except Exception as e:
        print("Sync err", e)

@bot.tree.command(name="explorer", description="Explorer avec la machine - 3 tours, +3 tours apres 1h")
async def explorer(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    refill(u)
    if u["tours"] <= 0:
        rest = 3600 - (time.time() - u.get("last_refill", time.time()))
        mins = int(rest//60)
        await interaction.response.send_message(f"Plus de tours ! Reviens dans {mins} min pour +3 tours. 💜", ephemeral=True)
        return
    u["tours"] -= 1
    save_json("nid_users.json", users)
    rarity, card = roll()
    if rarity == "BONUS":
        c1, c2 = random.choice(COMMUNS), random.choice(COMMUNS)
        add_card(interaction.user.id, c1); add_card(interaction.user.id, c2)
        await interaction.response.send_message(f"🎁 **BONUS !** Tu obtiens 2 Communs : **{c1}** + **{c2}**\nTours restants : {u['tours']}/3")
        return
    add_card(interaction.user.id, card)
    emoji = {"JACKPOT":"🎰","LEGENDAIRE":"🌈👑","EPIQUE":"💜👑","RARE":"✨","COMMUN":"🌸"}.get(rarity,"")
    await interaction.response.send_message(f"{emoji} **{rarity} !** Tu obtiens : **{card}**\nTours restants : {u['tours']}/3")

@bot.tree.command(name="inventaire", description="Voir ton inventaire")
async def inventaire(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    if not u["inv"]:
        await interaction.response.send_message("Inventaire vide, fais /explorer !", ephemeral=True); return
    txt = "\n".join([f"- {k} x{v}" for k,v in u["inv"].items()])
    if u.get("specials"): txt += "\n\n🌟 **Persos Speciaux :**\n" + "\n".join([f"- {s}" for s in u["specials"]])
    await interaction.response.send_message(f"🎒 **Inventaire de {interaction.user.display_name}**\n{txt}\n\nTours : {u['tours']}/3", ephemeral=True)

@bot.tree.command(name="collection", description="Voir ta collection")
async def collection(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    inv = u["inv"]
    def prog(lst, title):
        got = [c for c in lst if inv.get(c,0)>0]
        return f"**{title} : {len(got)}/{len(lst)}**\n" + ", ".join([f"{'✅' if c in got else '⬜'} {c}" for c in lst])
    await interaction.response.send_message(f"📚 **Collection**\n\n{prog(COMMUNS,'Communs 🌸')}\n\n{prog(RARES,'Rares ✨')}\n\n{prog(EPIQUES,'Epiques 💜')}\n\n{prog(LEGENDS,'Legendaires 🌈')}", ephemeral=True)

@bot.tree.command(name="transformer", description="Transformer tes Communs - 1 transformation par Commun")
async def transformer(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    inv = u["inv"]
    lines = []
    for commun,(need,result) in TRANSFO.items():
        have = inv.get(commun,0)
        lines.append(f"{'✅' if have>=need else '⬜'} {have}/{need} x {commun} -> **{result}**")
    await interaction.response.send_message("🔮 **Transformations - 10 Communs**\n\n" + "\n".join(lines) + "\n\nPour transformer, fais `/transformer_faire` et choisis ton Commun dans la liste !", ephemeral=True)

@bot.tree.command(name="transformer_faire", description="Faire une transformation")
@discord.app_commands.describe(commun="Quel Commun tu veux transformer ?")
@discord.app_commands.choices(commun=[discord.app_commands.Choice(name=k, value=k) for k in TRANSFO.keys()])
async def transformer_faire(interaction: discord.Interaction, commun: str):
    u = get_user(interaction.user.id)
    need, result = TRANSFO[commun]
    if u["inv"].get(commun,0) < need:
        await interaction.response.send_message(f"Il te faut {need} x {commun}, tu en as {u['inv'].get(commun,0)}.", ephemeral=True); return
    u["inv"][commun] -= need
    if u["inv"][commun]==0: del u["inv"][commun]
    add_card(interaction.user.id, result)
    save_json("nid_users.json", users)
    await interaction.response.send_message(f"✨ **Transformation reussie !** {need} x {commun} -> **{result}** 💜")

@bot.tree.command(name="addjackpot", description="[Admin] Creer une carte Jackpot")
@discord.app_commands.describe(nom="Nom de la carte Jackpot")
async def addjackpot(interaction: discord.Interaction, nom: str):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Que pour les admins !", ephemeral=True); return
    jackpots[nom] = True
    save_json("nid_jackpots.json", jackpots)
    await interaction.response.send_message(f"🎰 Carte Jackpot creee : **{nom}** - elle pourra etre obtenue avec 2% et fusionnee !")

@bot.tree.command(name="fusionner", description="Fusionner 1 Legendaire + 1 Carte Jackpot = 1 Perso Special")
@【entity-discord¦canonical_name=discord】.app_commands.describe(legendaire="Quel Legendaire ?", jackpot="Quelle Carte Jackpot ?", special="Nom du Perso Special que tu crees")
async def fusionner(interaction: 【entity-discord¦canonical_name=discord】.Interaction, legendaire: str, jackpot: str, special: str):
    u = get_user(interaction.user.id)
    if u["inv"].get(legendaire,0) < 1:
        await interaction.response.send_message(f"Tu n'as pas {legendaire}.", ephemeral=True); return
    if u["inv"].get(jackpot,0) < 1:
        await interaction.response.send_message(f"Tu n'as pas la carte Jackpot {jackpot}.", ephemeral=True); return
    u["inv"][legendaire]-=1
    if u["inv"][legendaire]==0: del u["inv"][legendaire]
    u["inv"][jackpot]-=1
    if u["inv"].get(jackpot,0)==0: u["inv"].pop(jackpot, None)
    u.setdefault("specials", []).append(special)
    save_json("nid_users.json", users)
    await interaction.response.send_message(f"🌈✨ **FUSION REUSSIE !**\n{legendaire} + {jackpot} = **{special}** !\nC'est ton Perso Special, bravo ! 💜")

@bot.tree.command(name="profil", description="Voir ton profil")
async def profil(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    refill(u)
    total = sum(u["inv"].values())
    await interaction.response.send_message(f"👤 **Profil de {interaction.user.display_name}**\nTours : {u['tours']}/3\nCartes : {total}\nPersos Speciaux : {len(u.get('specials',[]))}", ephemeral=True)

@bot.tree.command(name="nid", description="Voir ton nid")
async def nid(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    total = sum(u["inv"].values())
    await interaction.response.send_message(f"🪹 **Ton Nid**\nTu as {total} cartes dans ton nid ! Continue d'explorer pour le faire grandir 💜", ephemeral=True)

try:
    from flask import Flask
    import threading
    app = Flask(__name__)
    @app.route("/")
    def home(): return "Nid de Paix bot en ligne !"
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
except: pass

if TOKEN:
    bot.run(TOKEN)
else:
    print("Pas de TOKEN - mets DISCORD_TOKEN dans Render")
