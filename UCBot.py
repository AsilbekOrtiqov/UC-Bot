ADMIN_CARD_NUMBER = ""  # Adminning karta raqami
ADMIN_CARD_NAME = ""

import logging
import re
import json
import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, ContextTypes, filters

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============ SOZLAMALAR ============
BOT_TOKEN = "8733578090:AAGdIP4Xb-3iSIaokKPd0LsmEZtQ5-IfRvE"
ADMIN_ID = 8568168020

# ADMIN KARTA MA'LUMOTLARI - O'ZGARTIRING!
ADMIN_CARD_NUMBER = "9860 1701 0592 2695"  # Adminning karta raqami
ADMIN_CARD_NAME = "Ortiqboyev Mironshoh"       # Karta egasining ismi (to'liq ism)
ADMIN_USERNAME = "@islomiy_0111"          # Admin Telegram username ( @ belgisiz )
ADMIN_PHONE = "+998930424154"            # Admin telefon raqami

# UC narxlari (so'm)
UC_PRICES = {
    60: 12000,
    120: 24000,
    180: 36000,
    240: 48000,
    325: 59000,
    385: 70000,
    660: 115000,
    720: 126000,
    985: 175000,
    1015: 183000,
    1320: 230000,
    1800: 295000,
    2125: 355000,
    2460: 410000,
    3850: 570000,
    4175: 629000,
    5650: 865000,
    8100: 1140000,
    9900: 1435000,
    10020: 1459000,
    11950: 1710000,
    12010: 1725000,
    14010: 2065000,
    16200: 2280000,
    20050: 2850000
}

TURNIR_PRICE = 100000 

# Ma'lumotlar bazasi (JSON fayl)
DATA_FILE = "bot_data.json"

# Conversation holatlari - TURNIR_CARD qo'shildi!
(MAIN_MENU, UC_AMOUNT, UC_PUBG_ID, UC_PHONE, UC_PAYMENT, 
 TURNIR_SARDOR_NICK, TURNIR_SARDOR_ID, TURNIR_MEMBER1_NICK, TURNIR_MEMBER1_ID,
 TURNIR_MEMBER2_NICK, TURNIR_MEMBER2_ID, TURNIR_MEMBER3_NICK, TURNIR_MEMBER3_ID,
 TURNIR_PHONE, TURNIR_CARD, TURNIR_PAYMENT, ADMIN_PANEL, ADMIN_UC_CONFIRM, ADMIN_TURNIR_CONFIRM,
 BROADCAST_MESSAGE) = range(20)

# ============ MA'LUMOTLAR BAZASI ============
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"orders": [], "turnirs": [], "stats": {"total_uc": 0, "total_turnir": 0}, "users": []}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_all_users():
    """Barcha foydalanuvchilar ro'yxatini olish"""
    data = load_data()
    users = set()
    for order in data.get("orders", []):
        users.add(order.get("user_id"))
    for turnir in data.get("turnirs", []):
        users.add(turnir.get("user_id"))
    return list(users)

# ============ ASOSIY MENYU ============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Foydalanuvchini saqlash
    data = load_data()
    if "users" not in data:
        data["users"] = []
    
    user_exists = any(u.get("user_id") == user.id for u in data["users"])
    if not user_exists:
        data["users"].append({
            "user_id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "joined_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        save_data(data)
    
    keyboard = [
        ["💎 UC Sotib olish", "🏆 Turnir Registratsiya"],
        ["📊 Statistika", "📞 Admin bilan aloqa"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        f"👋 Salom, {user.first_name}!\n\n"
        f"🔥 <b>OFFICIAL PUBG MOBILE UC BOT</b>\n\n"
        f"Quyidagi xizmatlardan foydalanishingiz mumkin:",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )
    return MAIN_MENU

# ============ UC SOTIB OLISH ============
async def uc_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for uc, price in UC_PRICES.items():
        keyboard.append([InlineKeyboardButton(f"💎 {uc} UC - {price:,} so'm", callback_data=f"uc_{uc}")])
    
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "💎 <b>UC NARXLARI (Official Midasbuy)</b>\n\n"
        "Kerakli UC miqdorini tanlang:",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )
    return UC_AMOUNT

async def uc_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "back_main":
        await query.message.delete()
        return await start(update, context)
    
    uc_amount = int(query.data.split("_")[1])
    context.user_data['uc_amount'] = uc_amount
    context.user_data['uc_price'] = UC_PRICES[uc_amount]
    
    await query.message.edit_text(
        f"💎 <b>{uc_amount} UC</b> tanlandi!\n"
        f"💰 Narxi: {UC_PRICES[uc_amount]:,} so'm\n\n"
        f"🎮 <b>PUBG ID'ingizni yuboring:</b>\n"
        f"(8-12 ta raqam, masalan: 5123456789)",
        parse_mode='HTML'
    )
    return UC_PUBG_ID

async def uc_pubg_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pubg_id = update.message.text.strip()
    
    if not re.match(r'^\d{8,12}$', pubg_id):
        await update.message.reply_text(
            "❌ <b>Noto'g'ri PUBG ID!</b>\n\n"
            "PUBG ID 8-12 ta raqamdan iborat bo'lishi kerak.\n"
            "Masalan: 5123456789\n\n"
            "Qayta yuboring:",
            parse_mode='HTML'
        )
        return UC_PUBG_ID
    
    context.user_data['pubg_id'] = pubg_id
    
    await update.message.reply_text(
        "✅ PUBG ID qabul qilindi!\n\n"
        "📱 <b>Telefon raqamingizni yuboring:</b>\n"
        "Format: +998901234567",
        parse_mode='HTML'
    )
    return UC_PHONE

async def uc_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    
    if not re.match(r'^\+998\d{9}$', phone):
        await update.message.reply_text(
            "❌ <b>Noto'g'ri telefon raqam!</b>\n\n"
            "Format: +998901234567\n\n"
            "Qayta yuboring:",
            parse_mode='HTML'
        )
        return UC_PHONE
    
    context.user_data['phone'] = phone
    
    # Karta ma'lumotlarini ko'rsatish
    uc_amount = context.user_data['uc_amount']
    uc_price = context.user_data['uc_price']

    card_info = (
        f"💳 <b>TO'LOV UCHUN KARTA MA'LUMOTLARI:</b>\n\n"
        f"💳 <b>KARTA RAQAMI:</b>\n"
        f"<code>{ADMIN_CARD_NUMBER}</code>\n\n"
        f"👤 <b>KARTA EGASI:</b> {ADMIN_CARD_NAME}\n\n"
        f"💰 <b>TO'LOV SUMMASI:</b> {uc_price:,} so'm\n"
        f"💎 <b>UC MIQDORI:</b> {uc_amount} UC\n\n"
        f"⚠️ <b>To'lov qilganingizdan so'ng, to'lov chekini rasm sifatida yuboring!</b>"
    )

    await update.message.reply_text(card_info, parse_mode='HTML')

    await update.message.reply_text(
        "📸 <b>TO'LOV CHEKINGIZNI RASM SIFATIDA YUBORING!</b>\n\n"
        "⚠️ <b>DIQQAT:</b> Faqat rasm qabul qilinadi!\n"
        "Matn yuborilsa, bekor qilinadi!",
        parse_mode='HTML'
    )
    return UC_PAYMENT

async def uc_payment_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Rasm saqlash
    photo = update.message.photo[-1]
    file = await photo.get_file()
    
    payment_file = f"payment_{update.effective_user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    await file.download_to_drive(payment_file)
    
    context.user_data['payment_file'] = payment_file
    
    # Ma'lumotlarni yig'ish
    order_data = {
        "order_id": f"UC_{datetime.now().strftime('%Y%m%d%H%M%S')}_{update.effective_user.id}",
        "user_id": update.effective_user.id,
        "username": update.effective_user.username,
        "first_name": update.effective_user.first_name,
        "uc_amount": context.user_data['uc_amount'],
        "price": context.user_data['uc_price'],
        "pubg_id": context.user_data['pubg_id'],
        "phone": context.user_data['phone'],
        "payment_file": payment_file,
        "status": "pending",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Ma'lumotlar bazasiga saqlash
    data = load_data()
    data["orders"].append(order_data)
    save_data(data)
    
    # Foydalanuvchiga xabar
    await update.message.reply_text(
        "⏳ <b>Buyurtma qabul qilindi!</b>\n\n"
        f"🆔 Buyurtma ID: <code>{order_data['order_id']}</code>\n"
        f"💎 UC: {context.user_data['uc_amount']}\n"
        f"💰 Summa: {context.user_data['uc_price']:,} so'm\n"
        f"🎮 PUBG ID: {context.user_data['pubg_id']}\n"
        f"📱 Telefon: {context.user_data['phone']}\n\n"
        "⏰ <b>Admin tasdiqlashini kuting...</b>\n"
        "Tasdiqlangandan keyin UC hisobingizga tushadi!",
        parse_mode='HTML'
    )
    
    # Adminga xabar yuborish
    keyboard = [
        [InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"confirm_uc_{order_data['order_id']}")],
        [InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_uc_{order_data['order_id']}")],
        [InlineKeyboardButton("📊 Batafsil", callback_data=f"detail_uc_{order_data['order_id']}")]
    ]
    admin_markup = InlineKeyboardMarkup(keyboard)
    
    username = update.effective_user.username or "yo'q"
    
    # Admin xabar matnini yaratish
    admin_text = (
        f"🆕 <b>YANGI UC BUYURTMA!</b>\n\n"
        f"👤 Foydalanuvchi: {update.effective_user.first_name}\n"
        f"🔗 Username: @{username}\n"
        f"🆔 ID: <code>{update.effective_user.id}</code>\n\n"
        f"💎 UC: {context.user_data['uc_amount']}\n"
        f"💰 Summa: {context.user_data['uc_price']:,} so'm\n"
        f"🎮 PUBG ID: <code>{context.user_data['pubg_id']}</code>\n"
        f"📱 Telefon: {context.user_data['phone']}\n"
        f"🕐 Vaqt: {order_data['date']}"
    )
    
    # Faqat BIR marta xabar yuborish
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=admin_text,
        parse_mode='HTML',
        reply_markup=admin_markup
    )
    
    # Adminga rasm yuborish
    with open(payment_file, 'rb') as f:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=f,
            caption="💳 <b>To'lov cheki</b>",
            parse_mode='HTML'
        )
    
    # UserData tozalash
    context.user_data.clear()
    
    return ConversationHandler.END

async def uc_payment_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ <b>XATOLIK!</b>\n\n"
        "⚠️ Faqat <b>RASM</b> qabul qilinadi!\n"
        "To'lov chekingizni rasm sifatida yuboring.\n\n"
        "🔄 Qayta urinib ko'ring:",
        parse_mode='HTML'
    )
    return UC_PAYMENT

# ============ TURNIR REGISTRATSIYA ============
async def turnir_register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏆 <b>SQUAD TURNIR REGISTRATSIYA</b>\n\n"
        f"💰 Qatnashish narxi: {TURNIR_PRICE:,} so'm (4 kishi)\n\n"
        "📋 <b>Registratsiya bosqichlari:</b>\n"
        "1️⃣ Sardor (Team Leader) ma'lumotlari\n"
        "2️⃣ 3 nafar azo ma'lumotlari\n"
        "3️⃣ Aloqa uchun telefon raqam\n"
        "4️⃣ To'lov cheki (rasm)\n\n"
        "🚀 <b>Boshlaymiz!</b>\n\n"
        "👤 <b>Sardor nickname:</b>",
        parse_mode='HTML',
        reply_markup=ReplyKeyboardRemove()
    )
    return TURNIR_SARDOR_NICK

async def turnir_sardor_nick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['sardor_nick'] = update.message.text.strip()
    await update.message.reply_text(
        "✅ Qabul qilindi!\n\n"
        "🎮 <b>Sardor PUBG ID:</b>\n"
        "(8-12 ta raqam)",
        parse_mode='HTML'
    )
    return TURNIR_SARDOR_ID

async def turnir_sardor_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pubg_id = update.message.text.strip()
    
    if not re.match(r'^\d{8,12}$', pubg_id):
        await update.message.reply_text(
            "❌ Noto'g'ri PUBG ID! Qayta yuboring:"
        )
        return TURNIR_SARDOR_ID
    
    context.user_data['sardor_id'] = pubg_id
    await update.message.reply_text(
        "✅ Qabul qilindi!\n\n"
        "👤 <b>1-azo nickname:</b>",
        parse_mode='HTML'
    )
    return TURNIR_MEMBER1_NICK

async def turnir_member1_nick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['member1_nick'] = update.message.text.strip()
    await update.message.reply_text(
        "🎮 <b>1-azo PUBG ID:</b>"
    )
    return TURNIR_MEMBER1_ID

async def turnir_member1_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pubg_id = update.message.text.strip()
    if not re.match(r'^\d{8,12}$', pubg_id):
        await update.message.reply_text("❌ Noto'g'ri PUBG ID! Qayta:")
        return TURNIR_MEMBER1_ID
    context.user_data['member1_id'] = pubg_id
    await update.message.reply_text("👤 <b>2-azo nickname:</b>", parse_mode='HTML')
    return TURNIR_MEMBER2_NICK

async def turnir_member2_nick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['member2_nick'] = update.message.text.strip()
    await update.message.reply_text("🎮 <b>2-azo PUBG ID:</b>")
    return TURNIR_MEMBER2_ID

async def turnir_member2_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pubg_id = update.message.text.strip()
    if not re.match(r'^\d{8,12}$', pubg_id):
        await update.message.reply_text("❌ Noto'g'ri PUBG ID! Qayta:")
        return TURNIR_MEMBER2_ID
    context.user_data['member2_id'] = pubg_id
    await update.message.reply_text("👤 <b>3-azo nickname:</b>", parse_mode='HTML')
    return TURNIR_MEMBER3_NICK

async def turnir_member3_nick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['member3_nick'] = update.message.text.strip()
    await update.message.reply_text("🎮 <b>3-azo PUBG ID:</b>")
    return TURNIR_MEMBER3_ID

async def turnir_member3_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pubg_id = update.message.text.strip()
    if not re.match(r'^\d{8,12}$', pubg_id):
        await update.message.reply_text("❌ Noto'g'ri PUBG ID! Qayta:")
        return TURNIR_MEMBER3_ID
    context.user_data['member3_id'] = pubg_id
    await update.message.reply_text(
        "✅ Jamoa to'ldi!\n\n"
        "📱 <b>Aloqa uchun telefon raqam:</b>\n"
        "Format: +998901234567",
        parse_mode='HTML'
    )
    return TURNIR_PHONE

async def turnir_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    if not re.match(r'^\+998\d{9}$', phone):
        await update.message.reply_text("❌ Noto'g'ri format! Qayta (+998...):")
        return TURNIR_PHONE
    
    context.user_data['turnir_phone'] = phone
    
    # Jamoa ma'lumotlarini ko'rsatish
    team_info = (
        f"📋 <b>JAMOA MA'LUMOTLARI:</b>\n\n"
        f"👑 <b>Sardor:</b> {context.user_data['sardor_nick']}\n"
        f"🆔 <b>PUBG ID:</b> {context.user_data['sardor_id']}\n\n"
        f"👤 <b>1-azo:</b> {context.user_data['member1_nick']}\n"
        f"🆔 <b>PUBG ID:</b> {context.user_data['member1_id']}\n\n"
        f"👤 <b>2-azo:</b> {context.user_data['member2_nick']}\n"
        f"🆔 <b>PUBG ID:</b> {context.user_data['member2_id']}\n\n"
        f"👤 <b>3-azo:</b> {context.user_data['member3_nick']}\n"
        f"🆔 <b>PUBG ID:</b> {context.user_data['member3_id']}\n\n"
        f"📱 <b>Telefon:</b> {phone}\n\n"
        f"💰 <b>To'lov:</b> {TURNIR_PRICE:,} so'm\n\n"
        f"⬇️ <b>TO'LOV UCHUN KARTA MA'LUMOTLARI:</b>"
    )
    
    await update.message.reply_text(team_info, parse_mode='HTML')
    
    # Karta ma'lumotlarini alohida xabar sifatida yuborish
    card_info = (
        f"💳 <b>KARTA RAQAMI:</b>\n"
        f"<code>{ADMIN_CARD_NUMBER}</code>\n\n"
        f"👤 <b>KARTA EGASI:</b> {ADMIN_CARD_NAME}\n\n"
        f"💰 <b>TO'LOV SUMMASI:</b> {TURNIR_PRICE:,} so'm\n\n"
        f"⚠️ <b>To'lov qilganingizdan so'ng, quyidagi tugmani bosing:</b>"
    )
    
    keyboard = [[InlineKeyboardButton("✅ TO'LOV QILDIM", callback_data="payment_done")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        card_info, 
        parse_mode='HTML',
        reply_markup=reply_markup
    )
    
    return TURNIR_CARD

async def turnir_card_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "payment_done":
        await query.message.edit_text(
            "✅ <b>Ajoyib!</b>\n\n"
            "📸 <b>ENDI TO'LOV CHEKINGIZNI RASM SIFATIDA YUBORING!</b>\n\n"
            "⚠️ <b>DIQQAT:</b> Faqat rasm qabul qilinadi!\n"
            "Matn yuborilsa, bekor qilinadi!",
            parse_mode='HTML'
        )
        return TURNIR_PAYMENT

async def turnir_payment_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    file = await photo.get_file()
    
    payment_file = f"turnir_{update.effective_user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    await file.download_to_drive(payment_file)
    
    # Turnir ma'lumotlarini saqlash
    turnir_data = {
        "turnir_id": f"TR_{datetime.now().strftime('%Y%m%d%H%M%S')}_{update.effective_user.id}",
        "user_id": update.effective_user.id,
        "username": update.effective_user.username,
        "first_name": update.effective_user.first_name,
        "sardor": {
            "nick": context.user_data['sardor_nick'],
            "pubg_id": context.user_data['sardor_id']
        },
        "members": [
            {"nick": context.user_data['member1_nick'], "pubg_id": context.user_data['member1_id']},
            {"nick": context.user_data['member2_nick'], "pubg_id": context.user_data['member2_id']},
            {"nick": context.user_data['member3_nick'], "pubg_id": context.user_data['member3_id']}
        ],
        "phone": context.user_data['turnir_phone'],
        "payment_file": payment_file,
        "status": "pending",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    data = load_data()
    data["turnirs"].append(turnir_data)
    save_data(data)
    
    # Foydalanuvchiga xabar
    await update.message.reply_text(
        "⏳ <b>Turnir registratsiyasi qabul qilindi!</b>\n\n"
        f"🆔 ID: <code>{turnir_data['turnir_id']}</code>\n"
        f"👑 Jamoa: {context.user_data['sardor_nick']}\n"
        f"💰 To'lov: {TURNIR_PRICE:,} so'm\n\n"
        "⏰ <b>Admin tasdiqlashini kuting...</b>",
        parse_mode='HTML'
    )
    
    # Turnir adminga xabar
    turnir_username = update.effective_user.username or "yo'q"
    
    turnir_admin_text = (
        f"🆕 <b>YANGI TURNIR REGISTRATSIYA!</b>\n\n"
        f"👤 Ro'yxatdan o'tuvchi: {update.effective_user.first_name}\n"
        f"🔗 @{turnir_username}\n\n"
        f"👑 <b>Sardor:</b> {context.user_data['sardor_nick']}\n"
        f"🆔 <b>PUBG ID:</b> <code>{context.user_data['sardor_id']}</code>\n\n"
        f"📋 <b>Jamoa a'zolari:</b>\n"
        f"1. {context.user_data['member1_nick']} | <code>{context.user_data['member1_id']}</code>\n"
        f"2. {context.user_data['member2_nick']} | <code>{context.user_data['member2_id']}</code>\n"
        f"3. {context.user_data['member3_nick']} | <code>{context.user_data['member3_id']}</code>\n\n"
        f"📱 <b>Telefon:</b> {context.user_data['turnir_phone']}\n"
        f"💰 <b>Summa:</b> {TURNIR_PRICE:,} so'm\n"
        f"🕐 <b>Vaqt:</b> {turnir_data['date']}"
    )
    
    keyboard = [
        [InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"confirm_tr_{turnir_data['turnir_id']}")],
        [InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_tr_{turnir_data['turnir_id']}")],
        [InlineKeyboardButton("📊 Batafsil", callback_data=f"detail_tr_{turnir_data['turnir_id']}")]
    ]
    
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=turnir_admin_text,
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
    with open(payment_file, 'rb') as f:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=f,
            caption="💳 <b>Turnir to'lov cheki</b>",
            parse_mode='HTML'
        )
    
    # UserData tozalash
    context.user_data.clear()
    
    return ConversationHandler.END

async def turnir_payment_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ <b>XATOLIK!</b> Faqat rasm qabul qilinadi!\n"
        "To'lov chekini rasm sifatida yuboring:",
        parse_mode='HTML'
    )
    return TURNIR_PAYMENT

# ============ STATISTIKA ============
async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    
    total_uc_orders = len([o for o in data["orders"] if o["status"] == "confirmed"])
    total_turnir_teams = len([t for t in data["turnirs"] if t["status"] == "confirmed"])
    
    total_uc_sold = sum(o["uc_amount"] for o in data["orders"] if o["status"] == "confirmed")
    total_earnings = sum(o["price"] for o in data["orders"] if o["status"] == "confirmed")
    total_earnings += sum(TURNIR_PRICE for t in data["turnirs"] if t["status"] == "confirmed")
    
    total_users = len(data.get("users", []))
    
    stats_text = (
        f"📊 <b>UMUMIY STATISTIKA</b>\n\n"
        f"👥 <b>Jami foydalanuvchilar:</b> {total_users}\n"
        f"💎 <b>UC Buyurtmalar:</b> {total_uc_orders}\n"
        f"🏆 <b>Turnir jamoalari:</b> {total_turnir_teams}\n"
        f"💰 <b>Sotilgan UC:</b> {total_uc_sold:,}\n"
        f"💵 <b>Jami daromad:</b> {total_earnings:,} so'm\n\n"
        f"⏰ <b>Yangilangan:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    
    await update.message.reply_text(stats_text, parse_mode='HTML')

# ============ ADMIN BILAN ALOQA ============
async def contact_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📞 <b>ADMIN BILAN ALOQA</b>\n\n"
        f"Savollaringiz yoki muammolaringiz bo'lsa, adminga murojaat qiling:\n\n"
        f"👤 Admin: @{ADMIN_USERNAME}\n"
        f"📱 Telefon: {ADMIN_PHONE}\n"
        f"💳 Karta: <code>{ADMIN_CARD_NUMBER}</code>\n\n"
        f"🕐 Ish vaqti: 09:00 - 23:00",
        parse_mode='HTML'
    )

# ============ ADMIN PANEL ============
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Siz admin emassiz!")
        return
    
    keyboard = [
        [InlineKeyboardButton("📋 UC Buyurtmalar", callback_data="admin_uc_list")],
        [InlineKeyboardButton("🏆 Turnir Ro'yxati", callback_data="admin_turnir_list")],
        [InlineKeyboardButton("📊 Batafsil statistika", callback_data="admin_full_stats")],
        [InlineKeyboardButton("📢 Xabar yuborish", callback_data="admin_broadcast")],
        [InlineKeyboardButton("👤 Admin ma'lumotlari", callback_data="admin_info")]
    ]
    
    await update.message.reply_text(
        f"🔐 <b>ADMIN PANEL</b>\n\n"
        f"👤 Admin: @{ADMIN_USERNAME}\n"
        f"🆔 ID: <code>{ADMIN_ID}</code>",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='HTML'
    )

async def show_admin_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if update.effective_user.id != ADMIN_ID:
        return
    
    info_text = (
        f"👤 <b>ADMIN MA'LUMOTLARI</b>\n\n"
        f"🆔 Admin ID: <code>{ADMIN_ID}</code>\n"
        f"📱 Username: @{ADMIN_USERNAME}\n"
        f"📞 Telefon: {ADMIN_PHONE}\n"
        f"💳 Karta: <code>{ADMIN_CARD_NUMBER}</code>\n"
        f"👤 Karta egasi: {ADMIN_CARD_NAME}\n\n"
        f"⚙️ <b>Sozlamalar:</b>\n"
        f"• UC narxlari: {len(UC_PRICES)} ta\n"
        f"• Turnir narxi: {TURNIR_PRICE:,} so'm"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]
    
    await query.message.edit_text(
        info_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='HTML'
    )

async def show_uc_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if update.effective_user.id != ADMIN_ID:
        return
    
    data = load_data()
    pending_orders = [o for o in data.get("orders", []) if o["status"] == "pending"]
    
    if not pending_orders:
        await query.message.edit_text(
            "📋 <b>UC BUYURTMALAR</b>\n\n"
            "⏳ Kutilayotgan buyurtmalar yo'q.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]),
            parse_mode='HTML'
        )
        return
    
    text = f"📋 <b>UC BUYURTMALAR</b> ({len(pending_orders)} ta kutilmoqda)\n\n"
    
    for i, order in enumerate(pending_orders[:5], 1):
        text += (
            f"{i}. 🆔 <code>{order['order_id']}</code>\n"
            f"   👤 {order['first_name']}\n"
            f"   💎 {order['uc_amount']} UC - {order['price']:,} so'm\n"
            f"   🕐 {order['date']}\n\n"
        )
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

async def show_turnir_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if update.effective_user.id != ADMIN_ID:
        return
    
    data = load_data()
    pending_turnirs = [t for t in data.get("turnirs", []) if t["status"] == "pending"]
    
    if not pending_turnirs:
        await query.message.edit_text(
            "🏆 <b>TURNIR RO'YXATI</b>\n\n"
            "⏳ Kutilayotgan turnirlar yo'q.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]),
            parse_mode='HTML'
        )
        return
    
    text = f"🏆 <b>TURNIR RO'YXATI</b> ({len(pending_turnirs)} ta kutilmoqda)\n\n"
    
    for i, turnir in enumerate(pending_turnirs[:5], 1):
        text += (
            f"{i}. 🆔 <code>{turnir['turnir_id']}</code>\n"
            f"   👤 {turnir['first_name']}\n"
            f"   👑 {turnir['sardor']['nick']}\n"
            f"   🕐 {turnir['date']}\n\n"
        )
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

async def show_full_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if update.effective_user.id != ADMIN_ID:
        return
    
    data = load_data()
    
    # UC statistika
    all_orders = data.get("orders", [])
    confirmed_uc = [o for o in all_orders if o["status"] == "confirmed"]
    pending_uc = [o for o in all_orders if o["status"] == "pending"]
    rejected_uc = [o for o in all_orders if o["status"] == "rejected"]
    
    # Turnir statistika
    all_turnirs = data.get("turnirs", [])
    confirmed_tr = [t for t in all_turnirs if t["status"] == "confirmed"]
    pending_tr = [t for t in all_turnirs if t["status"] == "pending"]
    rejected_tr = [t for t in all_turnirs if t["status"] == "rejected"]
    
    # Daromad
    uc_earnings = sum(o["price"] for o in confirmed_uc)
    turnir_earnings = len(confirmed_tr) * TURNIR_PRICE
    total_earnings = uc_earnings + turnir_earnings
    
    total_users = len(data.get("users", []))
    
    stats_text = (
        f"📊 <b>BATAFSIL STATISTIKA</b>\n\n"
        f"👥 <b>Foydalanuvchilar:</b> {total_users}\n\n"
        f"💎 <b>UC Buyurtmalar:</b>\n"
        f"   ✅ Tasdiqlangan: {len(confirmed_uc)}\n"
        f"   ⏳ Kutilmoqda: {len(pending_uc)}\n"
        f"   ❌ Rad etilgan: {len(rejected_uc)}\n"
        f"   💰 Daromad: {uc_earnings:,} so'm\n\n"
        f"🏆 <b>Turnirlar:</b>\n"
        f"   ✅ Tasdiqlangan: {len(confirmed_tr)}\n"
        f"   ⏳ Kutilmoqda: {len(pending_tr)}\n"
        f"   ❌ Rad etilgan: {len(rejected_tr)}\n"
        f"   💰 Daromad: {turnir_earnings:,} so'm\n\n"
        f"💵 <b>JAMI DAROMAD:</b> {total_earnings:,} so'm\n\n"
        f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_admin")]]
    await query.message.edit_text(stats_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

async def start_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if update.effective_user.id != ADMIN_ID:
        return
    
    await query.message.edit_text(
        "📢 <b>XABAR YUBORISH</b>\n\n"
        "Barcha foydalanuvchilarga yuborish uchun xabarni kiriting:\n\n"
        "❌ Bekor qilish uchun /cancel",
        parse_mode='HTML'
    )
    return BROADCAST_MESSAGE

async def send_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END
    
    message_text = update.message.text
    
    if message_text == "/cancel":
        await update.message.reply_text("❌ Bekor qilindi.")
        return await back_to_admin(update, context)
    
    users = get_all_users()
    sent_count = 0
    failed_count = 0
    
    status_message = await update.message.reply_text(f"📤 Yuborilmoqda... (0/{len(users)})")
    
    for user_id in users:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"📢 <b>XABAR ADMIN DAN:</b>\n\n{message_text}",
                parse_mode='HTML'
            )
            sent_count += 1
        except Exception as e:
            failed_count += 1
            logger.error(f"Failed to send message to {user_id}: {e}")
        
        # Update status every 10 users
        if (sent_count + failed_count) % 10 == 0:
            try:
                await status_message.edit_text(f"📤 Yuborilmoqda... ({sent_count + failed_count}/{len(users)})")
            except:
                pass
    
    await status_message.edit_text(
        f"✅ <b>XABAR YUBORILDI!</b>\n\n"
        f"📤 Yuborildi: {sent_count}\n"
        f"❌ Xatolik: {failed_count}\n"
        f"📊 Jami: {len(users)}",
        parse_mode='HTML'
    )
    
    return ConversationHandler.END

async def back_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📋 UC Buyurtmalar", callback_data="admin_uc_list")],
        [InlineKeyboardButton("🏆 Turnir Ro'yxati", callback_data="admin_turnir_list")],
        [InlineKeyboardButton("📊 Batafsil statistika", callback_data="admin_full_stats")],
        [InlineKeyboardButton("📢 Xabar yuborish", callback_data="admin_broadcast")],
        [InlineKeyboardButton("👤 Admin ma'lumotlari", callback_data="admin_info")]
    ]
    
    message_text = (
        f"🔐 <b>ADMIN PANEL</b>\n\n"
        f"👤 Admin: @{ADMIN_USERNAME}\n"
        f"🆔 ID: <code>{ADMIN_ID}</code>"
    )
    
    if query:
        await query.message.edit_text(
            message_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='HTML'
        )
    else:
        await update.message.reply_text(
            message_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='HTML'
        )
    return ConversationHandler.END

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    db = load_data()
    
    # UC tasdiqlash
    if data.startswith("confirm_uc_"):
        order_id = data.replace("confirm_uc_", "")
        for order in db["orders"]:
            if order["order_id"] == order_id:
                order["status"] = "confirmed"
                save_data(db)
                
                await context.bot.send_message(
                    chat_id=order["user_id"],
                    text=(
                        f"✅ <b>BUYURTMANGIZ TASDIQLANDI!</b>\n\n"
                        f"🆔 ID: <code>{order_id}</code>\n"
                        f"💎 {order['uc_amount']} UC hisobingizga tushdi!\n\n"
                        f"🎮 PUBG ID: <code>{order['pubg_id']}</code>\n"
                        f"⏰ Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                        f"🎉 O'yinlarda omad!"
                    ),
                    parse_mode='HTML'
                )
                
                await query.message.edit_text(
                    f"✅ <b>TASDIQLANDI</b>\n\nBuyurtma: {order_id}",
                    parse_mode='HTML'
                )
                return
    
    # UC rad etish
    elif data.startswith("reject_uc_"):
        order_id = data.replace("reject_uc_", "")
        for order in db["orders"]:
            if order["order_id"] == order_id:
                order["status"] = "rejected"
                save_data(db)
                
                await context.bot.send_message(
                    chat_id=order["user_id"],
                    text=f"❌ <b>BUYURTMANGIZ RAD ETILDI!</b>\n🆔 ID: <code>{order_id}</code>\n\nAdminga murojaat qiling: @{ADMIN_USERNAME}",
                    parse_mode='HTML'
                )
                
                await query.message.edit_text(
                    f"❌ <b>RAD ETILDI</b>\n\nBuyurtma: {order_id}",
                    parse_mode='HTML'
                )
                return
    
    # Turnir tasdiqlash
    elif data.startswith("confirm_tr_"):
        turnir_id = data.replace("confirm_tr_", "")
        for turnir in db["turnirs"]:
            if turnir["turnir_id"] == turnir_id:
                turnir["status"] = "confirmed"
                save_data(db)
                
                await context.bot.send_message(
                    chat_id=turnir["user_id"],
                    text=(
                        f"✅ <b>TURNIR REGISTRATSIYANGIZ TASDIQLANDI!</b>\n\n"
                        f"🆔 ID: <code>{turnir_id}</code>\n"
                        f"👑 Jamoa: {turnir['sardor']['nick']}\n\n"
                        f"🏆 Turnir boshlanish vaqti haqida qo'shimcha xabar yuboriladi!\n\n"
                        f"🎉 Omad!"
                    ),
                    parse_mode='HTML'
                )
                
                await query.message.edit_text(
                    f"✅ <b>TURNIR TASDIQLANDI</b>\n\nID: {turnir_id}",
                    parse_mode='HTML'
                )
                return
    
    # Turnir rad etish
    elif data.startswith("reject_tr_"):
        turnir_id = data.replace("reject_tr_", "")
        for turnir in db["turnirs"]:
            if turnir["turnir_id"] == turnir_id:
                turnir["status"] = "rejected"
                save_data(db)
                
                await context.bot.send_message(
                    chat_id=turnir["user_id"],
                    text=f"❌ <b>TURNIR REGISTRATSIYANGIZ RAD ETILDI!</b>\n🆔 ID: <code>{turnir_id}</code>\n\nAdminga murojaat qiling: @{ADMIN_USERNAME}",
                    parse_mode='HTML'
                )
                
                await query.message.edit_text(
                    f"❌ <b>TURNIR RAD ETILDI</b>\n\nID: {turnir_id}",
                    parse_mode='HTML'
                )
                return
    
    # Admin panel buttons
    elif data == "admin_info":
        await show_admin_info(update, context)
        return
    
    elif data == "admin_uc_list":
        await show_uc_list(update, context)
        return
    
    elif data == "admin_turnir_list":
        await show_turnir_list(update, context)
        return
    
    elif data == "admin_full_stats":
        await show_full_stats(update, context)
        return
    
    elif data == "admin_broadcast":
        return await start_broadcast(update, context)
    
    elif data == "back_admin":
        await back_to_admin(update, context)
        return

# ============ ORQAGA ============
async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Barcha holatlarni tozalash
    context.user_data.clear()
    
    keyboard = [
        ["💎 UC Sotib olish", "🏆 Turnir Registratsiya"],
        ["📊 Statistika", "📞 Admin bilan aloqa"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "❌ Bekor qilindi.\n\n🔙 Asosiy menyuga qaytdingiz:",
        reply_markup=reply_markup
    )
    return ConversationHandler.END

# ============ ASOSIY FUNKSIYA ============
def main():
    if BOT_TOKEN == "SIZNING_BOT_TOKENINGIZ":
        print("❌ XATOLIK: Bot tokenini kodga qo'ying!")
        return
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # UC ConversationHandler
    uc_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(r'💎 UC Sotib olish'), uc_buy)],
        states={
            UC_AMOUNT: [CallbackQueryHandler(uc_selected, pattern=r'^uc_|back_main')],
            UC_PUBG_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, uc_pubg_id)],
            UC_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, uc_phone)],
            UC_PAYMENT: [
                MessageHandler(filters.PHOTO, uc_payment_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, uc_payment_text)
            ]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        allow_reentry=True
    )
    
    # Turnir ConversationHandler
    turnir_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(r'🏆 Turnir Registratsiya'), turnir_register)],
        states={
            TURNIR_SARDOR_NICK: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_sardor_nick)],
            TURNIR_SARDOR_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_sardor_id)],
            TURNIR_MEMBER1_NICK: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member1_nick)],
            TURNIR_MEMBER1_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member1_id)],
            TURNIR_MEMBER2_NICK: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member2_nick)],
            TURNIR_MEMBER2_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member2_id)],
            TURNIR_MEMBER3_NICK: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member3_nick)],
            TURNIR_MEMBER3_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_member3_id)],
            TURNIR_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_phone)],
            TURNIR_CARD: [CallbackQueryHandler(turnir_card_callback, pattern=r'^payment_done$')],
            TURNIR_PAYMENT: [
                MessageHandler(filters.PHOTO, turnir_payment_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, turnir_payment_text)
            ]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        allow_reentry=True
    )
    
    # Admin broadcast ConversationHandler
    broadcast_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_broadcast, pattern=r'^admin_broadcast$')],
        states={
            BROADCAST_MESSAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, send_broadcast)]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        allow_reentry=True
    )
    
    # Handler'lar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin_panel))
    application.add_handler(uc_conv_handler)
    application.add_handler(turnir_conv_handler)
    application.add_handler(broadcast_conv_handler)
    application.add_handler(MessageHandler(filters.Regex(r'📊 Statistika'), show_stats))
    application.add_handler(MessageHandler(filters.Regex(r'📞 Admin bilan aloqa'), contact_admin))
    application.add_handler(CallbackQueryHandler(admin_callback))
    
    print("🤖 Bot ishga tushdi!")
    print("✅ /start - Botni ishga tushirish")
    print("🔐 /admin - Admin panel")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()