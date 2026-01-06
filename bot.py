import os
import asyncio
import yt_dlp
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- ማዋቀሪያ (CONFIG) ---
TOKEN = "8350294049:AAGpDTRawp6Rba06YO6JwfsMy8WRcUwjwa0"
CHANNEL_USERNAME = "@melakushow" 

# ሎጊንግ - ስህተቶች ካሉ ለማየት ይረዳል
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"ሰላም {user_name}! እንኳን ወደ Siidonadown_bot በደህና መጡ።\n\n"
        "የቪዲዮ ሊንክ (TikTok, Instagram, YouTube ወይም Facebook) ይላኩልኝ።\n"
        "ያለ ምንም Watermark እና በከፍተኛ ጥራት አዘጋጅቼ እልክልዎታለሁ።"
    )

async def check_membership(user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ['left', 'kicked', 'restricted']:
            return False
        return True
    except Exception as e:
        logging.error(f"Membership check error: {e}")
        return True # ቦቱ አድሚን ካልሆነ እንዲያልፍ

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    url = update.message.text

    # 1. የሊንክ ትክክለኛነት ማረጋገጫ
    if not url.startswith(("http://", "https://")):
        return

    # 2. Force Join ማረጋገጫ
    is_member = await check_membership(user_id, context)
    if not is_member:
        keyboard = [[InlineKeyboardButton("Join Channel 📢", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"ይህንን ቦት ለመጠቀም እባክዎ መጀመሪያ የኛን ቻናል ይቀላቀሉ: {CHANNEL_USERNAME}",
            reply_markup=reply_markup
        )
        return

    status_msg = await update.message.reply_text("ቪዲዮው በመፈለግ ላይ ነው... ⏳")

    # 3. yt-dlp ማዋቀሪያ (ከፍተኛ ጥራትና Watermark ለማጥፋት)
    file_name = f"video_{user_id}.mp4"
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': file_name,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }

    try:
        # ቪዲዮውን ማውረድ
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            await asyncio.to_thread(ydl.download, [url])
        
        await status_msg.edit_text("ቪዲዮው ተገኝቷል! ወደ ቴሌግራም በመጫን ላይ... 🚀")
        
        # ቪዲዮውን ለተጠቃሚው መላክ
        with open(file_name, 'rb') as video:
            await context.bot.send_video(
                chat_id=update.effective_chat.id, 
                video=video, 
                caption="✅ በ Siidonadown_bot ወረደ\n\n🔗 @melakushow",
                supports_streaming=True
            )
        
        # 4. RAM እና Storage ለማጽዳት ፋይሉን ማጥፋት
        if os.path.exists(file_name):
            os.remove(file_name)
        await status_msg.delete()

    except Exception as e:
        logging.error(f"Download error: {e}")
        await status_msg.edit_text("ይቅርታ፣ ቪዲዮውን ማውረድ አልተቻለም። ሊንኩ ትክክል መሆኑን ወይም ቪዲዮው የግል (Private) አለመሆኑን ያረጋግጡ።")
        if os.path.exists(file_name):
            os.remove(file_name)

def main():
    # ቦቱን ማስነሳት
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    
    print("Siidonadown_bot ስራ ጀምሯል...")
    application.run_polling()

if __name__ == '__main__':
    main()
