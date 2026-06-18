import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import requests
import uuid
import time

# التوكن الخاص بك
BOT_TOKEN = '8968992137:AAGZx9pgCJ3DoiDBHRT2X276r75otItQABM'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # الـ ID الذي استخرجناه
    MY_PHOTO_ID = "AgACAgQAAxkBAAMFajRx5bkgUCnj8-mF4XxGiWtEbFoAAhsQaxsav6FRgr4hssGf2hIBAAMCAAN5AAM8BA"
    
    caption = (
        "اهلاً بك في بوت الاستعلام عن رصيد Yemen 4G 🚀\n\n"
        "أنا جاهز للاستعلام عن رصيد باقتك فوراً.\n"
        "فقط أرسل لي رقم الهاتف وسأقوم بالرد عليك.\n\n"
        "dev:@l7uzl"
    )
    
    # إرسال الصورة ومعها الترحيب
    await update.message.reply_photo(photo=MY_PHOTO_ID, caption=caption)


async def count_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # تحقق من أنك أنت المطور (استبدل 123456789 بـ ID الخاص بك)
    if update.effective_user.id == 6904264075:
        try:
            with open("users.txt", "r") as f:
                count = len(f.readlines())
            await update.message.reply_text(f"عدد مستخدمي البوت الحالي هو: {count}")
        except FileNotFoundError:
            await update.message.reply_text("لا يوجد مستخدمون بعد.")
    else:
        await update.message.reply_text("هذا الأمر للمطور فقط.")

# لا تنسَ إضافة هذا السطر في دالة main لتعريف الأمر
# app.add_handler(CommandHandler("users", count_users))

async def check_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text
    
    # التحقق من أن المدخل رقم
    if not phone.isdigit():
        await update.message.reply_text("⚠️ يرجى إرسال رقم هاتف صحيح (أرقام فقط).")
        return

    # إظهار رسالة جاري المعالجة
    status_msg = await update.message.reply_text("🔍 جاري الاستعلام...")

    url = 'https://kgowhsapgrolcyuiqwzf.supabase.co/functions/v1/telecom-inquiry'
    headers = {
        'authority': 'kgowhsapgrolcyuiqwzf.supabase.co',
        'apikey': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imtnb3doc2FwZ3JvbGN5dWlxd3pmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjYyNTYxNzgsImV4cCI6MjA4MTgzMjE3OH0.3aHxxmaoWswxhzMAcc1aRas02bNnpxbPtf85JtCNe7I',
        'authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imtnb3doc2FwZ3JvbGN5dWlxd3pmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjYyNTYxNzgsImV4cCI6MjA4MTgzMjE3OH0.3aHxxmaoWswxhzMAcc1aRas02bNnpxbPtf85JtCNe7I',
        'content-type': 'application/json',
        'x-request-timestamp': str(int(time.time() * 1000)),
        'x-request-nonce': str(uuid.uuid4()),
        'x-device-fingerprint': str(uuid.uuid4()).replace('-', ''),
        'user-agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36',
    }
    
    try:
        response = requests.post(url, headers=headers, json={'type': '4g', 'mobile': phone, 'action': 'query'})
        res = response.json()
        
        # تعديل الرسالة السابقة بالنتيجة النهائية
        if res.get('success'):
            data = res.get('data', {})
            reply = (
                "📊 *نتائج الاستعلام - Yemen 4G*\n\n"
                f"📱 *الرقم:* `{phone}`\n"
                f"💾 *الرصيد:* `{data.get('avblnce', 'غير متوفر')}`\n"
                f"💰 *قيمة الباقة:* `{data.get('baga_amount', '0')}` ريال\n"
                f"📅 *تاريخ الانتهاء:* `{data.get('expdate', 'غير متوفر')}`\n"
                "─────────────────────\n"
                "✅ تم جلب البيانات بنجاح."
            )
            await status_msg.edit_text(reply, parse_mode='Markdown')
        else:
            await status_msg.edit_text("❌ لم يتم العثور على بيانات لهذا الرقم أو حدث خطأ في السيرفر.")
            
    except Exception as e:
        await status_msg.edit_text(f"⚠️ حدث خطأ تقني أثناء الاتصال.")
        logging.error(e)

if __name__ == '__main__':
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), check_balance))
    app.add_handler(CommandHandler("users", count_users))
    print("البوت يعمل الآن ومستعد للاستعلام...")
    app.run_polling()
