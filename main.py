import os
import requests
import discord
from discord.ext import commands

# === Discord Bot Setup ===
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# === FSHub Configuration ===
AIRLINE_ID = "6564"  # Tartan Air
API_URL = f"https://fshub.io/api/v3/airline/{AIRLINE_ID}/member"
API_TOKEN = os.getenv("FSHUB_API_KEY")  # Set this in Render → Environment

# === Bot Events ===
@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")
    print(f"🟢 Logged in as {bot.user}")

# === Slash Commands ===
@bot.tree.command(name="verify", description="Verify if a pilot is a member of Tartan Air on FSHub")
async def verify(interaction: discord.Interaction, username: str):
    """Checks if a pilot is listed in the Tartan Air airline members list."""
    await interaction.response.defer()

    headers = {
        "Content-Type": "application/json",
        "X-Pilot-Token": API_TOKEN
    }

    try:
        response = requests.get(API_URL, headers=headers, timeout=15)
        response.raise_for_status()
        members = response.json().get("data", [])

        pilot = next((m for m in members if m["user"]["name"].lower() == username.lower()), None)

        if pilot:
            rank = pilot.get("rank", "Unknown Rank")
            await interaction.followup.send(f"✅ **{username}** is a verified member of **Tartan Air** ({rank}).")
        else:
            await interaction.followup.send(f"❌ **{username}** is not listed as a member of **Tartan Air**.")
    except requests.exceptions.RequestException as e:
        await interaction.followup.send(f"❌ Could not connect to FSHub (network error): {e}")
    except Exception as e:
        await interaction.followup.send(f"❌ Error processing FSHub data: {e}")

# === Run Bot ===
if __name__ == "__main__":
    bot.run(os.getenv("BOT_TOKEN"))




