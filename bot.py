import os
from io import BytesIO
from PIL import Image
import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# =================================================================
# 1. MASUKKAN KUNCI ANDA DI SINI
# =================================================================
TELEGRAM_TOKEN = "7985567370:AAEyNm-HcRswNM2ytEHHipmzHo-gg9u41tw"
GEMINI_API_KEY = "AIzaSyD8Zib42JlwTpXJZNqCdRpcAscyWNyliHg"

# =================================================================
# 2. KONFIGURASI GEMINI AI
# =================================================================
genai.configure(api_key=GEMINI_API_KEY)
# Model versi lama
model = genai.GenerativeModel('gemini-1.5-flash') 
# atau 'gemini-2.5-flash'

# =================================================================
# 3. FUNGSI UNTUK MERESPON PERINTAH /start
# =================================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "Halo! 👋 Saya bot AI Image-to-Text.\n\n"
        "Silakan kirimkan sebuah gambar/foto, dan saya akan "
        "menceritakan secara detail apa yang ada di dalamnya!"
    )
    await update.message.reply_text(pesan)

# =================================================================
# 4. FUNGSI UTAMA UNTUK MEMPROSES GAMBAR
# =================================================================
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Kirim pesan status agar user tahu bot tidak nge-lag
    status_msg = await update.message.reply_text("Menganalisis gambar... ⏳")

    try:
        # Telegram mengirim beberapa ukuran gambar, index [-1] mengambil resolusi tertinggi
        photo_file = await update.message.photo[-1].get_file()

        # Unduh gambar ke dalam RAM (BytesIO) agar tidak perlu menyimpan file fisik ke harddisk
        memory_file = BytesIO()
        await photo_file.download_to_memory(out=memory_file)
        memory_file.seek(0) # Kembalikan kursor pembacaan file ke titik awal

        # Konversi data mentah menjadi format gambar yang dikenali AI menggunakan Pillow (PIL)
        img = Image.open(memory_file)

        # Siapkan perintah (prompt) untuk Gemini
        prompt_teks = "Tolong deskripsikan gambar ini dengan sangat detail menggunakan bahasa Indonesia yang baik."

        # Kirim gambar dan prompt ke server Google Gemini
        response = model.generate_content([prompt_teks, img])

        # Ubah pesan "Menganalisis gambar..." menjadi hasil deskripsi dari Gemini
        await status_msg.edit_text(response.text)

    except Exception as e:
        # Jika terjadi error (misal gambar corrupt atau API down), beri tahu user
        print(f"Error: {e}")
        await status_msg.edit_text("Maaf, terjadi kesalahan teknis saat memproses gambar ini.")

# =================================================================
# 5. MENJALANKAN BOT
# =================================================================
def main():
    print("Bot sedang menyala... Tekan Ctrl+C untuk mematikan.")
    
    # Membangun aplikasi bot
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Mendaftarkan fungsi-fungsi di atas ke dalam bot
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    # Perintah ini membuat bot terus mendengarkan pesan baru
    app.run_polling()

if __name__ == '__main__':
    main()