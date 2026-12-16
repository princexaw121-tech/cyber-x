import discord
from discord.ext import commands
import re
import storage
import storage as E


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")

LINK_PATTERN = re.compile(r"https?://\S+|discord\.gg/\S+|discordapp\.com/invite/\S+", re.IGNORECASE)


class Automod(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="antiselfbot")
    @commands.has_permissions(administrator=True)
    async def antiselfbot(self, ctx, action: str = ""):
        cfg = storage.get_guild(ctx.guild.id)
        action = action.lower()
        if action == "enable":
            cfg["automod"]["antiselfbot"] = True
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Selfbot detection **enabled**."))
        elif action == "disable":
            cfg["automod"]["antiselfbot"] = False
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Selfbot detection **disabled**."))
        elif action == "status":
            state = "Enabled" if cfg["automod"]["antiselfbot"] else "Disabled"
            await ctx.reply(embed=discord.Embed(color=0x5865F2, description=f"Selfbot detection: **{state}**"))
        else:
            await ctx.reply(embed=err("Usage: `$antiselfbot enable/disable/status`"))

    @commands.command(name="antilink")
    @commands.has_permissions(administrator=True)
    async def antilink(self, ctx, action: str = ""):
        cfg = storage.get_guild(ctx.guild.id)
        action = action.lower()
        if action in ("on", "enable"):
            cfg["automod"]["antilink"] = True
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Anti-link filtering **enabled**."))
        elif action in ("off", "disable"):
            cfg["automod"]["antilink"] = False
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Anti-link filtering **disabled**."))
        else:
            await ctx.reply(embed=err("Usage: `$antilink on/off`"))

    @commands.command(name="automod")
    @commands.has_permissions(administrator=True)
    async def automod_setup(self, ctx, sub: str = ""):
        if sub.lower() != "setup":
            return await ctx.reply(embed=err("Usage: `$automod setup`"))
        cfg = storage.get_guild(ctx.guild.id)
        am = cfg["automod"]
        embed = discord.Embed(title=f"{E.E_AUTOMOD} Automod Configuration", color=0x5865F2)
        embed.add_field(name="Anti-Selfbot", value="Enabled" if am["antiselfbot"] else "Disabled", inline=True)
        embed.add_field(name="Anti-Link", value="Enabled" if am["antilink"] else "Disabled", inline=True)
        await ctx.reply(embed=embed)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild or message.author.bot:
            return
        if message.author.guild_permissions.administrator:
            return

        cfg = storage.get_guild(message.guild.id)

        if cfg["automod"]["antilink"] and LINK_PATTERN.search(message.content):
            if not storage.is_whitelisted(message.guild.id, message.author):
                await message.delete()
                warn_msg = await message.channel.send(
                    embed=discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {message.author.mention}, links are not allowed in this server.")
                )
                import asyncio
                await asyncio.sleep(4)
                await warn_msg.delete()

        if cfg["automod"]["antiselfbot"]:
            if not message.author.avatar and message.author.created_at:
                import datetime
                age = (discord.utils.utcnow() - message.author.created_at).days
                if age < 7:
                    await message.channel.send(
                        embed=discord.Embed(
                            color=0xFFA500,
                            description=f"{E.E_WARNING} Potential selfbot detected: {message.author.mention} (account age: {age} days, no avatar).",
                        )
                    )


async def setup(bot):
    await bot.add_cog(Automod(bot))
