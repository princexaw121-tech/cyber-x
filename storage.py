from __future__ import annotations
import json
import os
import time
import discord

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "data.json")

DEFAULT_GUILD = {
    "prefix": "$",
    "log_channels": {
        "modlog": None,
        "channellog": None,
        "memberlog": None,
        "messagelog": None,
        "voicelog": None,
        "antinukelog": None,
    },
    "antinuke": {
        "enabled": False,
        "antiban": {"enabled": False, "limit": 3},
        "antikick": {"enabled": False, "limit": 3},
        "antiwebhook": {"enabled": False, "limit": 3},
        "antichanneldelete": {"enabled": False, "limit": 3},
        "antichannelcreate": {"enabled": False, "limit": 3},
        "antichannelupdate": {"enabled": False},
        "antiguildupdate": {"enabled": False},
        "antirolecreate": {"enabled": False},
        "antiroledlete": {"enabled": False},
        "antiroleupdate": {"enabled": False},
        "antibotadd": {"enabled": False},
    },
    "whitelist": {
        "users": [],
        "roles": [],
        "bots": [],
    },
    "automod": {
        "antiselfbot": False,
        "antilink": False,
    },
    "verification": {
        "enabled": False,
        "channel_id": None,
        "role_id": None,
        "message_id": None,
    },
    "autorole": None,
    "premium": False,
    "space_users": [],
}


def _load() -> dict:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        default = {"guilds": {}, "warnings": [], "afk": {}, "snipes": {}, "backups": {}, "action_counts": {}, "global_bans": []}
        _save(default)
        return default
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_guild(guild_id: int) -> dict:
    data = _load()
    gid = str(guild_id)
    if gid not in data["guilds"]:
        import copy
        data["guilds"][gid] = copy.deepcopy(DEFAULT_GUILD)
        _save(data)
    guild = data["guilds"][gid]
    import copy
    for key, val in copy.deepcopy(DEFAULT_GUILD).items():
        if key not in guild:
            guild[key] = val
    return guild


def save_guild(guild_id: int, config: dict) -> None:
    data = _load()
    data["guilds"][str(guild_id)] = config
    _save(data)


def get_prefix(guild_id: int) -> str:
    return get_guild(guild_id).get("prefix", "$")


def add_warning(guild_id: int, user_id: int, moderator_id: int, reason: str) -> int:
    data = _load()
    data["warnings"].append({
        "guild_id": str(guild_id),
        "user_id": str(user_id),
        "moderator_id": str(moderator_id),
        "reason": reason,
        "timestamp": int(time.time()),
    })
    _save(data)
    return len(get_warnings(guild_id, user_id))


def get_warnings(guild_id: int, user_id: int) -> list:
    data = _load()
    return [
        w for w in data["warnings"]
        if w["guild_id"] == str(guild_id) and w["user_id"] == str(user_id)
    ]


def set_afk(user_id: int, reason: str) -> None:
    data = _load()
    data["afk"][str(user_id)] = {"reason": reason, "timestamp": int(time.time())}
    _save(data)


def remove_afk(user_id: int) -> None:
    data = _load()
    data["afk"].pop(str(user_id), None)
    _save(data)


def get_afk(user_id: int) -> dict | None:
    data = _load()
    return data["afk"].get(str(user_id))


def set_snipe(channel_id: int, content: str, author_tag: str, author_id: int, attachments: list) -> None:
    data = _load()
    data["snipes"][str(channel_id)] = {
        "content": content,
        "author_tag": author_tag,
        "author_id": str(author_id),
        "attachments": attachments,
        "timestamp": int(time.time()),
    }
    _save(data)


def get_snipe(channel_id: int) -> dict | None:
    data = _load()
    return data["snipes"].get(str(channel_id))


def track_action(guild_id: int, user_id: int, action: str) -> int:
    data = _load()
    gid = str(guild_id)
    uid = str(user_id)
    bucket = str(int(time.time()) // 10)
    key = f"{action}_{bucket}"
    if gid not in data["action_counts"]:
        data["action_counts"][gid] = {}
    if uid not in data["action_counts"][gid]:
        data["action_counts"][gid][uid] = {}
    data["action_counts"][gid][uid][key] = data["action_counts"][gid][uid].get(key, 0) + 1
    _save(data)
    return data["action_counts"][gid][uid][key]


def save_backup(code: str, backup: dict) -> None:
    data = _load()
    data["backups"][code] = backup
    _save(data)


def get_backup(code: str) -> dict | None:
    data = _load()
    return data["backups"].get(code)


def list_backups(guild_id: int) -> list:
    data = _load()
    return [
        {"code": code, **b}
        for code, b in data["backups"].items()
        if b.get("guild_id") == str(guild_id)
    ]


def is_global_banned(user_id: int) -> bool:
    data = _load()
    return str(user_id) in data["global_bans"]


def add_global_ban(user_id: int) -> None:
    data = _load()
    uid = str(user_id)
    if uid not in data["global_bans"]:
        data["global_bans"].append(uid)
    _save(data)


def is_whitelisted(guild_id: int, member) -> bool:
    cfg = get_guild(guild_id)
    wl = cfg.get("whitelist", {})
    if str(member.id) in wl.get("users", []):
        return True
    member_role_ids = [str(r.id) for r in getattr(member, "roles", [])]
    for rid in wl.get("roles", []):
        if rid in member_role_ids:
            return True
    return False


# ──────────────────────────────────────────────────────────────────────────────
# CYBER X — Custom Emoji Config
# ──────────────────────────────────────────────────────────────────────────────
# Palitan ang mga value ng custom emoji mo mula sa iyong Discord server.
# Format: <:emoji_name:emoji_id>  |  Animated: <a:emoji_name:emoji_id>
# Kung wala pang custom emoji, naka-default sa Unicode emojis.
# ──────────────────────────────────────────────────────────────────────────────

# ── Status ────────────────────────────────────────────────────────────────────
E_SUCCESS   = "✅"
E_ERROR     = "❌"
E_WARNING   = "⚠️"

# ── Categories (help menu) ────────────────────────────────────────────────────
E_ANTINUKE  = "🛡️"
E_WHITELIST = "📋"
E_AUTOMOD   = "🤖"
E_MOD       = "🔨"
E_LOGGING   = "📝"
E_VERIFY    = "🔒"
E_PREMIUM   = "💎"
E_UTILITY   = "🔧"
E_OWNER     = "👑"

# ── UI / Buttons ──────────────────────────────────────────────────────────────
E_VERIFY_BTN = "✅"

# ── Misc ──────────────────────────────────────────────────────────────────────
E_STATS     = "📊"
E_CONFIG    = "⚙️"
E_LOCK      = "🔒"
E_UNLOCK    = "🔓"
E_CROWN     = "👑"


async def load_application_emojis(bot: discord.Client) -> int:
    """
    Fetch all application emojis from the Discord API and update
    this module's emoji variables in-place. Called once on on_ready.
    Returns the number of emojis successfully loaded.
    """
    import sys
    module = sys.modules[__name__]
    try:
        if hasattr(bot, "fetch_application_emojis"):
            app_emojis = await bot.fetch_application_emojis()
            emoji_map = {}
            for em in app_emojis:
                prefix = "a" if em.animated else ""
                emoji_map[em.name] = f"<{prefix}:{em.name}:{em.id}>"
        else:
            from discord.http import Route
            data = await bot.http.request(
                Route("GET", "/applications/{application_id}/emojis",
                      application_id=bot.application_id)
            )
            emoji_map = {}
            for em in data.get("items", []):
                prefix = "a" if em.get("animated") else ""
                emoji_map[em["name"]] = f"<{prefix}:{em['name']}:{em['id']}>"

        if not emoji_map:
            print("[CYBER X] No application emojis found — using Unicode defaults.")
            return 0

        _apply_emoji_map(module, emoji_map)
        count = len(emoji_map)
        print(f"[CYBER X] Loaded {count} application emoji(s): {', '.join(emoji_map.keys())}")
        return count

    except Exception as exc:
        print(f"[CYBER X] Could not load application emojis: {exc}")
        print("[CYBER X] Falling back to Unicode emojis.")
        return 0


def _apply_emoji_map(module, emoji_map: dict[str, str]) -> None:
    lower_map = {k.lower(): v for k, v in emoji_map.items()}

    def pick(*keywords: str) -> str | None:
        for kw in keywords:
            kw_l = kw.lower()
            if kw_l in lower_map:
                return lower_map[kw_l]
            for name, fmt in lower_map.items():
                if kw_l in name:
                    return fmt
        return None

    mapping = {
        "E_SUCCESS":    pick("success", "check", "ok", "checkmark"),
        "E_ERROR":      pick("error", "wrong", "no"),
        "E_WARNING":    pick("warning", "warn"),
        "E_ANTINUKE":   pick("antinuke", "shield"),
        "E_WHITELIST":  pick("whitelist"),
        "E_AUTOMOD":    pick("automod", "robot"),
        "E_MOD":        pick("moderator", "mod", "hammer", "moderation"),
        "E_LOGGING":    pick("logging", "log", "notepad"),
        "E_VERIFY":     pick("verification", "verify", "lock"),
        "E_PREMIUM":    pick("premium", "diamond", "gem"),
        "E_UTILITY":    pick("utility", "wrench", "tool"),
        "E_OWNER":      pick("owner", "crown"),
        "E_CROWN":      pick("owner", "crown"),
        "E_STATS":      pick("stats", "chart", "graph"),
        "E_CONFIG":     pick("config", "gear", "setup", "settings"),
        "E_UNLOCK":     pick("unlock", "unlocked"),
        "E_VERIFY_BTN": pick("verification", "verify", "success", "check"),
    }

    for var, val in mapping.items():
        if val:
            setattr(module, var, val)
            print(f"[CYBER X EMOJI] {var} = {val}")
