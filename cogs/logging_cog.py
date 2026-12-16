import discord
from discord.ext import commands
import storage
import storage as E


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


class Logging(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _set_log(self, ctx, key: str, label: str, channel: discord.TextChannel):
        cfg = storage.get_guild(ctx.guild.id)
        cfg["log_channels"][key] = str(channel.id)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{label}** set to {channel.mention}."))

    @commands.command(name="modlog")
    @commands.has_permissions(administrator=True)
    async def modlog(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "modlog", "Moderation Log", channel)

    @commands.command(name="channellog")
    @commands.has_permissions(administrator=True)
    async def channellog(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "channellog", "Channel Log", channel)

    @commands.command(name="memlogs")
    @commands.has_permissions(administrator=True)
    async def memlogs(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "memberlog", "Member Log", channel)

    @commands.command(name="messagelog")
    @commands.has_permissions(administrator=True)
    async def messagelog(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "messagelog", "Message Log", channel)

    @commands.command(name="voicelog")
    @commands.has_permissions(administrator=True)
    async def voicelog(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "voicelog", "Voice Log", channel)

    @commands.command(name="antinukelog")
    @commands.has_permissions(administrator=True)
    async def antinukelog(self, ctx, channel: discord.TextChannel):
        await self._set_log(ctx, "antinukelog", "Anti-Nuke Log", channel)


async def setup(bot):
    await bot.add_cog(Logging(bot))
