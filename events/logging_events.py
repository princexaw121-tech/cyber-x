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


class LoggingEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ─── Message Delete ──────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        if not message.guild or message.author.bot:
            return
        ch = get_log_channel(self.bot, message.guild.id, "messagelog")
        if not ch:
            return
        content = message.content[:900] if message.content else "*[No content]*"
        attachments = ", ".join(a.filename for a in message.attachments) if message.attachments else None
        desc = (
            f"↳ **User:** {message.author} ( {message.author.id} )\n"
            f"↳ **Channel:** {message.channel.mention}\n"
            f"↳ **Content:** {content}\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        if attachments:
            desc += f"\n↳ **Attachments:** {attachments}"
        embed = discord.Embed(title="Message Deleted", description=desc, color=0xFF4444)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Message Edit ────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):
        if not after.guild or after.author.bot:
            return
        if before.content == after.content:
            return
        ch = get_log_channel(self.bot, after.guild.id, "messagelog")
        if not ch:
            return
        desc = (
            f"↳ **User:** {after.author} ( {after.author.id} )\n"
            f"↳ **Channel:** {after.channel.mention}\n"
            f"↳ **Before:** {before.content[:400] or '*[No content]*'}\n"
            f"↳ **After:** {after.content[:400] or '*[No content]*'}\n"
            f"↳ **Jump:** [Click here]({after.jump_url})\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Message Edited", description=desc, color=0xFFA500)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Channel Create ──────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        ch = get_log_channel(self.bot, channel.guild.id, "channellog")
        if not ch:
            return
        desc = (
            f"↳ **Name:** #{channel.name}\n"
            f"↳ **Type:** {str(channel.type).title()}\n"
            f"↳ **Category:** {channel.category.name if channel.category else 'None'}\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Channel Created", description=desc, color=0x00CC88)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Channel Delete ──────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        ch = get_log_channel(self.bot, channel.guild.id, "channellog")
        if not ch:
            return
        desc = (
            f"↳ **Name:** #{channel.name}\n"
            f"↳ **Type:** {str(channel.type).title()}\n"
            f"↳ **Category:** {channel.category.name if channel.category else 'None'}\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Channel Deleted", description=desc, color=0xFF4444)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Channel Update ──────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        if before.name == after.name:
            return
        ch = get_log_channel(self.bot, after.guild.id, "channellog")
        if not ch:
            return
        desc = (
            f"↳ **Channel:** #{before.name}\n"
            f"↳ **Before:** {before.name}\n"
            f"↳ **After:** {after.name}\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Channel Updated", description=desc, color=0xFFA500)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Voice State ─────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        ch = get_log_channel(self.bot, member.guild.id, "voicelog")
        if not ch:
            return
        if before.channel == after.channel:
            return
        if not before.channel and after.channel:
            title = "Voice Joined"
            color = 0x00CC88
            desc = (
                f"↳ **User:** {member} ( {member.id} )\n"
                f"↳ **Action:** Joined\n"
                f"↳ **Channel:** {after.channel.name}\n"
                f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
            )
        elif before.channel and not after.channel:
            title = "Voice Left"
            color = 0xFF4444
            desc = (
                f"↳ **User:** {member} ( {member.id} )\n"
                f"↳ **Action:** Left\n"
                f"↳ **Channel:** {before.channel.name}\n"
                f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
            )
        else:
            title = "Voice Moved"
            color = 0xFFA500
            desc = (
                f"↳ **User:** {member} ( {member.id} )\n"
                f"↳ **Action:** Moved\n"
                f"↳ **From:** {before.channel.name}\n"
                f"↳ **To:** {after.channel.name}\n"
                f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
            )
        embed = discord.Embed(title=title, description=desc, color=color)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Member Ban ──────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_ban(self, guild: discord.Guild, user):
        ch = get_log_channel(self.bot, guild.id, "modlog")
        if not ch:
            return
        desc = (
            f"↳ **User:** {user} ( {user.id} )\n"
            f"↳ **Action:** Ban\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Member Banned", description=desc, color=0xFF4444)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)

    # ─── Member Unban ────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_unban(self, guild: discord.Guild, user):
        ch = get_log_channel(self.bot, guild.id, "modlog")
        if not ch:
            return
        desc = (
            f"↳ **User:** {user} ( {user.id} )\n"
            f"↳ **Action:** Unban\n"
            f"↳ **Time:** {ph_time().strftime('%I:%M:%S %p')}"
        )
        embed = discord.Embed(title="Member Unbanned", description=desc, color=0x00CC88)
        embed.timestamp = discord.utils.utcnow()
        await ch.send(embed=embed)


async def setup(bot):
    await bot.add_cog(LoggingEvents(bot))
