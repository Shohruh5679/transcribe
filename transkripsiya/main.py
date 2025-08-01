import os
import whisper
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from pydub import AudioSegment
from datetime import datetime

# Modelni yuklaymiz
model = whisper.load_model("base")  # yoki tiny, small, medium

# Telegram Bot Token
TOKEN = "8282703194:AAFrkhhXZbgrvG5lDYOP-E7dA41CgVmpYGI"

# Faylni .txtga saqlovchi funksiya
def save_to_txt(text, user_id):
    filename = f"transcript_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
    return filename

# Audio faylni qayta ishlovchi funksiya
async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await update.message.audio.get_file() if update.message.audio else await update.message.voice.get_file()
    input_path = f"audio_{update.message.from_user.id}.mp3"
    await file.download_to_drive(input_path)

    # Whisper uchun format
    sound = AudioSegment.from_file(input_path)
    sound.export("converted.mp3", format="mp3")

    # Transkripsiya va til aniqlash
    result = model.transcribe("converted.mp3")
    text = result["text"]
    lang = result["language"]

    # Natijani .txt faylga yozamiz
    filename = save_to_txt(text, update.message.from_user.id)

    # Foydalanuvchiga javob
    await update.message.reply_text(f"🔤 Aniqlangan til: {lang}\n📝 Transkripsiya quyida:")
    await update.message.reply_text(text)

    # .txt faylni yuboramiz
    await update.message.reply_document(document=open(filename, "rb"))

    # Ortiqcha fayllarni o‘chirish
    os.remove(input_path)
    os.remove("converted.mp3")
    os.remove(filename)

# Botni ishga tushirish
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, handle_audio))

print("🤖 Bot ishlayapti...")
app.run_polling()



