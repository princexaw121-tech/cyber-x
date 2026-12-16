# CYBER X Discord Bot

Ready-to-host Discord moderation bot built with Python and `discord.py`.

## Included features

- Anti-nuke protection
- Automod and anti-link
- Moderation commands
- Logging events
- Verification button
- Whitelist management
- AFK and utility commands
- Server backups
- Premium/owner commands

## Required environment variables

Create a `.env` file from `.env.example`:

```env
TOKEN=your_discord_bot_token
BOT_OWNER_ID=your_numeric_discord_user_id
```

Never upload `.env` or share the bot token.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

On Windows:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The bot creates `data/data.json` automatically on first run.

## Hosting settings

- **Start command:** `python main.py`
- **Worker command:** `worker: python main.py` when the host uses a `Procfile`
- **Python:** 3.13 or newer
- **Environment variables:** `TOKEN`, `BOT_OWNER_ID`

The included `.replit` file is ready for a Replit worker. For other hosts, upload this folder or the ZIP and set the start command to `python main.py`.

## Discord Developer Portal

Enable these privileged intents under **Bot**:

- Message Content Intent
- Server Members Intent
- Presence Intent

Invite the bot with the permissions required by the features you plan to use, especially Manage Messages, Manage Roles, Manage Channels, Ban Members, Kick Members, View Audit Log, and Send Messages.

## First commands after joining a server

The default prefix is `$`.

```text
$setup
$config
$help
```

Configure log channels and protection modules using the commands shown by `$setup`.