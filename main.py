import os
import discord

from dotenv import load_dotenv
from discord.ext import tasks
from datetime import time
from zoneinfo import ZoneInfo

from weather import get_weather

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN not found in .env")

if not CHANNEL_ID:
    raise ValueError("CHANNEL_ID not found in .env")

intents = discord.Intents.default()
intents.message_content = True

TORONTO = ZoneInfo("America/Toronto")


class WeatherBot(discord.Client):

    async def setup_hook(self):
        self.daily_weather.start()

    async def on_ready(self):
        print(f"Logged in as {self.user}")
        print("Weather bot is online!")

    @tasks.loop(time=time(hour=9, minute=0, tzinfo=TORONTO))
    async def daily_weather(self):

        channel = self.get_channel(int(CHANNEL_ID))

        if channel is None:
            channel = await self.fetch_channel(int(CHANNEL_ID))

        try:
            weather_message = get_weather("Toronto")

            await channel.send(
                "🌅 **Good morning! Here's your daily weather!**\n\n"
                + weather_message
            )

            print("Daily weather sent.")

        except Exception as e:
            print(f"Daily weather error: {e}")

    async def on_message(self, message):

        if message.author.bot:
            return

        parts = message.content.strip().split(maxsplit=1)

        if not parts:
            return

        if parts[0].lower() == "!weather":

            location = (
                parts[1].strip()
                if len(parts) > 1
                else "Toronto"
            )

            try:
                weather_message = get_weather(location)
                await message.channel.send(weather_message)

            except ValueError:
                await message.channel.send(
                    f"❌ Couldn't find the city: {location}"
                )

            except Exception as e:
                print(
                    f"Weather error: "
                    f"{type(e).__name__}: {e}"
                )

                await message.channel.send(
                    "❌ Sorry, I couldn't get the weather."
                )


client = WeatherBot(intents=intents)
client.run(DISCORD_TOKEN)