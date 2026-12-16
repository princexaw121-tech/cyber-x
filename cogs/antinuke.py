import discord
from discord.ext import commands
import storage
import storage as E


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


def admin_only():
    async def predicate(ctx):
        if not ctx.author.guild_permissions.administrator:
            await ctx.reply(embed=err("You need **Administrator** permission."))
            return False
        return True
    return commands.check(predicate)


async def toggle_sub(ctx, key: str, label: str, args: list, has_limit=False):
    cfg = storage.get_guild(ctx.guild.id)
    action = args[0].lower() if args else ""
    sub = cfg["antinuke"][key]

    if action == "enable":
        sub["enabled"] = True
        if has_limit and len(args) > 1 and args[1].isdigit():
            sub["limit"] = int(args[1])
        storage.save_guild(ctx.guild.id, cfg)
        limit_text = f" (limit: {sub['limit']})" if has_limit else ""
        await ctx.reply(embed=ok(f"**{label}** enabled{limit_text}."))
    elif action == "disable":
        sub["enabled"] = False
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"**{label}** disabled."))
    else:
        usage = f"`${key} enable/disable{' [limit]' if has_limit else ''}`"
        await ctx.reply(embed=err(f"Usage: {usage}"))


class AntiNuke(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="antinuke", aliases=["an"])
    @admin_only()
    async def antinuke(self, ctx, action: str = ""):
        cfg = storage.get_guild(ctx.guild.id)
        an = cfg["antinuke"]
        action = action.lower()

        if action == "enable":
            an["enabled"] = True
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Anti-nuke system **enabled**."))
        elif action == "disable":
            an["enabled"] = False
            storage.save_guild(ctx.guild.id, cfg)
            await ctx.reply(embed=ok("Anti-nuke system **disabled**."))
        elif action == "status":
            embed = discord.Embed(title=f"{E.E_ANTINUKE} Anti-Nuke Status", color=0x5865F2)
            embed.add_field(name="System", value="Enabled" if an["enabled"] else "Disabled", inline=False)
            embed.add_field(name="Anti-Ban", value=f"{'On' if an['antiban']['enabled'] else 'Off'} (limit: {an['antiban']['limit']})", inline=True)
            embed.add_field(name="Anti-Kick", value=f"{'On' if an['antikick']['enabled'] else 'Off'} (limit: {an['antikick']['limit']})", inline=True)
            embed.add_field(name="Anti-Webhook", value=f"{'On' if an['antiwebhook']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Ch Delete", value=f"{'On' if an['antichanneldelete']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Ch Create", value=f"{'On' if an['antichannelcreate']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Ch Update", value=f"{'On' if an['antichannelupdate']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Guild Update", value=f"{'On' if an['antiguildupdate']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Role Create", value=f"{'On' if an['antirolecreate']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Role Delete", value=f"{'On' if an['antiroledlete']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Role Update", value=f"{'On' if an['antiroleupdate']['enabled'] else 'Off'}", inline=True)
            embed.add_field(name="Anti-Bot Add", value=f"{'On' if an['antibotadd']['enabled'] else 'Off'}", inline=True)
            await ctx.reply(embed=embed)
        else:
            await ctx.reply(embed=err("Usage: `$antinuke enable/disable/status`"))

    @commands.command(name="antiban")
    @admin_only()
    async def antiban(self, ctx, *args):
        await toggle_sub(ctx, "antiban", "Anti-Ban", list(args), has_limit=True)

    @commands.command(name="antikick")
    @admin_only()
    async def antikick(self, ctx, *args):
        await toggle_sub(ctx, "antikick", "Anti-Kick", list(args), has_limit=True)

    @commands.command(name="antiwebhook")
    @admin_only()
    async def antiwebhook(self, ctx, *args):
        await toggle_sub(ctx, "antiwebhook", "Anti-Webhook", list(args), has_limit=True)

    @commands.command(name="antichanneldelete")
    @admin_only()
    async def antichanneldelete(self, ctx, *args):
        await toggle_sub(ctx, "antichanneldelete", "Anti-Channel-Delete", list(args), has_limit=True)

    @commands.command(name="antichannelcreate")
    @admin_only()
    async def antichannelcreate(self, ctx, *args):
        await toggle_sub(ctx, "antichannelcreate", "Anti-Channel-Create", list(args), has_limit=True)

    @commands.command(name="antichannelupdate")
    @admin_only()
    async def antichannelupdate(self, ctx, *args):
        await toggle_sub(ctx, "antichannelupdate", "Anti-Channel-Update", list(args))

    @commands.command(name="antiguildupdate")
    @admin_only()
    async def antiguildupdate(self, ctx, *args):
        await toggle_sub(ctx, "antiguildupdate", "Anti-Guild-Update", list(args))

    @commands.command(name="antirolecreate")
    @admin_only()
    async def antirolecreate(self, ctx, *args):
        await toggle_sub(ctx, "antirolecreate", "Anti-Role-Create", list(args))

    @commands.command(name="antiroledlete")
    @admin_only()
    async def antiroledlete(self, ctx, *args):
        await toggle_sub(ctx, "antiroledlete", "Anti-Role-Delete", list(args))

    @commands.command(name="antiroleupdate")
    @admin_only()
    async def antiroleupdate(self, ctx, *args):
        await toggle_sub(ctx, "antiroleupdate", "Anti-Role-Update", list(args))

    @commands.command(name="antibotadd")
    @admin_only()
    async def antibotadd(self, ctx, *args):
        await toggle_sub(ctx, "antibotadd", "Anti-Bot-Add", list(args))


async def setup(bot):
    await bot.add_cog(AntiNuke(bot))
