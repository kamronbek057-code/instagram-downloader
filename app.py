
import os
import re
import asyncio
import tempfile
from pathlib import Path

import yt_dlp
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

INSTAGRAM_PATTERN = re.compile(
    r"https?://(?:www\.)?instagram\.com/\S+",
    re.IGNORECASE
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! 👋\n\n"
        "Instagram video linkini yuboring.\n"
        "Men videoni yuklab beraman! 🎬"
    )


def download_instagram(url, folder):
    output = str(Path(folder) / "video.%(ext)s")

    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": output,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 2,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)

    return filename


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.message
    url = message.text.strip()

    if not INSTAGRAM_PATTERN.search(url):
        await message.reply_text(
            "❌ Iltimos, Instagram video linkini yuboring."
        )
        return

    status = await message.reply_text(
        "⏳ Video yuklanmoqda, biroz kuting..."
    )

    try:
        with tempfile.TemporaryDirectory() as folder:
            filename = await asyncio.to_thread(
                download_instagram, url, folder
            )

            if not os.path.exists(filename):
                raise Exception("Video fayli topilmadi.")

            size = os.path.getsize(filename)

            if size > 49 * 1024 * 1024:
                await status.edit_text(
                    "❌ Video hajmi juda katta. "
                    "Telegram orqali yuborish cheklovidan oshdi."
                )
                return

            await status.edit_text("📤 Video Telegramga yuborilmoqda...")

            with open(filename, "rb") as video:
                await message.reply_video(
                    video=video,
                    caption="✅ Video tayyor!"
                )

            await status.delete()

    except Exception as error:
        print("Download error:", error)
        await status.edit_text(
            "❌ Videoni yuklab bo‘lmadi.\n\n"
            "Linkni tekshiring yoki boshqa video yuboring."
        )


async def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("Instagram Downloader Bot is running...")

    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
