# AI & Tech News Bot

AI & Tech News Bot is a Telegram bot that fetches and posts the latest artificial intelligence and technology news from RSS feeds like TechCrunch, The Verge, and Wired. The bot is automated using GitHub Actions to provide hourly updates.

## Features

- Fetches latest AI and Technology news via RSS.
- Sources include TechCrunch, The Verge, Wired, and AI News.
- Posts news updates to a designated Telegram channel.
- Avoids duplicate news posts by tracking already posted articles in `posted_news.json`.
- **Fully Automated**: Runs every hour using GitHub Actions (no server required).
- **Auto-Update**: Automatically commits new articles to the repository for persistence.

## Requirements

- Python 3.8+
- Telegram Bot API token
- A Telegram channel to post news updates

## GitHub Actions Deployment (Recommended)

To run this bot for free 24/7 without keeping your PC on:

1. **Fork this repository** (if you haven't already).
2. Go to your repository's **Settings** > **Secrets and variables** > **Actions**.
3. Add the following **New repository secrets**:
   - `BOT_TOKEN`: Your Telegram bot's API token from [@BotFather](https://t.me/botfather).
   - `CHANNEL_ID`: The Telegram channel ID (e.g., `-100...`).
4. Enable GitHub Actions in the **Actions** tab of your repository.
5. **Grant Write Permissions**:
   - Go to **Settings** > **Actions** > **General**.
   - Scroll down to **Workflow permissions**.
   - Select **Read and write permissions** and click **Save**.
6. The bot will now run every hour automatically.

## Local Installation

1. Clone the repository:
   ```sh
   git clone https://github.com/thisisryem/Crypto-News-Bot.git
   cd Crypto-News-Bot
   ```

2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```sh
   export BOT_TOKEN='your-telegram-bot-token'
   export CHANNEL_ID='your-channel-id'
   ```

4. Run the bot:
   ```sh
   python main.py
   ```

## Configuration

- `BOT_TOKEN`: Your Telegram bot's API token (required).
- `CHANNEL_ID`: The Telegram channel where news will be posted (required).

## License

This project is licensed under the [GNU GENERAL PUBLIC LICENSE](https://github.com/thisisryem/Crypto-News-Bot/blob/main/LICENSE).

## Author

- [Jabir Ahmad Ryem](https://github.com/thisisryem)
- [Instagram](https://instagram.com/thisisryem)
- [Follow me in Github](https://github.com/thisisryem)

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)
