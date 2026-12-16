import discord
from discord.ext import commands
import asyncio
import storage
from datetime import timezone, timedelta

PH_TZ = timezone(timedelta(hours=8))

def ph_time():
    """Return current Philippine Standard Time (UTC+8)."""
    return discord.utils.utcnow().astimezone(PH_TZ)

async def punish(guild: discord.Guild, member: discord.Member, reason: str):
    try:
        bot_member = guild.me
        safe_roles = [r for r in member.roles if r.position < bot_member.top_role.position and not r.managed and r != guild.default_role]
        if safe_roles:
            await member.remove_roles(*safe_roles, reason=reason)
    except Exception:
        pass
    try:
        await guild.ban(member, reason=reason, delete_message_days=0)
    except Exception:
        pass


async def log_action(bot, guild_id: int, embed: discord.Embed):
    cfg = storage.get_guild(guild_id)
    log_ch = cfg["log_channels"].get("antinukelog")
    if log_ch:
        guild = bot.get_guild(guild_id)
        if guild:
            ch = guild.get_channel(int(log_ch))
            if ch:
                await ch.send(embed=embed)


async def get_executor(guild: discord.Guild, action: discord.AuditLogAction, target=None):
    try:
        async for entry in guild.audit_logs(limit=1, action=action):
            if target is None or (hasattr(entry, "target") and entry.target and str(entry.target.id) == str(getattr(target, "id", None))):
                return entry.user
            return entry.user
    except Exception:
        return None
    return None


def antinuke_embed(guild: discord.Guild, action: str, executor, details: str, result: str) -> discord.Embed:
    """Build the standard CYBER X Anti-Nuke Alert embed (image-1 style)."""
    desc = (
        f"▶ **Server:** {guild.name}\n"
        f"▶ **Action:** Malicious Action: {action}\n"
        f"▶ **Details:** {details}"
    )
    embed = discord.Embed(
        title="CYBER X Anti-Nuke Alert",
        description=desc,
        color=0xFF4444,
    )
    embed.add_field(name="Attacker", value=f"↳ {executor.mention}\n↳ {executor.id}", inline=True)
    embed.add_field(name="Result", value=f"↳ {result}", inline=True)
    embed.set_footer(text=f"CYBER X Anti-Nuke System • {ph_time().strftime('%m/%d/%Y %I:%M %p')}")
    return embed


class AntiNukeEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ─── Anti-Ban ────────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_ban(self, guild: discord.Guild, user):
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antiban"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.ban, user)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        count = storage.track_action(guild.id, executor.id, "ban")
        limit = an["antiban"].get("limit", 3)
        if count >= limit:
            if member:
                await punish(guild, member, f"[CYBER X Anti-Nuke] Mass-ban detected ({count} bans)")
            embed = antinuke_embed(guild, "Mass Ban", executor, f"{count} members banned", "Roles stripped & banned")
            await log_action(self.bot, guild.id, embed)

        try:
            await guild.unban(user, reason="[CYBER X Anti-Nuke] Auto-unban after anti-ban trigger")
        except Exception:
            pass

    # ─── Anti-Kick ───────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        guild = member.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antikick"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.kick, member)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        exec_member = guild.get_member(executor.id)
        if exec_member and storage.is_whitelisted(guild.id, exec_member):
            return

        count = storage.track_action(guild.id, executor.id, "kick")
        limit = an["antikick"].get("limit", 3)
        if count >= limit:
            if exec_member:
                await punish(guild, exec_member, f"[CYBER X Anti-Nuke] Mass-kick detected ({count} kicks)")
            embed = antinuke_embed(guild, "Mass Kick", executor, f"{count} members kicked", "Roles stripped & banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Webhook ────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_webhooks_update(self, channel: discord.TextChannel):
        guild = channel.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antiwebhook"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.webhook_create)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        try:
            webhooks = await channel.webhooks()
            async for entry in guild.audit_logs(limit=3, action=discord.AuditLogAction.webhook_create):
                for wh in webhooks:
                    if wh.id == entry.target.id:
                        await wh.delete(reason="[CYBER X Anti-Nuke] Unauthorized webhook")
        except Exception:
            pass

        count = storage.track_action(guild.id, executor.id, "webhook")
        limit = an["antiwebhook"].get("limit", 3)
        if count >= limit and member:
            await punish(guild, member, "[CYBER X Anti-Nuke] Mass-webhook detected")
            embed = antinuke_embed(guild, "Webhook Create", executor, "Unauthorized webhook created", "Webhook deleted & user banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Channel Delete ─────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        guild = channel.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antichanneldelete"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.channel_delete)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        count = storage.track_action(guild.id, executor.id, "ch_delete")
        limit = an["antichanneldelete"].get("limit", 3)
        if count >= limit:
            if member:
                await punish(guild, member, f"[CYBER X Anti-Nuke] Mass channel delete ({count})")
            embed = antinuke_embed(guild, "Mass Channel Delete", executor, f"{count} channels deleted", "Offender banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Channel Create ─────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        guild = channel.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antichannelcreate"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.channel_create)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        count = storage.track_action(guild.id, executor.id, "ch_create")
        limit = an["antichannelcreate"].get("limit", 3)
        if count >= limit:
            try:
                await channel.delete(reason="[CYBER X Anti-Nuke] Unauthorized channel creation")
            except Exception:
                pass
            if member:
                await punish(guild, member, f"[CYBER X Anti-Nuke] Mass channel create ({count})")
            embed = antinuke_embed(guild, "Mass Channel Create", executor, f"{count} channels created", "Channel deleted & user banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Channel Update ─────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        guild = after.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antichannelupdate"]["enabled"]:
            return
        if before.name == after.name:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.channel_update)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        await asyncio.sleep(2.5)
        try:
            await after.edit(name=before.name, reason="[CYBER X Anti-Nuke] Channel rename reverted")
        except Exception:
            pass

        embed = antinuke_embed(guild, "Channel Rename", executor, f"#{before.name} → #{after.name}", "Name reverted")
        embed.color = 0xFFA500
        await log_action(self.bot, guild.id, embed)

    # ─── Anti-Guild Update ───────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_update(self, before: discord.Guild, after: discord.Guild):
        cfg = storage.get_guild(after.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antiguildupdate"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(after, discord.AuditLogAction.guild_update)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == after.owner_id:
            return

        member = after.get_member(executor.id)
        if member and storage.is_whitelisted(after.id, member):
            return

        detail = f"{before.name} → {after.name}" if before.name != after.name else "Server settings changed"
        embed = antinuke_embed(after, "Guild Update", executor, detail, "Action logged")
        embed.color = 0xFFA500
        await log_action(self.bot, after.id, embed)

    # ─── Anti-Role Create ────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_role_create(self, role: discord.Role):
        guild = role.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antirolecreate"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.role_create)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        count = storage.track_action(guild.id, executor.id, "role_create")
        if count >= 3:
            try:
                await role.delete(reason="[CYBER X Anti-Nuke] Unauthorized role creation")
            except Exception:
                pass
            if member:
                await punish(guild, member, "[CYBER X Anti-Nuke] Mass role creation")
            embed = antinuke_embed(guild, "Mass Role Create", executor, f"{count} roles created", "Role deleted & user banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Role Delete ────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_role_delete(self, role: discord.Role):
        guild = role.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antiroledlete"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.role_delete)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        count = storage.track_action(guild.id, executor.id, "role_delete")
        if count >= 3:
            if member:
                await punish(guild, member, "[CYBER X Anti-Nuke] Mass role deletion")
            embed = antinuke_embed(guild, "Mass Role Delete", executor, f"{count} roles deleted", "Offender banned")
            await log_action(self.bot, guild.id, embed)

    # ─── Anti-Role Update ────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_role_update(self, before: discord.Role, after: discord.Role):
        guild = after.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antiroleupdate"]["enabled"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.role_update)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        member = guild.get_member(executor.id)
        if member and storage.is_whitelisted(guild.id, member):
            return

        embed = antinuke_embed(guild, "Role Update", executor, f"Role: {after.name}", "Action logged")
        embed.color = 0xFFA500
        await log_action(self.bot, guild.id, embed)

    # ─── Anti-Bot Add ────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if not member.bot:
            return
        guild = member.guild
        cfg = storage.get_guild(guild.id)
        an = cfg["antinuke"]
        if not an["enabled"] or not an["antibotadd"]["enabled"]:
            return

        if str(member.id) in cfg["whitelist"]["bots"]:
            return

        await asyncio.sleep(0.5)
        executor = await get_executor(guild, discord.AuditLogAction.bot_add, member)
        if not executor or executor.id == self.bot.user.id:
            return
        if executor.id == guild.owner_id:
            return

        exec_member = guild.get_member(executor.id)
        if exec_member and storage.is_whitelisted(guild.id, exec_member):
            return

        try:
            await member.kick(reason="[CYBER X Anti-Nuke] Unauthorized bot addition")
        except Exception:
            pass

        if exec_member:
            await punish(guild, exec_member, "[CYBER X Anti-Nuke] Unauthorized bot add")

        embed = antinuke_embed(guild, "Bot Add", executor, f"Bot: {member} ( {member.id} )", "Bot kicked & adder banned")
        embed.add_field(name="Bot", value=f"↳ {member.mention}\n↳ {member.id}", inline=True)
        await log_action(self.bot, guild.id, embed)


async def setup(bot):
    await bot.add_cog(AntiNukeEvents(bot))
