import os
import asyncio
import yt_dlp

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = "8931127680:AAGnUuPFTT56RV7K-eq-VYiM8zOyY8Jo8iY"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Отправь ссылку на видео из TikTok или Instagram."
    )


async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    url = update.message.text.strip()

    if "tiktok.com" not in url and "instagram.com" not in url:
        await update.message.reply_text(
            "❌ Отправь ссылку на TikTok или Instagram."
        )
        return

    status = await update.message.reply_text("⏳ Скачиваю видео...")

    filename = None

    ydl_opts = {
        "format": "mp4/best",
        "outtmpl": "%(id)s.%(ext)s",
        "quiet": True,
        "noplaylist": True,
    }

    try:
        loop = asyncio.get_running_loop()

        def download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return ydl.prepare_filename(info)

        filename = await loop.run_in_executor(None, download)

        if not os.path.exists(filename):
            raise Exception("Файл не найден после скачивания.")

        await status.delete()

        with open(filename, "rb") as video:
            await update.message.reply_video(
                video=video,
                caption="✅ Готово!"
            )

    except Exception as e:
        await status.delete()
        await update.message.reply_text(f"❌ Ошибка:\n{e}")

    finally:
        if filename and os.path.exists(filename):
            os.remove(filename)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, download_video)
    )

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()