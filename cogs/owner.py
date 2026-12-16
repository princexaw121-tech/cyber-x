import discord
from discord.ext import commands
import storage
import storage as E
import random
import string
import time


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


class Owner(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="owner", invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def owner(self, ctx):
        await ctx.reply(embed=err("Usage: `$owner status`"))

    @owner.command(name="status")
    @commands.has_permissions(administrator=True)
    async def owner_status(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        owner = ctx.guild.owner
        embed = discord.Embed(title=f"{E.E_CROWN} Owner Info", color=0xFFD700)
        embed.add_field(name="Server Owner", value=owner.mention if owner else "Unknown", inline=True)
        embed.add_field(name="Bot Owner ID", value=str(self.bot.owner_id), inline=True)
        embed.add_field(name="Prefix", value=cfg["prefix"], inline=True)
        embed.add_field(name="Premium", value="Yes" if cfg.get("premium") else "No", inline=True)
        await ctx.reply(embed=embed)

    @commands.command(name="setprefix")
    @commands.has_permissions(administrator=True)
    async def setprefix(self, ctx, prefix: str):
        if len(prefix) > 5:
            return await ctx.reply(embed=err("Prefix must be 5 characters or fewer."))
        cfg = storage.get_guild(ctx.guild.id)
        cfg["prefix"] = prefix
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Prefix changed to `{prefix}`."))

    @commands.command(name="setup")
    @commands.has_permissions(administrator=True)
    async def setup(self, ctx):
        prefix = storage.get_prefix(ctx.guild.id)
        embed = discord.Embed(title=f"{E.E_CONFIG} CYBER X Setup Guide", color=0x5865F2)
        embed.add_field(name="1. Set Log Channels", value=f"`{prefix}modlog #channel`\n`{prefix}antinukelog #channel`\n`{prefix}memlogs #channel`", inline=False)
        embed.add_field(name="2. Enable Anti-Nuke", value=f"`{prefix}antinuke enable`\n`{prefix}antiban enable 3`\n`{prefix}antikick enable 3`", inline=False)
        embed.add_field(name="3. Whitelist Trusted Users", value=f"`{prefix}whitelist add @user`\n`{prefix}whitelist role-add @role`", inline=False)
        embed.add_field(name="4. Setup Verification", value=f"`{prefix}verification setup #channel @role`", inline=False)
        embed.add_field(name="5. Automod", value=f"`{prefix}antilink on`\n`{prefix}antiselfbot enable`", inline=False)
        await ctx.reply(embed=embed)

    @commands.command(name="config")
    @commands.has_permissions(administrator=True)
    async def config(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        an = cfg["antinuke"]
        logs = cfg["log_channels"]
        embed = discord.Embed(title=f"{E.E_CONFIG} Server Configuration", color=0x5865F2)
        embed.add_field(name="Prefix", value=cfg["prefix"], inline=True)
        embed.add_field(name="Premium", value="Yes" if cfg.get("premium") else "No", inline=True)
        embed.add_field(name="Anti-Nuke", value="Enabled" if an["enabled"] else "Disabled", inline=True)
        embed.add_field(name="Anti-Link", value="On" if cfg["automod"]["antilink"] else "Off", inline=True)
        embed.add_field(name="Anti-Selfbot", value="On" if cfg["automod"]["antiselfbot"] else "Off", inline=True)
        embed.add_field(name="Verification", value="Enabled" if cfg["verification"]["enabled"] else "Disabled", inline=True)
        mod_log = f"<#{logs['modlog']}>" if logs.get("modlog") else "Not set"
        nuke_log = f"<#{logs['antinukelog']}>" if logs.get("antinukelog") else "Not set"
        embed.add_field(name="Mod Log", value=mod_log, inline=True)
        embed.add_field(name="Anti-Nuke Log", value=nuke_log, inline=True)
        wl_users = len(cfg["whitelist"]["users"])
        wl_roles = len(cfg["whitelist"]["roles"])
        embed.add_field(name="Whitelisted", value=f"{wl_users} user(s) / {wl_roles} role(s)", inline=True)
        await ctx.reply(embed=embed)

    @commands.group(name="backup", invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def backup(self, ctx):
        await ctx.reply(embed=err("Usage: `$backup create / restore <code> / list`"))

    @backup.command(name="create")
    @commands.has_permissions(administrator=True)
    async def backup_create(self, ctx):
        g = ctx.guild
        msg = await ctx.reply(embed=discord.Embed(color=0x5865F2, description="⏳ Creating backup..."))
        channels = []
        for ch in g.channels:
            overwrites = []
            for target, overwrite in ch.overwrites.items():
                overwrites.append({
                    "id": str(target.id),
                    "type": 0 if isinstance(target, discord.Role) else 1,
                    "allow": str(overwrite.pair()[0].value),
                    "deny": str(overwrite.pair()[1].value),
                })
            channels.append({
                "name": ch.name,
                "type": ch.type.value,
                "position": ch.position,
                "topic": getattr(ch, "topic", None),
                "nsfw": getattr(ch, "nsfw", False),
                "parent": ch.category.name if ch.category else None,
                "overwrites": overwrites,
            })
        roles = []
        for role in g.roles:
            if role.name == "@everyone":
                continue
            roles.append({
                "name": role.name,
                "color": role.color.value,
                "hoist": role.hoist,
                "mentionable": role.mentionable,
                "permissions": str(role.permissions.value),
                "position": role.position,
            })
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        storage.save_backup(code, {
            "guild_id": str(g.id),
            "guild_name": g.name,
            "channels": channels,
            "roles": roles,
            "timestamp": int(time.time()),
        })
        await msg.edit(embed=ok(f"Backup created!\n**Code:** `{code}`\nUse `$backup restore {code}` to restore."))

    @backup.command(name="restore")
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_channels=True, manage_roles=True)
    async def backup_restore(self, ctx, code: str):
        bk = storage.get_backup(code)
        if not bk:
            return await ctx.reply(embed=err(f"No backup found with code `{code}`."))
        if bk["guild_id"] != str(ctx.guild.id):
            return await ctx.reply(embed=err("This backup does not belong to this server."))
        msg = await ctx.reply(embed=discord.Embed(color=0x5865F2, description="⏳ Restoring backup... This may take a moment."))
        for role_data in sorted(bk["roles"], key=lambda r: r["position"]):
            existing = discord.utils.get(ctx.guild.roles, name=role_data["name"])
            if not existing:
                try:
                    await ctx.guild.create_role(
                        name=role_data["name"],
                        color=discord.Color(role_data["color"]),
                        hoist=role_data["hoist"],
                        mentionable=role_data["mentionable"],
                        permissions=discord.Permissions(int(role_data["permissions"])),
                    )
                except Exception:
                    pass
        await msg.edit(embed=ok(f"Backup `{code}` has been partially restored. Roles recreated."))

    @backup.command(name="list")
    @commands.has_permissions(administrator=True)
    async def backup_list(self, ctx):
        backups = storage.list_backups(ctx.guild.id)
        if not backups:
            return await ctx.reply(embed=discord.Embed(color=0x5865F2, description="No backups found for this server yet."))
        lines = [f"**{b['code']}** — {b['guild_name']} — <t:{b['timestamp']}:R>" for b in backups]
        embed = discord.Embed(title="📦 Server Backups", description="\n".join(lines), color=0x5865F2)
        await ctx.reply(embed=embed)

    @commands.command(name="globalban")
    @commands.is_owner()
    async def globalban(self, ctx, user_id: int, *, reason="No reason provided"):
        storage.add_global_ban(user_id)
        banned_in = 0
        for guild in self.bot.guilds:
            try:
                user = await self.bot.fetch_user(user_id)
                await guild.ban(user, reason=f"[GLOBALBAN] {reason}")
                banned_in += 1
            except Exception:
                pass
        await ctx.reply(embed=ok(f"User `{user_id}` has been globally banned from **{banned_in}** server(s).\n**Reason:** {reason}"))

    @commands.group(name="cyber", invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def cyber(self, ctx):
        await ctx.reply(embed=err("Usage: `$cyber add/remove @user` or `$cyber list`"))

    @cyber.command(name="add")
    @commands.has_permissions(administrator=True)
    async def cyber_add(self, ctx, member: discord.Member):
        cfg = storage.get_guild(ctx.guild.id)
        uid = str(member.id)
        if uid in cfg.get("space_users", []):
            return await ctx.reply(embed=err(f"**{member}** already has no-prefix access."))
        cfg.setdefault("space_users", []).append(uid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{member}** can now run commands without a prefix."))

    @cyber.command(name="remove")
    @commands.has_permissions(administrator=True)
    async def cyber_remove(self, ctx, member: discord.Member):
        cfg = storage.get_guild(ctx.guild.id)
        uid = str(member.id)
        if uid not in cfg.get("space_users", []):
            return await ctx.reply(embed=err(f"**{member}** does not have no-prefix access."))
        cfg["space_users"].remove(uid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{member}**'s no-prefix access has been removed."))

    @cyber.command(name="list")
    @commands.has_permissions(administrator=True)
    async def cyber_list(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        users = cfg.get("space_users", [])
        if not users:
            return await ctx.reply(embed=discord.Embed(color=0x5865F2, description="Nobody has prefix-free access."))
        mentions = [f"<@{u}>" for u in users]
        embed = discord.Embed(title="No-Prefix Users", description="\n".join(mentions), color=0x5865F2)
        await ctx.reply(embed=embed)


async def setup(bot):
    await bot.add_cog(Owner(bot))
