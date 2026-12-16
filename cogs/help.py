import discord
from discord.ext import commands
import storage
import storage as E

CATEGORIES = [
    {
        "value": "antinuke",
        "label": "Anti-Nuke",
        "emoji_key": "E_ANTINUKE",
        "commands": [
            ("antinuke (an) enable/disable/status", "Toggle the anti-nuke system"),
            ("antiban enable/disable [limit]", "Anti mass-ban. Default limit: 3"),
            ("antikick enable/disable [limit]", "Anti mass-kick. Default limit: 3"),
            ("antiwebhook enable/disable [limit]", "Auto-delete webhooks on creation"),
            ("antichanneldelete enable/disable [limit]", "Anti channel delete"),
            ("antichannelcreate enable/disable [limit]", "Anti channel create"),
            ("antichannelupdate enable/disable", "Auto-revert channel renames in 2.5s"),
            ("antiguildupdate enable/disable", "Anti server settings change"),
            ("antirolecreate enable/disable", "Anti role create"),
            ("antiroledlete enable/disable", "Anti role delete"),
            ("antiroleupdate enable/disable", "Anti role update"),
            ("antibotadd enable/disable", "Anti unauthorized bot add"),
        ],
    },
    {
        "value": "whitelist",
        "label": "Whitelist",
        "emoji_key": "E_WHITELIST",
        "commands": [
            ("whitelist (wl) add/remove @user", "Whitelist a user from anti-nuke"),
            ("whitelist role-add/role-remove @role", "Whitelist a role"),
            ("allow @user", "Quick-allow a user"),
            ("whitelistrole add/remove @role", "Alias for role whitelist"),
            ("whitelistbot @bot", "Whitelist a bot from anti-bot-add"),
        ],
    },
    {
        "value": "automod",
        "label": "Automod",
        "emoji_key": "E_AUTOMOD",
        "commands": [
            ("antiselfbot enable/disable/status", "Toggle selfbot detection"),
            ("antilink on/off", "Toggle link filtering"),
            ("automod setup", "View automod configuration"),
        ],
    },
    {
        "value": "moderation",
        "label": "Moderation",
        "emoji_key": "E_MOD",
        "commands": [
            ("ban (b) @user [reason]", "Ban a user"),
            ("unban (ub) <id>", "Unban a user by ID"),
            ("kick (k) @user [reason]", "Kick a user"),
            ("timeout (tm) @user <min> [reason]", "Timeout a user"),
            ("purge (c) <amount>", "Delete messages (1-100)"),
            ("purgeuser (pu) @user <amount>", "Delete messages from a specific user"),
            ("warn (w) @user <reason>", "Warn a user"),
            ("warns (ws) [@user]", "View warnings for a user"),
            ("lock (l) [#channel]", "Lock a channel"),
            ("unlock (ul) [#channel]", "Unlock a channel"),
            ("slowmode (sm) <seconds>", "Set slowmode. Use 0 to disable"),
            ("role (r) @user @role", "Toggle a role on a user"),
        ],
    },
    {
        "value": "logging",
        "label": "Logging",
        "emoji_key": "E_LOGGING",
        "commands": [
            ("modlog #channel", "Set the moderation log channel"),
            ("channellog #channel", "Set the channel event log channel"),
            ("memlogs #channel", "Set the member join/leave log channel"),
            ("messagelog #channel", "Set the message delete/edit log channel"),
            ("voicelog #channel", "Set the voice state log channel"),
            ("antinukelog #channel", "Set the anti-nuke action log channel"),
        ],
    },
    {
        "value": "verification",
        "label": "Verification",
        "emoji_key": "E_VERIFY",
        "commands": [
            ("verification setup [#channel] [@role]", "Set up button verification"),
            ("verification disable", "Disable verification"),
            ("verification status", "View verification status"),
        ],
    },
    {
        "value": "premium",
        "label": "Premium",
        "emoji_key": "E_PREMIUM",
        "commands": [
            ("autorole (ar) @role", "Set auto-role for new members"),
            ("setpfp <url>", "Set bot profile picture"),
            ("setbanner <url>", "Set bot banner via URL"),
            ("setprofile <avatar> [banner]", "Set bot profile"),
            ("setbio <text>", "Set bot bio"),
            ("resetbotpfp", "Reset bot profile picture"),
            ("setserveravatar (ssa) <url>", "Set server icon"),
            ("resetserveravatar (rsa)", "Reset server icon"),
        ],
    },
    {
        "value": "utility",
        "label": "Utility",
        "emoji_key": "E_UTILITY",
        "commands": [
            ("afk [reason]", "Set your AFK status"),
            ("avatar (av) [@user]", "View a user's avatar"),
            ("banner (bn) [@user]", "View a user's banner"),
            ("userinfo (ui) [@user]", "View user information"),
            ("serverinfo (si)", "View server information"),
            ("snipe (s) [#channel]", "Snipe the last deleted message"),
            ("stats", "View bot statistics"),
            ("instagram (ig) <user>", "Get Instagram profile link"),
            ("tiktok (tt) <user>", "Get TikTok profile link"),
            ("youtube (yt) <user>", "Get YouTube channel link"),
        ],
    },
    {
        "value": "owner",
        "label": "Owner & Backup",
        "emoji_key": "E_OWNER",
        "commands": [
            ("owner status", "View owner information"),
            ("setprefix <prefix>", "Change the bot prefix"),
            ("setup", "View the setup guide"),
            ("config", "View current bot configuration"),
            ("backup create", "Create a server backup"),
            ("backup restore <code>", "Restore a server backup"),
            ("backup list", "List all server backups"),
            ("globalban <id> [reason]", "Ban a user from all servers the bot is in"),
            ("cyber add/remove @user", "Allow a user to run commands without a prefix"),
            ("cyber list", "List all no-prefix users"),
        ],
    },
]


def _command_pill(prefix: str, command: str) -> str:
    return f"`{prefix}{command}`"


def _home_embed(bot: commands.Bot, prefix: str) -> discord.Embed:
    bot_name = bot.user.display_name if bot.user else "CYBER X"
    embed = discord.Embed(
        title=bot_name,
        description=(
            f"**Prefix:** `{prefix}` — **{len(CATEGORIES)} categories**\n\n"
            f"Welcome to **{bot_name}** — the most powerful Anti-Nuke and "
            "Moderation bot.\n\n"
            "Use the dropdown below to explore categories."
        ),
        color=0x5865F2,
    )
    if bot.user:
        embed.set_thumbnail(url=bot.user.display_avatar.url)
    embed.set_footer(text="CYBER X Security System")
    return embed


def _all_commands_embed(bot: commands.Bot, prefix: str) -> discord.Embed:
    sections = []
    for category in CATEGORIES:
        emoji = getattr(E, category["emoji_key"], "") or ""
        commands_text = ", ".join(
            _command_pill(prefix, command_name)
            for command_name, _description in category["commands"]
        )
        sections.append(f"{emoji} **{category['label']}**\n{commands_text}")

    embed = discord.Embed(
        title="All Commands",
        description="\n\n".join(sections),
        color=0x5865F2,
    )
    if bot.user:
        embed.set_thumbnail(url=bot.user.display_avatar.url)
    embed.set_footer(text="CYBER X Security System")
    return embed


class HelpSelect(discord.ui.Select):
    def __init__(self, prefix: str):
        self.prefix = prefix
        options = [
            discord.SelectOption(
                label=cat["label"],
                value=cat["value"],
                emoji=getattr(E, cat["emoji_key"], None),
            )
            for cat in CATEGORIES
        ]
        super().__init__(placeholder="Select a category", options=options)

    async def callback(self, interaction: discord.Interaction):
        cat = next((c for c in CATEGORIES if c["value"] == self.values[0]), None)
        if not cat:
            return
        emoji = getattr(E, cat["emoji_key"], "")
        desc = "\n".join(
            f"{_command_pill(self.prefix, name)} — {description}"
            for name, description in cat["commands"]
        )
        embed = discord.Embed(
            title=f"{emoji} {cat['label']}",
            description=desc,
            color=0x5865F2,
        )
        embed.set_footer(text=f"Use {self.prefix}help to go back to the menu")
        await interaction.response.edit_message(embed=embed, view=self.view)


class HelpView(discord.ui.View):
    def __init__(self, bot: commands.Bot, prefix: str, author_id: int):
        super().__init__(timeout=120)
        self.bot = bot
        self.prefix = prefix
        self.author_id = author_id
        self.add_item(HelpSelect(prefix))

    @discord.ui.button(label="Home", style=discord.ButtonStyle.secondary, row=0)
    async def home(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(
            embed=_home_embed(self.bot, self.prefix),
            view=self,
        )

    @discord.ui.button(label="All Commands", style=discord.ButtonStyle.secondary, row=0)
    async def all_commands(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        await interaction.response.edit_message(
            embed=_all_commands_embed(self.bot, self.prefix),
            view=self,
        )

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("This menu is not for you.", ephemeral=True)
            return False
        return True

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True


class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help", aliases=["h"])
    async def help_command(self, ctx):
        prefix = storage.get_prefix(ctx.guild.id) if ctx.guild else "$"
        view = HelpView(self.bot, prefix, ctx.author.id)
        await ctx.reply(embed=_home_embed(self.bot, prefix), view=view)


async def setup(bot):
    await bot.add_cog(Help(bot))
