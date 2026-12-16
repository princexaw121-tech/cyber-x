import discord
from discord.ext import commands
import storage
from datetime import timezone, timedelta

PH_TZ = timezone(timedelta(hours=8))

def ph_time():
    """Return current Philippine Standard Time (UTC+8)."""
    return discord.utils.utcnow().astimezone(PH_TZ)

def get_log_channel(bot, guild_id: int, key: str):
    cfg = storage.get_guild(guild_id)
    ch_id = cfg["log_channels"].get(key)
    if not ch_id:
        return None
    guild = bot.get_guild(guild_id)
    if not guild:
        return None
    return guild.get_channel(int(ch_id))


class MemberEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        guild = member.guild
        cfg = storage.get_guild(guild.id)

        # Global ban check
        if storage.is_global_banned(member.id):
            try:
                await member.ban(reason="[CYBER X] Globally banned user")
            except Exception:
                pass
            return

        # Auto-role
        autorole_id = cfg.get("autorole")
        if autorole_id:
            role = guild.get_role(int(autorole_id))
            if role:
                try:
                    await member.add_roles(role, reason="[CYBER X] Auto-role on join")
                except Exception:
                    pass

        # Member join log
        ch = get_log_channel(self.bot, guild.id, "memberlog")
        if ch:
            desc = (
                f"↳ **User:** {member} ( {member.id} )\n"
                f"↳ **Account Created:** <t:{int(member.created_at.timestamp())}:R>\n"
                f"↳ **Member Count:** {guild.member_count}\n"
                f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
            )
            embed = discord.Embed(title="Member Joined", description=desc, color=0x00CC88)
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.timestamp = discord.utils.utcnow()
            await ch.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        guild = member.guild
        ch = get_log_channel(self.bot, guild.id, "memberlog")
        if not ch:
            return
        roles = [r.name for r in member.roles if r.name != "@everyone"]
        roles_str = ", ".join(roles[:8]) if roles else "None"
        desc = (
            f"↳ **User:** {member} ( {member.id} )\n"
            f"↳ **Roles:** {roles_str}\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Member Left", description=desc, color=0xFF4444)
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        ch = get_log_channel(self.bot, after.guild.id, "memberlog")
        if not ch:
            return

        added_roles = [r for r in after.roles if r not in before.roles]
        removed_roles = [r for r in before.roles if r not in after.roles]
        nick_changed = before.nick != after.nick

        if not added_roles and not removed_roles and not nick_changed:
            return

        lines = [f"↳ **User:** {after} ( {after.id} )"]
        if added_roles:
            lines.append(f"↳ **Roles Added:** {', '.join(r.name for r in added_roles)}")
        if removed_roles:
            lines.append(f"↳ **Roles Removed:** {', '.join(r.name for r in removed_roles)}")
        if nick_changed:
            lines.append(f"↳ **Nick Before:** {before.nick or 'None'}")
            lines.append(f"↳ **Nick After:** {after.nick or 'None'}")
        lines.append(f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}")

        embed = discord.Embed(title="Member Updated", description="\n".join(lines), color=0xFFA500)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)


async def setup(bot):
    await bot.add_cog(MemberEvents(bot))
