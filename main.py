import os
import requests
import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime

# === Discord setup ===
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# === FSHub setup ===
AIRLINE_ID = "6564"  # Tartan Air
API_URL = f"https://fshub.io/api/v3/airline/{AIRLINE_ID}/flight"
API_TOKEN = os.getenv("FSHUB_API_KEY")

# === Modal for username input ===
class VerifyModal(discord.ui.Modal, title="Tartan Air Verification"):
    username = discord.ui.TextInput(
        label="Enter your FSHub Username",
        placeholder="Example: Alastair",
        required=True,
        max_length=30
    )

    async def on_submit(self, interaction: discord.Interaction):
        """Triggered when the user submits their username."""
        await interaction.response.defer(ephemeral=True)

        headers = {"Content-Type": "application/json", "X-Pilot-Token": API_TOKEN}
        username = self.username.value.strip()

        try:
            response = requests.get(API_URL, headers=headers, timeout=15)
            response.raise_for_status()
            flights = response.json().get("data", [])
            pilot_flights = [f for f in flights if f["user"]["name"].lower() == username.lower()]

            if pilot_flights:
                guild = interaction.guild
                role_name = "VA Pilot"
                role = discord.utils.get(guild.roles, name=role_name)
                if not role:
                    role = await guild.create_role(name=role_name)
                    print(f"✨ Created missing role: {role_name}")

                member = interaction.user
                if role not in member.roles:
                    await member.add_roles(role)
                    role_msg = f"🛫 Assigned you the **{role_name}** role."
                else:
                    role_msg = f"✅ You already have the **{role_name}** role."

                last_flight = pilot_flights[0]
                arrival_time = last_flight["arrival"]["time"]
                try:
                    arrival_dt = datetime.fromisoformat(arrival_time.replace("Z", "+00:00"))
                    arrival_str = arrival_dt.strftime("%d %b %Y %H:%M")
                except Exception:
                    arrival_str = arrival_time

                msg = (
                    f"✅ **{username}** verified as an active **Tartan Air** pilot.\n"
                    f"Last flight: {last_flight['departure']['icao']} → {last_flight['arrival']['icao']} "
                    f"on {arrival_str}\n"
                    f"Aircraft: {last_flight['aircraft']['name']} | Landing Rate: {last_flight['landing_rate']} fpm\n\n"
                    f"{role_msg}"
                )
                await interaction.followup.send(msg, ephemeral=True)
            else:
                await interaction.followup.send(
                    f"❌ No flights found for **{username}** under Tartan Air.\n"
                    f"You must complete at least one flight before verifying.",
                    ephemeral=True
                )

        except requests.exceptions.RequestException as e:
            await interaction.followup.send(f"❌ Could not connect to FSHub: {e}", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Error verifying your account: {e}", ephemeral=True)


# === View with button ===
class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ Click Here to Verify", style=discord.ButtonStyle.green, custom_id="verify_button")
    async def verify_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = VerifyModal()
        await interaction.response.send_modal(modal)


# === Command to post the verification embed (admin-only) ===
@bot.tree.command(name="postverify", description="Post the verification embed with a button.")
@app_commands.checks.has_permissions(administrator=True)
async def postverify(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛫 Tartan Air Pilot Verification",
        description=(
            "Click the button below to verify your **FSHub** account.\n\n"
            "You must have completed at least **1 flight** under **Tartan Air** to be verified."
        ),
        color=discord.Color.blue()
    )
    embed.set_footer(text="Tartan Air Virtual Airline • FSHub Integration")
    await interaction.response.send_message(embed=embed, view=VerifyView())


# === Auto sync (guild + global) ===
@bot.event
async def on_ready():
    await bot.wait_until_ready()
    try:
        guild = discord.Object(id=1434602097906552994)  # 🔧 replace with your server ID
        guild_synced = await bot.tree.sync(guild=guild)
        global_synced = await bot.tree.sync()
        print(f"✅ Synced {len(guild_synced)} guild command(s) to {guild.id}")
        print(f"🌍 Synced {len(global_synced)} global command(s)")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")
    print(f"🟢 Logged in as {bot.user}")


if __name__ == "__main__":
    bot.run(os.getenv("BOT_TOKEN"))











