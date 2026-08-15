import logging
import os
import asyncio
from telegram import Update, ReactionTypeEmoji
from telegram.ext import Application, ContextTypes, MessageHandler, filters
from telegram.error import TelegramError, RetryAfter, Forbidden

# تنظیمات لاگ‌گیری
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TOKEN")

async def handle_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # بررسی دقیق انواع پست‌های کانال (شامل پیام‌های عادی، ادیت‌شده و رسانه‌ها)
    message = update.channel_post or update.edited_channel_post
    if not message:
        return

    emoji_to_send = "😎"
    max_retries = 10

    for attempt in range(1, max_retries + 1):
        try:
            await context.bot.set_message_reaction(
                chat_id=message.chat_id,
                message_id=message.message_id,
                reaction=[ReactionTypeEmoji(emoji_to_send)],
                is_big=False
            )
            logger.info(f"موفقیت: ری‌اکشن {emoji_to_send} روی پیام {message.message_id} در تلاش {attempt} ثبت شد.")
            break

        except Forbidden:
            logger.error("خطا: ربات در کانال دسترسی ادمین یا Manage Reactions ندارد!")
            break

        except RetryAfter as e:
            wait_time = e.retry_after
            logger.warning(f"محدودیت تلگرام. انتظار {wait_time} ثانیه...")
            await asyncio.sleep(wait_time)

        except TelegramError as e:
            logger.error(f"خطا در تلاش {attempt}: {e}")
            if attempt < max_retries:
                # یک مکث کوتاه ۱ ثانیه‌ای برای اینکه سرور تلگرام آماده دریافت درخواست شود
                await asyncio.sleep(1)
            else:
                logger.error("ثبت ری‌اکشن پس از تلاش‌های مکرر ناموفق بود.")

def main() -> None:
    if not TOKEN:
        logger.error("توکن یافت نشد!")
        return

    application = Application.builder().token(TOKEN).buildS() if hasattr(Application.builder(), 'buildS') else Application.builder().token(TOKEN).build()

    # دریافت تمامی آپدیت‌های مربوط به کانال (شامل پست‌های جدید و ویرایش‌شده)
    application.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))

    logger.info("ربات با سیستم ضد باگ جدید روشن شد...")
    application.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()
