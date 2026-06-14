import discord
from discord.ext import commands, tasks
from discord import app_commands
import aiohttp
from aiohttp import web
import datetime
import asyncio
import random
import os

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

DEFAULT_PREFIX = ","
BLEED_COLOR = 0x2b2d31  
VOICEMASTER_HUB_ID = None
active_voice_channels = {}
bot_start_time = datetime.datetime.utcnow()

# In-Memory Cache Databases
user_warnings = {}
afk_database = {}
economy_bank = {}
economy_wallet = {}
custom_tags = {}
server_notes = {}
mod_cases = 0

bot = commands.Bot(command_prefix=DEFAULT_PREFIX, intents=intents)

# Automated Status Rotation Dictionary
status_cycle_index = 0
ALBUM_TRACKS = {
    "HIT ME HARD AND SOFT": ["LUNCH 🟦", "CHIHIRO 🟦", "BIRDS OF A FEATHER 🟦", "THE GREATEST 🟦", "L'AMOUR DE MA VIE 🟦"],
    "Happier Than Ever": ["Happier Than Ever 🧸", "Therefore I Am 🧸", "Halley's Comet ☄️", "NDA 🧸", "Oxytocin 🧸"],
    "WHEN WE ALL FALL ASLEEP, WHERE DO WE GO?": ["bad guy 🟢", "bury a friend 🟢", "when the party's over 🟢", "you should see me in a crown 👑"],
    "dont smile at me": ["Ocean Eyes 🌊", "idontwannabeyouanymore 💔", "bellyache 🔪", "copycat 👁️"]
}

BILLIE_QUOTES = [
    "I'm that bad type, make your mama sad type, make your girlfriend mad tight... 😈",
    "You should see me in a crown, I'm gonna run this nothing town. 👑",
    "Today I'm thinkin' 'bout the things that are deadly, the things that are beautiful... 🌊",
    "Call me friend, but keep me closer, and I'll call you when the party's over. 🥂",
    "I'm the happiest girl in the world... standard procedure. 🕊️",
    "Man, am I the greatest, my future is bright, I'm so glad I made it. ✨",
    "Birds of a feather, we should stick together... 🪶"
]

TRIVIA_BANK = [
    {"q": "What is Billie Eilish's middle name?", "a": "Pirate"},
    {"q": "What was Billie's breakout debut single released in 2015?", "a": "Ocean Eyes"},
    {"q": "Which major movie franchise did Billie write the theme 'No Time to Die' for?", "a": "James Bond"},
    {"q": "What is the name of Billie's record-producing older brother?", "a": "Finneas"},
    {"q": "Which album contains the hit single 'LUNCH'?", "a": "Hit Me Hard and Soft"}
]

# Helper function for embedded message formatting
def clean_embed(t, d): return discord.Embed(title=t, description=d, color=BLEED_COLOR, timestamp=datetime.datetime.utcnow())

# ==================== WEB SERVER KEEP-ALIVE NETWORKING ====================
async def handle(request): return web.Response(text="Billie Eilish Core Operational Framework.")
async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, '0.0.0.0', 10000).start()

# ==================== AUTOMATED STATUS ROTATION LOOP ====================
@tasks.loop(minutes=5.0)
async def update_status_loop():
    """Loops every 5 minutes to switch presence between Watching Movie and Listening to Specific Songs."""
    global status_cycle_index
    try:
        credit_note = " (made by mr.debussy)" if random.randint(1, 3) == 1 else ""
        if status_cycle_index % 2 == 0:
            status_text = f"Hit me Hard and soft movie{credit_note}"
            await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=status_text))
            print(f"[SPEED STATUS] Set to: {status_text}")
        else:
            album_name = random.choice(list(ALBUM_TRACKS.keys()))
            song_name = random.choice(ALBUM_TRACKS[album_name])
            status_text = f"{song_name} (from {album_name}){credit_note}"
            await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=status_text))
            print(f"[SPEED STATUS] Set to: {status_text}")
        status_cycle_index += 1
    except Exception as e:
        print(f"[STATUS ERROR] Safety skip: {e}")

@bot.event
async def on_ready():
    try: await bot.tree.sync()
    except Exception as e: print(f"Tree sync error: {e}")
    if not update_status_loop.is_running():
        update_status_loop.start()
    print(f"[BILLIE CORE LIVE] High-speed presence utility online.")

# ==================== MODULE 1: MODERN HYBRID SLASH SYSTEM (/) ====================
@bot.tree.command(name="ping", description="Check system matrix communication latency response times.")
async def slash_ping(interaction: discord.Interaction):
    await interaction.response.send_message(embed=discord.Embed(description=f"📡 **Engine Latency:** `{round(bot.latency * 1000)}ms`", color=BLEED_COLOR))

@bot.tree.command(name="billie", description="Get a random Bleed-styled Billie Eilish lyric quote.")
async def slash_billie(interaction: discord.Interaction):
    embed = discord.Embed(description=f"🎤 **\"{random.choice(BILLIE_QUOTES)}\"**", color=BLEED_COLOR)
    await interaction.response.send_message(embed=embed)

# ==================== MODULE 2: BOT SELF-MUTATION CONTROLS (,) ====================
@bot.command()
@commands.has_permissions(administrator=True)
async def prefix(ctx, new_prefix: str):
    bot.command_prefix = new_prefix
    await ctx.send(embed=discord.Embed(description=f"⚙️ Prefix updated to: `{new_prefix}`", color=BLEED_COLOR))

@bot.command()
@commands.has_permissions(administrator=True)
async def setname(ctx, *, name: str):
    await bot.user.edit(name=name)
    await ctx.send(embed=discord.Embed(description=f"✅ Client renamed to: **{name}**", color=BLEED_COLOR))

@bot.command()
@commands.has_permissions(administrator=True)
async def setavatar(ctx, url: str = None):
    if ctx.message.attachments: url = ctx.message.attachments.url
    if not url: return await ctx.send("❌ Attachment file or image URL required.")
    async with aiohttp.ClientSession() as s:
        async with s.get(url) as r: img = await r.read()
    await bot.user.edit(avatar=img)
    await ctx.send(embed=discord.Embed(description="🖼️ Profile avatar overridden successfully.", color=BLEED_COLOR))

@bot.command()
@commands.has_permissions(administrator=True)
async def setcolor(ctx, hex_code: str):
    global BLEED_COLOR
    BLEED_COLOR = int(hex_code.lstrip("#"), 16)
    await ctx.send(embed=discord.Embed(description=f"🎨 Accent theme hex set to: `#{hex_code}`", color=BLEED_COLOR))

# ==================== MODULE 3: THEMED MUSIC & DISCOGRAPHY DECK (,) ====================
@bot.command()
async def eilish(ctx):
    embed = discord.Embed(description=f"🎤 **\"{random.choice(BILLIE_QUOTES)}\"**", color=BLEED_COLOR)
    embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command()
async def hmhas(ctx):
    embed = discord.Embed(title="🟦 HIT ME HARD AND SOFT (2024)", description="Billie Eilish's critically acclaimed third studio album.", color=0x001F3F)
    embed.add_field(name="📋 Singles & Features", value="> `LUNCH` \n> `CHIHIRO` \n> `BIRDS OF A FEATHER`", inline=True)
    embed.add_field(name="🎧 Deep Cuts", value="> SKINNY \n> L'AMOUR DE MA VIE \n> THE GREATEST \n> BLUE", inline=True)
    embed.set_thumbnail(url="https://wikimedia.org")
    await ctx.send(embed=embed)

@bot.command()
async def hte(ctx):
    embed = discord.Embed(title="🧸 Happier Than Ever (2021)", description="Her chart-topping sophomore record.", color=0xD2B48C)
    embed.add_field(name="📋 Key Singles", value="> `Therefore I Am` \n> `Halley's Comet` \n> `NDA` \n> `Happier Than Ever`", inline=True)
    embed.set_thumbnail(url="https://wikimedia.org")
    await ctx.send(embed=embed)

@bot.command()
async def wwafawdwg(ctx):
    embed = discord.Embed(title="🟢 WHEN WE ALL FALL ASLEEP, WHERE DO WE GO? (2019)", description="The multi-Grammy-winning debut album project.", color=0x32CD32)
    embed.add_field(name="📋 Mega Singles", value="> `bad guy` \n> `bury a friend` \n> `you should see me in a crown` \n> `when the party's over`", inline=True)
    embed.set_thumbnail(url="https://wikimedia.org")
    await ctx.send(embed=embed)

@bot.command()
async def billietivia(ctx):
    item = random.choice(TRIVIA_BANK)
    await ctx.send(f"🧩 **Trivia Challenge:** {item['q']}\n*Type your answer below! You have 15 seconds...*")
    def check(m): return m.channel == ctx.channel and m.author == ctx.author
    try:
        msg = await bot.wait_for('message', check=check, timeout=15.0)
        if msg.content.lower().strip() == item['a'].lower():
            await ctx.send("🎉 **Correct!** You know your Billie lore perfectly.")
        else:
            await ctx.send(f"❌ **Incorrect.** The true answer matrix was: `{item['a']}`")
    except asyncio.TimeoutError:
        await ctx.send(f"⏳ **Time's up!** The answer was: `{item['a']}`")

# ==================== MODULE 4: PRODUCTION-GRADE MODERATION PIPELINES (,) ====================
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(embed=clean_embed("🗑️ Purge Complete", f"Cleaned **{len(deleted)-1}** messages."), delete_after=3)

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="No reason specified"):
    global mod_cases; mod_cases += 1
    await member.ban(reason=reason)
    await ctx.send(embed=clean_embed(f"🔨 Ban Issued | Case #{mod_cases}", f"**Target:** {member.mention}\n**Mod:** {ctx.author.mention}\n> *{reason}*"))

@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)await ctx.send(embed=clean_embed("🔒 Channel Locked", "Pipeline closed. Regular members cannot type here."))@bot.command()@commands.has_permissions(manage_channels=True)async def unlock(ctx):await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)await ctx.send(embed=clean_embed("🔓 Channel Unlocked", "Pipeline reopened. Regular members can type here."))
==================== MODULE 5: MEDIA ASSETS EXTRACTION DECK (,) ====================
@bot.command()async def avatar(ctx, member: discord.Member = None):t = member or ctx.authore = discord.Embed(title=f"🖼️ Avatar: {t.name}", color=BLEED_COLOR)e.set_image(url=t.display_avatar.url)await ctx.send(embed=e)@bot.command()async def banner(ctx, member: discord.Member = None):t = member or ctx.author; user = await bot.fetch_user(t.id)if not user.banner: return await ctx.send("❌ Profile container has no custom banner asset.")e = discord.Embed(title=f"🌌 Profile Banner: {t.name}", color=BLEED_COLOR)e.set_image(url=user.banner.url)await ctx.send(embed=e)@bot.command()@commands.has_permissions(manage_messages=True)async def embed(ctx, *, text: str):await ctx.message.delete()await ctx.send(embed=discord.Embed(description=text, color=BLEED_COLOR))
==================== MODULE 6: AUTOMATED STATE LISTENERS (AFK MONITOR) ====================
@bot.eventasync def on_message(message):# Ignore messages sent by other bots or itselfif message.author.bot: return# Check if a user typing was marked AFK, and clear itif message.author.id in afk_database:del afk_database[message.author.id]await message.channel.send(f"👋 Welcome back {message.author.mention}! Your AFK flag has been removed.", delete_after=3)# Check if a message mentions someone who is currently AFKfor mention in message.mentions:if mention.id in afk_database:res, t = afk_database[mention.id]await message.channel.send(embed=clean_embed("💤 User AFK Checked", f"{mention.name} is away: {res} (<t:{int(t.timestamp())}:R>)"))# CRITICAL INSTRUCTION ROUTER: Passes all raw texts down to command parser treeawait bot.process_commands(message)
==================== MODULE 7: AUTO-CHANNEL VOICEMASTER ENGINE ====================
@bot.command()@commands.has_permissions(manage_guild=True)async def voicemaster_setup(ctx, channel_id: int):global VOICEMASTER_HUB_ID; VOICEMASTER_HUB_ID = channel_idawait ctx.send(embed=discord.Embed(description=f"✅ VoiceMaster generator active on hub channel: {channel_id}", color=BLEED_COLOR))@bot.eventasync def on_voice_state_update(member, before, after):global VOICEMASTER_HUB_IDif after.channel and after.channel.id == VOICEMASTER_HUB_ID:chan = await member.guild.create_voice_channel(name=f"🎙️ {member.name}'s room", category=after.channel.category)await member.move_to(chan); active_voice_channels[chan.id] = member.idif before.channel and before.channel.id in active_voice_channels:if len(before.channel.members) == 0:await before.channel.delete(); del active_voice_channels[before.channel.id]
==================== RUNTIME INITIATOR ENGINE ====================
async def main():await start_web_server()async with bot: await bot.start(os.environ.get('DISCORD_TOKEN'))asyncio.run(main())
