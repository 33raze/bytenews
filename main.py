import os
import asyncio
import logging
import hashlib
import json
import traceback
import aiohttp
from datetime import datetime, timedelta
import telegram
from telegram.ext import ApplicationBuilder
import feedparser
import random

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")
if CHANNEL_ID and CHANNEL_ID.startswith('-100'):
    try:
        CHANNEL_ID = int(CHANNEL_ID)
    except ValueError:
        pass

# File to store posted news to avoid duplicates
POSTED_NEWS_FILE = "posted_news.json"

# RSS Feeds for AI and Technology
RSS_FEEDS = {
    'byteNews': 'https://techcrunch.com/category/artificial-intelligence/feed/',
    'The Verge': 'https://www.theverge.com/rss/index.xml',
    'AI News': 'https://www.artificialintelligence-news.com/feed/',
    'Wired AI': 'https://www.wired.com/feed/category/ai/latest/rss',
    'CNBC': 'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114', 
    'marketwatch' : 'https://feeds.content.dowjones.io/public/rss/mw_topstories',
    'investing' : 'https://www.investing.com/rss/news.rss',
    'tv18' : 'https://www.cnbctv18.com/commonfeeds/v1/cne/rss/market.xml'
}

class AINewsBot:
    def __init__(self):
        if not BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is not set")
        self.application = ApplicationBuilder().token(BOT_TOKEN).build()
        self.posted_news = self.load_posted_news()

    def load_posted_news(self):
        """Load previously posted news from file"""
        try:
            if os.path.exists(POSTED_NEWS_FILE):
                with open(POSTED_NEWS_FILE, 'r') as f:
                    return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            logger.info(f"No existing posted news file found or file is invalid. Creating new tracking.")
        return {}

    def save_posted_news(self):
        """Save posted news to file"""
        try:
            with open(POSTED_NEWS_FILE, 'w') as f:
                json.dump(self.posted_news, f, indent=4)
            logger.debug("Successfully saved posted news to file")
        except Exception as e:
            logger.error(f"Error saving posted news: {e}")

    def is_news_posted(self, news_item):
        """Check if news has been posted before by creating a unique hash"""
        try:
            # Use link as unique identifier
            news_hash = hashlib.md5(news_item['link'].encode()).hexdigest()
            return news_hash in self.posted_news
        except Exception as e:
            logger.error(f"Error checking if news is posted: {e}")
            return True

    def mark_as_posted(self, news_item):
        """Mark a news item as posted"""
        try:
            news_hash = hashlib.md5(news_item['link'].encode()).hexdigest()
            self.posted_news[news_hash] = {
                'title': news_item['title'],
                'link': news_item['link'],
                'source': news_item['source'],
                'timestamp': datetime.now().isoformat()
            }
            self.save_posted_news()
        except Exception as e:
            logger.error(f"Error marking news as posted: {e}")

    def clean_old_posts(self, days=30):
        """Remove posts older than specified days"""
        try:
            now = datetime.now()
            to_remove = []
            for news_hash, data in self.posted_news.items():
                if 'timestamp' in data:
                    post_time = datetime.fromisoformat(data['timestamp'])
                    if now - post_time > timedelta(days=days):
                        to_remove.append(news_hash)
                else:
                    to_remove.append(news_hash)

            for news_hash in to_remove:
                del self.posted_news[news_hash]

            if to_remove:
                self.save_posted_news()
                logger.info(f"Cleaned {len(to_remove)} old posts")
        except Exception as e:
            logger.error(f"Error cleaning old posts: {e}")

    async def fetch_rss_news(self):
        """Fetch news from all configured RSS feeds"""
        all_news = []
        for source_name, url in RSS_FEEDS.items():
            try:
                logger.info(f"Fetching news from {source_name}...")
                feed = feedparser.parse(url)
                for entry in feed.entries[:10]:
                    all_news.append({
                        'title': entry.title,
                        'link': entry.link,
                        'source': source_name
                    })
            except Exception as e:
                logger.error(f"Error fetching from {source_name}: {e}")
        return all_news

    async def post_news_to_channel(self, news_item):
        """Post a news item to the Telegram channel"""
        message = f"📢 *{news_item['source']}* 📢\n\n" \
                 f"*{news_item['title']}*\n\n" \
                 f"[Read more]({news_item['link']})"
        try:
            await self.application.bot.send_message(
                chat_id=CHANNEL_ID,
                text=message,
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            logger.info(f"Posted news: {news_item['title']}")
            self.mark_as_posted(news_item)
            return True
        except Exception as e:
            logger.error(f"Error posting to channel: {e}")
            return False

    async def run_once(self):
        """Perform a single check and post cycle"""
        if not CHANNEL_ID:
            logger.error("CHANNEL_ID environment variable is not set!")
            return

        self.clean_old_posts()
        news_items = await self.fetch_rss_news()

        posted_count = 0
        # Process news items (reverse to post oldest first)
        for item in reversed(news_items):
            if not self.is_news_posted(item):
                success = await self.post_news_to_channel(item)
                if success:
                    posted_count += 1
                    await asyncio.sleep(2) # Avoid flooding

                if posted_count >= 10: # Limit per run
                    break

        logger.info(f"Finished run. Posted {posted_count} new items.")

    async def cmd_check_news(self, update, context):
        """Handler for /checknews command"""
        try:
            await update.message.reply_text("Checking for new AI and tech news...")
            await self.run_once()
            await update.message.reply_text("News check completed!")
        except Exception as e:
            logger.error(f"Error handling checknews command: {e}")
            await update.message.reply_text("An error occurred while checking news.")

async def main():
    # Check if the token is set
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN environment variable is not set!")
        return

    # Initialize bot
    bot = AINewsBot()

    # Register command handlers
    bot.application.add_handler(telegram.ext.CommandHandler("checknews", bot.cmd_check_news))

    # Check if we should run in polling mode or one-shot mode
    if os.environ.get("POLLING_MODE") == "true":
        logger.info("Starting bot in polling mode...")
        await bot.application.initialize()
        await bot.application.start()
        await bot.application.updater.start_polling()

        # Run initial check
        await bot.run_once()

        # Keep running
        while True:
            await asyncio.sleep(3600)
            await bot.run_once()
    else:
        logger.info("Starting bot in one-shot mode...")
        await bot.application.initialize()
        await bot.run_once()
        await bot.application.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
