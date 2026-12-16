import discord
from discord.ext import commands
import storage
import storage as E
import time


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")


class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.start_time = time.time()

    @commands.command(name="afk")
    async def afk(self, ctx, *, reason="AFK"):
        storage.set_afk(ctx.author.id, reason)
        await ctx.reply(
            embed=discord.Embed(color=0x5865F2, description=f"💤 You are now AFK: **{reason}**"),
            delete_after=5,
        )

    @commands.command(name="avatar", aliases=["av"])
    async def avatar(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        embed = discord.Embed(title=f"{member}'s Avatar", color=0x5865F2)
        embed.set_image(url=member.display_avatar.url)
        await ctx.reply(embed=embed)

    @commands.command(name="banner", aliases=["bn"])
    async def banner(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        user = await self.bot.fetch_user(member.id)
        if not user.banner:
            return await ctx.reply(embed=err(f"**{member}** has no banner."))
        embed = discord.Embed(title=f"{member}'s Banner", color=0x5865F2)
        embed.set_image(url=user.banner.url)
        await ctx.reply(embed=embed)

    @commands.command(name="userinfo", aliases=["ui"])
    async def userinfo(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        roles = [r.mention for r in reversed(member.roles) if r.name != "@everyone"]
        embed = discord.Embed(title=f"User Info — {member}", color=member.color)
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Nickname", value=member.nick or "None", inline=True)
        embed.add_field(name="Bot", value="Yes" if member.bot else "No", inline=True)
        embed.add_field(name="Account Created", value=f"<t:{int(member.created_at.timestamp())}:F>", inline=False)
        embed.add_field(name="Joined Server", value=f"<t:{int(member.joined_at.timestamp())}:F>" if member.joined_at else "Unknown", inline=False)
        embed.add_field(name=f"Roles ({len(roles)})", value=" ".join(roles[:10]) or "None", inline=False)
        await ctx.reply(embed=embed)

    @commands.command(name="serverinfo", aliases=["si"])
    async def serverinfo(self, ctx):
        g = ctx.guild
        embed = discord.Embed(title=f"Server Info — {g.name}", color=0x5865F2)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        embed.add_field(name="ID", value=g.id, inline=True)
        embed.add_field(name="Owner", value=g.owner.mention if g.owner else "Unknown", inline=True)
        embed.add_field(name="Members", value=g.member_count, inline=True)
        embed.add_field(name="Channels", value=len(g.channels), inline=True)
        embed.add_field(name="Roles", value=len(g.roles), inline=True)
        embed.add_field(name="Boosts", value=g.premium_subscription_count, inline=True)
        embed.add_field(name="Verification Level", value=str(g.verification_level).title(), inline=True)
        embed.add_field(name="Created", value=f"<t:{int(g.created_at.timestamp())}:F>", inline=False)
        await ctx.reply(embed=embed)

    @commands.command(name="snipe", aliases=["s"])
    async def snipe(self, ctx, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        snipe = storage.get_snipe(channel.id)
        if not snipe:
            return await ctx.reply(embed=err("Nothing to snipe in that channel."))
        embed = discord.Embed(
            description=snipe["content"] or "*[No text content]*",
            color=0x5865F2,
            timestamp=discord.utils.utcnow(),
        )
        embed.set_author(name=snipe["author_tag"])
        embed.set_footer(text=f"Sniped from #{channel.name}")
        if snipe["attachments"]:
            embed.set_image(url=snipe["attachments"][0])
        await ctx.reply(embed=embed)

    @commands.command(name="stats")
    async def stats(self, ctx):
        uptime_secs = int(time.time() - self.start_time)
        h, rem = divmod(uptime_secs, 3600)
        m, s = divmod(rem, 60)
        embed = discord.Embed(title=f"{E.E_STATS} CYBER X Bot Stats", color=0x5865F2)
        embed.add_field(name="Servers", value=len(self.bot.guilds), inline=True)
        embed.add_field(name="Users", value=sum(g.member_count or 0 for g in self.bot.guilds), inline=True)
        embed.add_field(name="Uptime", value=f"{h}h {m}m {s}s", inline=True)
        embed.add_field(name="Ping", value=f"{round(self.bot.latency * 1000)}ms", inline=True)
        await ctx.reply(embed=embed)

    @commands.command(name="instagram", aliases=["ig"])
    async def instagram(self, ctx, username: str):
        await ctx.reply(embed=discord.Embed(
            color=0xE1306C,
            description=f"**Instagram** — [{username}](https://www.instagram.com/{username}/)",
        ))

    @commands.command(name="tiktok", aliases=["tt"])
    async def tiktok(self, ctx, username: str):
        await ctx.reply(embed=discord.Embed(
            color=0x010101,
            description=f"**TikTok** — [{username}](https://www.tiktok.com/@{username})",
        ))

    @commands.command(name="youtube", aliases=["yt"])
    async def youtube(self, ctx, username: str):
        await ctx.reply(embed=discord.Embed(
            color=0xFF0000,
            description=f"**YouTube** — [{username}](https://www.youtube.com/@{username})",
        ))

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        storage.set_snipe(
            message.channel.id,
            message.content,
            str(message.author),
            message.author.id,
            [a.url for a in message.attachments],
        )


async def setup(bot):
    await bot.add_cog(Utility(bot))
