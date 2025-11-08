
import discord
from discord import app_commands
from discord.ext import commands
import requests

# === Configuration ===
FSHUB_AIRLINE_ID = "6564"       # Your FShub VA ID
VERIFY_ROLE_NAME = "VA Pilot"   # Role to give verified users

# === Discord Setup ===
intents = discord.Intents.default()
intents.guilds = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# === Startup Event ===
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"🔧 Synced {len(synced)} command(s).")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")

# === Slash Command ===
@bot.tree.command(name="verify", description="Verify your Tartan Air membership via FShub")
async def verify(interaction: discord.Interaction, username: str):
    await interaction.response.send_message(f"✈️ Checking FShub for **{username}**...", ephemeral=True)

    # Fetch airline roster from FShub
    url = f"https://api.fshub.io/airline/{FSHUB_AIRLINE_ID}/pilots"
    try:
        response = requests.get(url)
        response.raise_for_status()
    except Exception as e:
        await interaction.followup.send("⚠️ Could not connect to FShub. Try again later.", ephemeral=True)
        print(e)
        return

    pilots = response.json()

    # Check if the username exists in the roster
    found = any(pilot["username"].lower() == username.lower() for pilot in pilots)

    if found:
        role = discord.utils.get(interaction.guild.roles, name=VERIFY_ROLE_NAME)
        if role:
            await interaction.user.add_roles(role)
            await interaction.followup.send(
                f"✅ Welcome aboard, **{username}**! You’ve been verified as a {VERIFY_ROLE_NAME}."
            )
        else:
            await interaction.followup.send(
                f"⚠️ The role **{VERIFY_ROLE_NAME}** doesn’t exist — please ask an admin to create it."
            )
    else:
        await interaction.followup.send(
            f"❌ Sorry, **{username}** isn’t listed in Tartan Air on FShub."
        )
import os
bot.run(os.getenv("BOT_TOKEN"))

