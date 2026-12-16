import sys, os
# Use bundled packages from lib/ folder if present (for offline/portable hosting)
_lib = os.path.join(os.path.dirname(__file__), "lib")
if os.path.isdir(_lib) and _lib not in sys.path:
    sys.path.insert(0, _lib)

import discord
from discord.ext import commands, tasks
import asyncio
from dotenv import load_dotenv
import storage

load_dotenv()

TOKEN = os.getenv("TOKEN")
if not TOKEN or TOKEN == "your_bot_token_here":
    raise RuntimeError("Missing TOKEN. Copy .env.example to .env and add your Discord bot token.")

try:
    OWNER_ID = int(os.getenv("BOT_OWNER_ID", "0"))
except ValueError as exc:
    raise RuntimeError("BOT_OWNER_ID must be your numeric Discord user ID.") from exc

COGS = [
    "cogs.help",
    "cogs.moderation",
    "cogs.antinuke",
    "cogs.logging_cog",
    "cogs.whitelist",
    "cogs.automod",
    "cogs.verification",
    "cogs.utility",
    "cogs.premium",
    "cogs.owner",
    "events.antinuke_events",
    "events.logging_events",
    "events.member_events",
]


def get_prefix(bot, message):
    if not message.guild:
        return "$"
    return storage.get_prefix(message.guild.id)


intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix=get_prefix,
    intents=intents,
    help_command=None,
    owner_id=OWNER_ID,
    case_insensitive=True,
)


async def set_presence():
    count = len(bot.guilds)
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Streaming(
            name=f"PROTECTED | {count} SERVERS",
            url="https://www.twitch.tv/placeholder",
        ),
    )


@tasks.loop(minutes=1)
async def update_presence():
    await set_presence()


@bot.event
async def on_ready():
    print(f"[CYBER X] Logged in as {bot.user} ({bot.user.id})")
    print(f"[CYBER X] Serving {len(bot.guilds)} guild(s)")

    await storage.load_application_emojis(bot)

    await set_presence()
    if not update_presence.is_running():
        update_presence.start()


@bot.event
async def on_guild_join(guild):
    await set_presence()


@bot.event
async def on_guild_remove(guild):
    await set_presence()


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    if isinstance(error, commands.MissingPermissions):
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} You don't have permission to run this."))
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} I'm missing the permissions needed for that."))
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} Missing a required argument: `{error.param.name}`"))
    elif isinstance(error, commands.BadArgument):
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} That's not a valid argument."))
    elif isinstance(error, commands.CommandOnCooldown):
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} Slow down — try again in `{error.retry_after:.1f}s`."))
    else:
        await ctx.reply(embed=discord.Embed(color=0xff4444, description=f"{storage.E_ERROR} {str(error)}"))


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    import time

    # Remove AFK if the author was AFK
    afk = storage.get_afk(message.author.id)
    if afk:
        storage.remove_afk(message.author.id)
        elapsed = int(time.time()) - afk["timestamp"]
        mins = elapsed // 60
        await message.reply(
            embed=discord.Embed(
                color=0x00cc88,
                description=f"Welcome back, {message.author.mention}! AFK removed. *(was away for {mins} min)*",
            ),
            delete_after=6,
        )

    # Notify if a mentioned user is AFK
    for user in message.mentions:
        if user.id == message.author.id:
            continue
        user_afk = storage.get_afk(user.id)
        if user_afk:
            elapsed = int(time.time()) - user_afk["timestamp"]
            mins = elapsed // 60
            await message.reply(
                embed=discord.Embed(
                    color=0xffa500,
                    description=f"**{user.display_name}** is AFK: {user_afk['reason']} *({mins} min ago)*",
                ),
                delete_after=8,
            )

    # Space users — run commands without prefix
    if message.guild:
        cfg = storage.get_guild(message.guild.id)
        prefix = storage.get_prefix(message.guild.id)
        if (
            str(message.author.id) in cfg.get("space_users", [])
            and not message.content.startswith(prefix)
            and message.content.strip()
        ):
            message.content = prefix + message.content
            ctx = await bot.get_context(message)
            if ctx.command:
                await bot.invoke(ctx)
                return

    await bot.process_commands(message)


async def main():
    async with bot:
        for cog in COGS:
            try:
                await bot.load_extension(cog)
                print(f"[CYBER X] Loaded: {cog}")
            except Exception as e:
                print(f"[CYBER X] Failed to load {cog}: {e}")
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
