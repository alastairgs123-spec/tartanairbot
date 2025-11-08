import os
import requests
import discord
from discord.ext import commands
from datetime import datetime

# === Discord Bot Setup ===
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# === FSHub Configuration ===
AIRLINE_ID = "6564"  # Tartan Air
API_URL = f"https://fshub.io/api/v3/airline/{AIRLINE_ID}/flight"
API_TOKEN = os.getenv("FSHUB_API_KEY")  # Set this in Render → Environment

# === Bot Events ===
@bot.event
async def on_ready():
    await bot.wait_until_ready()
    try:
        # ⚡ Replace YOUR_SERVER_ID with your actual Discord server ID
        guild = discord.Object(id=1434602097906552994)
        synced = await bot.tree.sync(guild=guild)
        print(f"✅ Synced {len(synced)} command(s) to guild {guild.id}")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")
    print(f"🟢 Logged in as {bot.user}")

# === Slash Commands ===
@bot.tree.command(name="verify", description="Verify if a pilot has flown for Tartan Air")
async def verify(interaction: discord.Interaction, username: str):
    """Checks if a pilot has any flights logged with Tartan Air on FSHub."""
    await interaction.response.defer()

    headers = {
        "Content-Type": "application/json",
        "X-Pilot-Token": API_TOKEN
    }

    try:
        response = requests.get(API_URL, headers=headers, timeout=15)
        response.raise_for_status()
        flights = response.json().get("data", [])

        # Filter flights by pilot username
        pilot_flights = [f for f in flights if f["user"]["name"].lower() == username.lower()]

        if pilot_flights:
            last_flight = pilot_flights[0]
            arrival_time = last_flight["arrival"]["time"]
            try:
                arrival_dt = datetime.fromisoformat(arrival_time.replace("Z", "+00:00"))
                arrival_str = arrival_dt.strftime("%d %b %Y %H:%M")
            except Exception:
                arrival_str = arrival_time

            msg = (
                f"✅ **{username}** is an active pilot for **Tartan Air (ID {AIRLINE_ID})**.\n"
                f"Last flight: {last_flight['departure']['icao']} → {last_flight['arrival']['icao']} "
                f"on {arrival_str}\n"
                f"Aircraft: {last_flight['aircraft']['name']} | Landing Rate: {last_flight['landing_rate']} fpm"
            )
            await interaction.followup.send(msg)
        else:
            await interaction.followup.send(f"❌ No flights found for **{username}** under Tartan Air.")
    except requests.exceptions.RequestException as e:
        await interaction.followup.send(f"❌ Could not connect to FSHub (network error): {e}")
    except Exception as e:
        await interaction.followup.send(f"❌ Error processing FSHub data: {e}")

# === Run Bot ===
if __name__ == "__main__":
    bot.run(os.getenv("BOT_TOKEN"))






