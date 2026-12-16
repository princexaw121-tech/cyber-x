import discord
from discord.ext import commands
import storage
import storage as E


def err(msg): return discord.Embed(color=0xFF4444, description=f"{E.E_ERROR} {msg}")
def ok(msg):  return discord.Embed(color=0x00CC88, description=f"{E.E_SUCCESS} {msg}")


class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verify", style=discord.ButtonStyle.success, custom_id="cy_verify_btn", emoji="✅")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        cfg = storage.get_guild(interaction.guild.id)
        v = cfg.get("verification", {})
        if not v.get("enabled"):
            return await interaction.response.send_message("Verification hasn't been set up yet.", ephemeral=True)
        role_id = v.get("role_id")
        if not role_id:
            return await interaction.response.send_message("No verification role has been set.", ephemeral=True)
        role = interaction.guild.get_role(int(role_id))
        if not role:
            return await interaction.response.send_message("Couldn't find that role. It may have been deleted.", ephemeral=True)
        if role in interaction.user.roles:
            return await interaction.response.send_message("You're already verified.", ephemeral=True)
        await interaction.user.add_roles(role, reason="Verification")
        await interaction.response.send_message(f"{E.E_SUCCESS} Verified! You're good to go.", ephemeral=True)


class Verification(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.add_view(VerifyButton())

    @commands.group(name="verification", invoke_without_command=True)
    @commands.has_permissions(administrator=True)
    async def verification(self, ctx):
        await ctx.reply(embed=err("Usage: `$verification setup/disable/status`"))

    @verification.command(name="setup")
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def setup(self, ctx, channel: discord.TextChannel = None, role: discord.Role = None):
        channel = channel or ctx.channel
        cfg = storage.get_guild(ctx.guild.id)

        if not role:
            return await ctx.reply(embed=err("Usage: `$verification setup [#channel] [@role]`"))

        embed = discord.Embed(
            title=f"{E.E_VERIFY} Server Verification",
            description="Click the button below to verify yourself and gain access to the server.",
            color=0x5865F2,
        )
        view = VerifyButton()
        sent = await channel.send(embed=embed, view=view)

        cfg["verification"] = {
            "enabled": True,
            "channel_id": str(channel.id),
            "role_id": str(role.id),
            "message_id": str(sent.id),
        }
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok(f"Verification set up in {channel.mention} with role **{role.name}**."))

    @verification.command(name="disable")
    @commands.has_permissions(administrator=True)
    async def disable(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        cfg["verification"]["enabled"] = False
        storage.save_guild(ctx.guild.id, cfg)
        await ctx.reply(embed=ok("Verification has been disabled."))

    @verification.command(name="status")
    async def status(self, ctx):
        cfg = storage.get_guild(ctx.guild.id)
        v = cfg.get("verification", {})
        embed = discord.Embed(title=f"{E.E_VERIFY} Verification Status", color=0x5865F2)
        embed.add_field(name="Enabled", value="Yes" if v.get("enabled") else "No", inline=True)
        ch = f"<#{v['channel_id']}>" if v.get("channel_id") else "Not set"
        r = f"<@&{v['role_id']}>" if v.get("role_id") else "Not set"
        embed.add_field(name="Channel", value=ch, inline=True)
        embed.add_field(name="Role", value=r, inline=True)
        await ctx.reply(embed=embed)


async def setup(bot):
    await bot.add_cog(Verification(bot))
