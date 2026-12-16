import discord
from discord.ext import commands
import storage
import storage as E


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


class Whitelist(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="whitelist", aliases=["wl"], invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def whitelist(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        wl = cfg["whitelist"]
        users = [f"<@{u}>" for u in wl["users"]] or ["None"]
        roles = [f"<@&{r}>" for r in wl["roles"]] or ["None"]
        bots = [f"<@{b}>" for b in wl["bots"]] or ["None"]
        embed = discord.Embed(title=f"{E.E_WHITELIST} Whitelist", color=0x5865F2)
        embed.add_field(name="Users", value=", ".join(users), inline=False)
        embed.add_field(name="Roles", value=", ".join(roles), inline=False)
        embed.add_field(name="Bots", value=", ".join(bots), inline=False)
        await ctx.reply(embed=embed)

    @whitelist.command(name="add")
    @commands.has_permissions(administrator=True)
    async def whitelist_add(self, ctx, member: discord.Member):
        cfg = storage.get_guild(ctx.guild.id)
        uid = str(member.id)
        if uid in cfg["whitelist"]["users"]:
            return await ctx.reply(embed=err(f"**{member}** is already whitelisted."))
        cfg["whitelist"]["users"].append(uid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{member}** has been whitelisted."))

    @whitelist.command(name="remove")
    @commands.has_permissions(administrator=True)
    async def whitelist_remove(self, ctx, member: discord.Member):
        cfg = storage.get_guild(ctx.guild.id)
        uid = str(member.id)
        if uid not in cfg["whitelist"]["users"]:
            return await ctx.reply(embed=err(f"**{member}** is not whitelisted."))
        cfg["whitelist"]["users"].remove(uid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{member}** has been removed from the whitelist."))

    @whitelist.command(name="role-add")
    @commands.has_permissions(administrator=True)
    async def whitelist_role_add(self, ctx, role: discord.Role):
        cfg = storage.get_guild(ctx.guild.id)
        rid = str(role.id)
        if rid in cfg["whitelist"]["roles"]:
            return await ctx.reply(embed=err(f"**{role.name}** is already whitelisted."))
        cfg["whitelist"]["roles"].append(rid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Role **{role.name}** has been whitelisted."))

    @whitelist.command(name="role-remove")
    @commands.has_permissions(administrator=True)
    async def whitelist_role_remove(self, ctx, role: discord.Role):
        cfg = storage.get_guild(ctx.guild.id)
        rid = str(role.id)
        if rid not in cfg["whitelist"]["roles"]:
            return await ctx.reply(embed=err(f"**{role.name}** is not whitelisted."))
        cfg["whitelist"]["roles"].remove(rid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Role **{role.name}** has been removed from the whitelist."))

    @commands.command(name="allow")
    @commands.has_permissions(administrator=True)
    async def allow(self, ctx, member: discord.Member):
        cfg = storage.get_guild(ctx.guild.id)
        uid = str(member.id)
        if uid in cfg["whitelist"]["users"]:
            return await ctx.reply(embed=err(f"**{member}** is already whitelisted."))
        cfg["whitelist"]["users"].append(uid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{member}** has been quick-allowed."))

    @commands.group(name="whitelistrole", invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def whitelistrole(self, ctx):
        await ctx.reply(embed=err("Usage: `$whitelistrole add/remove @role`"))

    @whitelistrole.command(name="add")
    @commands.has_permissions(administrator=True)
    async def whitelistrole_add(self, ctx, role: discord.Role):
        cfg = storage.get_guild(ctx.guild.id)
        rid = str(role.id)
        if rid in cfg["whitelist"]["roles"]:
            return await ctx.reply(embed=err(f"**{role.name}** is already whitelisted."))
        cfg["whitelist"]["roles"].append(rid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Role **{role.name}** has been whitelisted."))

    @whitelistrole.command(name="remove")
    @commands.has_permissions(administrator=True)
    async def whitelistrole_remove(self, ctx, role: discord.Role):
        cfg = storage.get_guild(ctx.guild.id)
        rid = str(role.id)
        if rid not in cfg["whitelist"]["roles"]:
            return await ctx.reply(embed=err(f"**{role.name}** is not whitelisted."))
        cfg["whitelist"]["roles"].remove(rid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Role **{role.name}** removed from whitelist."))

    @commands.command(name="whitelistbot")
    @commands.has_permissions(administrator=True)
    async def whitelistbot(self, ctx, bot_member: discord.Member):
        if not bot_member.bot:
            return await ctx.reply(embed=err("That user is not a bot."))
        cfg = storage.get_guild(ctx.guild.id)
        bid = str(bot_member.id)
        if bid in cfg["whitelist"]["bots"]:
            return await ctx.reply(embed=err(f"**{bot_member}** is already whitelisted."))
        cfg["whitelist"]["bots"].append(bid)
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Bot **{bot_member}** has been whitelisted from anti-bot-add."))


async def setup(bot):
    await bot.add_cog(Whitelist(bot))
