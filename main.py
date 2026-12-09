
import os
import discord

from discord.ext import tasks
from datetime import time
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

from weather import get_weather

load_dotenv()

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

        channel_id = int(os.getenv("CHANNEL_ID"))

        channel = self.get_channel(channel_id)

        if channel is None:
            channel = await self.fetch_channel(channel_id)

        try:
            weather_message = get_weather("Toronto")

            await channel.send(
                "🌅 **Good morning! Here's your daily weather!**\n\n"
                + weather_message
            )

        except Exception as e:
            print(f"Daily weather error: {e}")


    async def on_message(self, message):

        if message.author.bot:
            return

        parts = message.content.strip().split(maxsplit=1)

        if parts[0].lower() == "!weather":

            location = parts[1].strip() if len(parts) > 1 else "Toronto"

            try:
                weather_message = get_weather(location)
                await message.channel.send(weather_message)

            except ValueError:
                await message.channel.send(
                    f"❌ Couldn't find the city: {location}"
                )

            except Exception as e:
                print(f"Weather error: {type(e).__name__}: {e}")

                await message.channel.send(
                    "Sorry, I couldn't get the weather!"
                )


client = WeatherBot(intents=intents)
client.run(os.getenv("DISCORD_TOKEN"))
