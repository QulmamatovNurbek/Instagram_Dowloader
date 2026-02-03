import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
import yt_dlp

# ---------------- CONFIGURATION ----------------
# Tokenni shu yerga qo'yasiz yoki Environment variable'dan olasiz
BOT_TOKEN = "8404247529:AAGUR1esK3rG-lUtgJbQJoHoKLYF88n_JqY"

# Loggingni yoqish (xatolarni ko'rish uchun)
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher obyektlarini yaratish
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ---------------- YORDAMCHI FUNKSIYA ----------------
def download_content(url: str):
    """
    Instagram linkidan videoni yuklab olish funksiyasi (yt-dlp orqali).
    Fayl nomini qaytaradi.
    """
    ydl_opts = {
        'format': 'best',
        'outtmpl': 'downloads/%(id)s.%(ext)s', # Fayllar 'downloads' papkasiga tushadi
        'quiet': True,
        'no_warnings': True,
    }
    
    # Downloads papkasi bo'lmasa yaratamiz
    if not os.path.exists('downloads'):
        os.makedirs('downloads')

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            return filename, info.get('title', 'Instagram Video')
    except Exception as e:
        print(f"Xatolik: {e}")
        return None, None

# ---------------- HANDLERS (TUTQICHLAR) ----------------

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Salom! Men Instagram Downloader botman.\n\n"
        "Menga Instagram Reels yoki Post havolasini yuboring, "
        "men uni sizga yuklab beraman."
    )

@dp.message(F.text.contains("instagram.com"))
async def instagram_handler(message: types.Message):
    url = message.text
    status_msg = await message.answer("⏳ Yuklanmoqda... Iltimos kuting.")

    # Videoni serverga yuklab olish (sinxron funksiyani thread'da ishlatish tavsiya etiladi, lekin oddiylik uchun shunday qoldirdik)
    try:
        loop = asyncio.get_event_loop()
        # Bloklanib qolmasligi uchun alohida thread'da bajaramiz
        filename, caption = await loop.run_in_executor(None, download_content, url)

        if filename and os.path.exists(filename):
            # Telegramga yuklash
            video_file = FSInputFile(filename)
            
            # Fayl turiga qarab yuborish (Video yoki Rasm)
            if filename.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                await message.answer_photo(photo=video_file, caption="📸 @SizningBotUsernamengiz orqali yuklandi")
            else:
                await message.answer_video(video=video_file, caption="📹 @SizningBotUsernamengiz orqali yuklandi")
            
            # Xabarni o'chirish va faylni serverdan tozalash
            await status_msg.delete()
            os.remove(filename)
        else:
            await status_msg.edit_text("❌ Kechirasiz, bu videoni yuklab bo'lmadi.\nBu yopiq profil (private) yoki havola noto'g'ri bo'lishi mumkin.")
    
    except Exception as e:
        await status_msg.edit_text(f"❌ Tizim xatosi yuz berdi: {e}")
        # Agar fayl qolib ketgan bo'lsa o'chiramiz
        if filename and os.path.exists(filename):
            os.remove(filename)

# Boshqa matnlar uchun
@dp.message()
async def echo_handler(message: types.Message):
    await message.answer("Iltimos, faqat Instagram havolasini yuboring!")

# ---------------- MAIN ----------------
async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")