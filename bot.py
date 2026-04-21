import discord
from discord.ext import commands
import yt_dlp
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

ydl_opts = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "cookiefile": "cookies.txt",
    "extract_flat": False,
    "default_search": "ytsearch"
}

ffmpeg_options = {
    "options": "-vn"
}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def join(ctx):
    if ctx.author.voice:
        channel = ctx.author.voice.channel
        await channel.connect()
    else:
        await ctx.send("Join a voice channel first.")

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()

@bot.command()
async def play(ctx, *, query):
    if not ctx.author.voice:
        await ctx.send("Join a voice channel first.")
        return

    channel = ctx.author.voice.channel

    if ctx.voice_client is None:
        vc = await channel.connect()
    else:
        vc = ctx.voice_client
        await vc.move_to(channel)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)

        if "entries" in info:
            info = info["entries"][0]

        url = info["url"]
        title = info.get("title", "Unknown")

    if vc.is_playing():
        vc.stop()

    source = await discord.FFmpegOpusAudio.from_probe(url, **ffmpeg_options)
    vc.play(source)

    await ctx.send(f"🎵 Now playing: {title}")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        ctx.voice_client.stop()

@bot.command()
async def pause(ctx):
    if ctx.voice_client:
        ctx.voice_client.pause()

@bot.command()
async def resume(ctx):
    if ctx.voice_client:
        ctx.voice_client.resume()

@bot.command()
async def skip(ctx):
    if ctx.voice_client:
        ctx.voice_client.stop()

bot.run(DISCORD_TOKEN)