import discord
from discord.ext import commands
import aiohttp
import base64
import os
import storage
import storage as E


DISCORD_API = "https://discord.com/api/v10"


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


async def _set_guild_profile_avatar(guild_id: int, image_data: bytes | None, content_type: str = "image/png") -> tuple[bool, str | None]:
    token = os.getenv("TOKEN")
    if not token:
        return False, "The bot token is not available."

    avatar = None
    if image_data is not None:
        encoded = base64.b64encode(image_data).decode("ascii")
        avatar = f"data:{content_type};base64,{encoded}"

    url = f"{DISCORD_API}/guilds/{guild_id}/members/@me"
    headers = {"Authorization": f"Bot {token}"}
    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.patch(url, json={"avatar": avatar}) as response:
            if response.status in (200, 204):
                return True, None
            if response.status in (401, 403):
                return False, "Discord rejected the guild profile update."
            return False, f"Discord returned an error while updating this guild profile ({response.status})."


class Premium(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def _is_premium(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        return cfg.get("premium", False) or ctx.author.id == self.bot.owner_id

    @commands.command(name="autorole", aliases=["ar"])
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def autorole(self, ctx, role: discord.Role = None):
        cfg = storage.get_guild(ctx.guild.id)
        if role is None:
            cfg["autorole"] = None
            storage.save_guild(ctx.guild.id, cfg)
            return await ctx.reply(embed=ok("Auto-role has been cleared."))
        cfg["autorole"] = str(role.id)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Auto-role set to **{role.name}**."))

    @commands.command(name="setpfp")
    @commands.is_owner()
    async def setpfp(self, ctx, url: str):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return await ctx.reply(embed=err("Could not fetch the image from that URL."))
                data = await resp.read()
        await self.bot.user.edit(avatar=data)
        await ctx.reply(embed=ok("Bot profile picture updated."))

    @commands.command(name="setbanner")
    @commands.is_owner()
    async def setbanner(self, ctx, url: str):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return await ctx.reply(embed=err("Could not fetch the image from that URL."))
                data = await resp.read()
        await self.bot.user.edit(banner=data)
        await ctx.reply(embed=ok("Bot banner updated."))

    @commands.command(name="setprofile")
    @commands.is_owner()
    async def setprofile(self, ctx, avatar_url: str, banner_url: str = None):
        async with aiohttp.ClientSession() as session:
            async with session.get(avatar_url) as resp:
                avatar_data = await resp.read() if resp.status == 200 else None
            banner_data = None
            if banner_url:
                async with session.get(banner_url) as resp:
                    banner_data = await resp.read() if resp.status == 200 else None
        kwargs = {}
        if avatar_data:
            kwargs["avatar"] = avatar_data
        if banner_data:
            kwargs["banner"] = banner_data
        await self.bot.user.edit(**kwargs)
        await ctx.reply(embed=ok("Bot profile updated."))

    @commands.command(name="setbio")
    @commands.is_owner()
    async def setbio(self, ctx, *, text: str):
        await ctx.reply(embed=discord.Embed(
            color=0xFFA500,
            description=f"{E.E_WARNING} Bot bio can only be set via the Discord Developer Portal. This is a Discord API limitation."
        ))

    @commands.command(name="resetbotpfp")
    @commands.is_owner()
    async def resetbotpfp(self, ctx):
        await self.bot.user.edit(avatar=None)
        await ctx.reply(embed=ok("Bot profile picture has been reset."))

    @commands.command(name="setserveravatar", aliases=["ssa"])
    @commands.has_permissions(manage_guild=True)
    @commands.bot_has_permissions(manage_guild=True)
    async def setserveravatar(self, ctx, url: str):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return await ctx.reply(embed=err("Could not fetch the image from that URL."))
                data = await resp.read()
                content_type = resp.headers.get("Content-Type", "image/png").split(";", 1)[0].lower()
                if not content_type.startswith("image/"):
                    content_type = "image/png"

        updated, error = await _set_guild_profile_avatar(ctx.guild.id, data, content_type)
        if not updated:
            return await ctx.reply(embed=err(error or "Could not update the guild profile avatar."))
        await ctx.reply(embed=ok("My server profile avatar was updated for this guild only. The main bot profile was not changed."))

    @commands.command(name="resetserveravatar", aliases=["rsa"])
    @commands.has_permissions(manage_guild=True)
    @commands.bot_has_permissions(manage_guild=True)
    async def resetserveravatar(self, ctx):
        updated, error = await _set_guild_profile_avatar(ctx.guild.id, None)
        if not updated:
            return await ctx.reply(embed=err(error or "Could not reset the guild profile avatar."))
        await ctx.reply(embed=ok("My guild-specific avatar was reset. The main bot profile was not changed."))


async def setup(bot):
    await bot.add_cog(Premium(bot))
