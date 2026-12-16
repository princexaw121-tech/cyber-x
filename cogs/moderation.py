import discord
from discord.ext import commands
import storage
import storage as E
from datetime import timezone, timedelta

PH_TZ = timezone(timedelta(hours=8))


def ph_time():
    return discord.utils.utcnow().astimezone(PH_TZ)


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


def mod_log_embed(title: str, color: int, **fields) -> discord.Embed:
    lines = []
    for key, val in fields.items():
        lines.append(f"↳ **{key}:** {val}")
    lines.append(f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}")
    embed = discord.Embed(title=title, description="\n".join(lines), color=color)
    embed.timestamp = discord.utils.utcnow()
    return embed


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="ban", aliases=["b"])
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="No reason provided"):
        if member.top_role >= ctx.author.top_role:
            return await ctx.reply(embed=err("You cannot ban someone with an equal or higher role."))
        await member.ban(reason=f"{ctx.author} | {reason}")
        await ctx.reply(embed=ok(f"**{member}** has been banned.\n**Reason:** {reason}"))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Member Banned", 0xFF4444,
                    User=f"{member} ( {member.id} )",
                    Moderator=str(ctx.author),
                    Reason=reason)
                await ch.send(embed=e)

    @commands.command(name="unban", aliases=["ub"])
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def unban(self, ctx, user_id: int):
        try:
            user = await self.bot.fetch_user(user_id)
            await ctx.guild.unban(user)
            await ctx.reply(embed=ok(f"**{user}** has been unbanned."))
            cfg = storage.get_guild(ctx.guild.id)
            log_ch = cfg["log_channels"].get("modlog")
            if log_ch:
                ch = ctx.guild.get_channel(int(log_ch))
                if ch:
                    e = mod_log_embed("Member Unbanned", 0x00CC88,
                        User=f"{user} ( {user.id} )",
                        Moderator=str(ctx.author))
                    await ch.send(embed=e)
        except discord.NotFound:
            await ctx.reply(embed=err("That user is not banned or the ID is invalid."))

    @commands.command(name="kick", aliases=["k"])
    @commands.has_permissions(kick_members=True)
    @commands.bot_has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason="No reason provided"):
        if member.top_role >= ctx.author.top_role:
            return await ctx.reply(embed=err("You cannot kick someone with an equal or higher role."))
        await member.kick(reason=f"{ctx.author} | {reason}")
        await ctx.reply(embed=ok(f"**{member}** has been kicked.\n**Reason:** {reason}"))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Member Kicked", 0xFF6600,
                    User=f"{member} ( {member.id} )",
                    Moderator=str(ctx.author),
                    Reason=reason)
                await ch.send(embed=e)

    @commands.command(name="timeout", aliases=["tm"])
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def timeout(self, ctx, member: discord.Member, minutes: int, *, reason="No reason provided"):
        if minutes < 1 or minutes > 40320:
            return await ctx.reply(embed=err("Duration must be between 1 and 40320 minutes (28 days)."))
        import datetime
        until = discord.utils.utcnow() + datetime.timedelta(minutes=minutes)
        await member.timeout(until, reason=f"{ctx.author} | {reason}")
        await ctx.reply(embed=ok(f"**{member}** has been timed out for **{minutes} min**.\n**Reason:** {reason}"))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Member Timed Out", 0xFFA500,
                    User=f"{member} ( {member.id} )",
                    Action="Timeout",
                    Duration=f"{minutes} minutes",
                    Moderator=str(ctx.author),
                    Reason=reason)
                await ch.send(embed=e)

    @commands.command(name="purge", aliases=["c"])
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def purge(self, ctx, amount: int):
        if amount < 1 or amount > 100:
            return await ctx.reply(embed=err("Amount must be between 1 and 100."))
        await ctx.message.delete()
        deleted = await ctx.channel.purge(limit=amount)
        msg = await ctx.send(embed=ok(f"Deleted **{len(deleted)}** messages."))
        import asyncio
        await asyncio.sleep(3)
        await msg.delete()

    @commands.command(name="purgeuser", aliases=["pu"])
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def purgeuser(self, ctx, member: discord.Member, amount: int):
        if amount < 1 or amount > 100:
            return await ctx.reply(embed=err("Amount must be between 1 and 100."))
        await ctx.message.delete()
        deleted = await ctx.channel.purge(limit=200, check=lambda m: m.author.id == member.id, before=ctx.message)
        deleted = deleted[:amount]
        msg = await ctx.send(embed=ok(f"Deleted **{len(deleted)}** messages from **{member}**."))
        import asyncio
        await asyncio.sleep(3)
        await msg.delete()

    @commands.command(name="warn", aliases=["w"])
    @commands.has_permissions(moderate_members=True)
    async def warn(self, ctx, member: discord.Member, *, reason: str):
        count = storage.add_warning(ctx.guild.id, member.id, ctx.author.id, reason)
        await ctx.reply(embed=ok(f"**{member}** has been warned.\n**Reason:** {reason}\n**Total Warnings:** {count}"))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Member Warned", 0xFFA500,
                    User=f"{member} ( {member.id} )",
                    Moderator=str(ctx.author),
                    Reason=reason,
                    **{"Total Warnings": str(count)})
                await ch.send(embed=e)
        try:
            await member.send(embed=discord.Embed(
                color=0xFFA500,
                description=f"{E.E_WARNING} You have been warned in **{ctx.guild.name}**.\n**Reason:** {reason}"
            ))
        except Exception:
            pass

    @commands.command(name="warns", aliases=["ws"])
    async def warns(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        warns = storage.get_warnings(ctx.guild.id, member.id)
        if not warns:
            return await ctx.reply(embed=discord.Embed(color=0x5865F2, description=f"**{member}** has no warnings."))
        lines = []
        for i, w in enumerate(warns, 1):
            lines.append(f"**{i}.** {w['reason']}\n> By <@{w['moderator_id']}> • <t:{w['timestamp']}:R>")
        embed = discord.Embed(
            title=f"Warnings — {member}",
            description="\n\n".join(lines),
            color=0xFFA500,
        )
        embed.set_footer(text=f"Total: {len(warns)} warning(s)")
        await ctx.reply(embed=embed)

    @commands.command(name="lock", aliases=["l"])
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def lock(self, ctx, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        await channel.set_permissions(ctx.guild.default_role, send_messages=False)
        await ctx.reply(embed=ok(f"{E.E_LOCK} {channel.mention} has been locked."))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Channel Locked", 0xFF4444,
                    Channel=channel.mention,
                    Moderator=str(ctx.author))
                await ch.send(embed=e)

    @commands.command(name="unlock", aliases=["ul"])
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def unlock(self, ctx, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        await channel.set_permissions(ctx.guild.default_role, send_messages=None)
        await ctx.reply(embed=ok(f"{E.E_UNLOCK} {channel.mention} has been unlocked."))
        cfg = storage.get_guild(ctx.guild.id)
        log_ch = cfg["log_channels"].get("modlog")
        if log_ch:
            ch = ctx.guild.get_channel(int(log_ch))
            if ch:
                e = mod_log_embed("Channel Unlocked", 0x00CC88,
                    Channel=channel.mention,
                    Moderator=str(ctx.author))
                await ch.send(embed=e)

    @commands.command(name="slowmode", aliases=["sm"])
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def slowmode(self, ctx, seconds: int):
        if seconds < 0 or seconds > 21600:
            return await ctx.reply(embed=err("Seconds must be between 0 and 21600."))
        await ctx.channel.edit(slowmode_delay=seconds)
        if seconds == 0:
            await ctx.reply(embed=ok("Slowmode has been disabled."))
        else:
            await ctx.reply(embed=ok(f"Slowmode set to **{seconds}s**."))

    @commands.command(name="role", aliases=["r"])
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def role(self, ctx, member: discord.Member, role: discord.Role):
        if role >= ctx.guild.me.top_role:
            return await ctx.reply(embed=err("I cannot manage that role."))
        if role in member.roles:
            await member.remove_roles(role)
            await ctx.reply(embed=ok(f"Removed **{role.name}** from **{member}**."))
        else:
            await member.add_roles(role)
            await ctx.reply(embed=ok(f"Added **{role.name}** to **{member}**."))


async def setup(bot):
    await bot.add_cog(Moderation(bot))
