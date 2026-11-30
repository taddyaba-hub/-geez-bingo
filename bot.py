import os
from threading import Thread
from flask import Flask
import telebot

# 1. የFlask Web Server ማስጀመሪያ (ለRender Port ችግር መፍትሄ)
app = Flask(name)

@app.route('/')
def home():
    return "Geez-Bingo Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# 2. የእርስዎ የቴሌግራም ቦት ኮድ
# (Tokenዎን በ Render Environment Variables ውስጥ BOT_TOKEN ብለው ካስገቡት እንደዚህ ይጠቀሙ)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "የእርስዎን_BOT_TOKEN_እዚህ_ያስገቡ")
bot = telebot.TeleBot(BOT_TOKEN)

# --- የእርስዎን የቦት መልእክቶች እና ትዕዛዞች (Handlers) እዚህ ጋር ያስገቡ ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "እንኳን ደህና መጡ!")

# ------------------------------------------------------------------

# 3. መጀመሪያ Web Serverን ከዚያ ቦቱን ማስነሳት
if name == "main":
    keep_alive()
    bot.infinity_polling() os,  hashlib
import sqlite3
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

API_TOKEN = os.getenv("API-TOKEN")  # ከ BotFather ያገኘኸውን ቶክን እዚህ አስገባ
ADMIN_ID =5468058064 # የራስህን የቴሌግራም ID (ቁጥር ብቻ) እዚህ አስገባ
WEB_APP_URL = 'https://onrender.com'# የዌብ አፑን ሊንክ እዚህ አስገባ
TELEBIRR_NUMBER = "0961875721"

bot = telebot.TeleBot(API_TOKEN)

# ዳታቤዝ ማዘጋጀት (SQLite)
conn = sqlite3.connect('bingo_users.db', check_same_thread=False)
cursor = conn.cursor()

# የተጠቃሚዎች ጠረጴዛ
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        full_name TEXT,
        balance REAL DEFAULT 0.0
    )
''')

# ቀደም ብለው ጥቅም ላይ የዋሉ የ Deposit መረጃዎች መመዝገቢያ
cursor.execute('''
    CREATE TABLE IF NOT EXISTS used_proofs (
        proof_hash TEXT PRIMARY KEY,
        user_id INTEGER,
        amount REAL
    )
''')

# በአድሚን የሚጸድቁ (Pending) የ Withdraw ጥያቄዎች
cursor.execute('''
    CREATE TABLE IF NOT EXISTS pending_withdrawals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL,
        phone TEXT,
        status TEXT DEFAULT 'pending'
    )
''')
conn.commit()

def get_proof_hash(message):
    """የተላከውን ጽሁፍ ወይም ፎቶ ልዩ መለያ (Hash) ያወጣል"""
    if message.photo:
        unique_id = message.photo[-1].file_unique_id
        return hashlib.sha256(f"photo:{unique_id}".encode()).hexdigest()
    elif message.text:
        clean_text = "".join(message.text.lower().split())
        return hashlib.sha256(f"text:{clean_text}".encode()).hexdigest()
    return None

def is_admin(user_id):
    return int(user_id) == int(ADMIN_ID)

# ዋና ሜኑ (Main Menu)
def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(KeyboardButton("🎮 ጨዋታ ጀምር (Play Bingo)", web_app=WebAppInfo(url=WEB_APP_URL)))
    markup.row(KeyboardButton("💰 Deposit (ገንዘብ አስገባ)"), KeyboardButton("💸 Withdraw (ገንዘብ አውጣ)"))
    markup.row(KeyboardButton("👤 My Profile (ቀሪ ሂሳብ)"))
    return markup

# /start ሲባል ፕሮፋይል መመዝገብ
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    username = message.from_user.username or "NoUsername"
    full_name = message.from_user.first_name

    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()

    if not user:
        cursor.execute("INSERT INTO users (user_id, username, full_name, balance) VALUES (?, ?, ?, ?)",
                       (user_id, username, full_name, 0.0))
        conn.commit()
        welcome_text = f"🎉 እንኳን ደህና መጡ {full_name}!\nፕሮፋይልዎ በተሳካ ሁኔታ ተመዝግቧል።"
    else:
        welcome_text = f"👋 እንኳን ተመልሰው መጡ {full_name}!"

    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu())

# My Profile (ቀሪ ሂሳብ ማሳያ)
@bot.message_handler(func=lambda msg: msg.text == "👤 My Profile (ቀሪ ሂሳብ)")
def show_profile(message):
    user_id = message.from_user.id
    cursor.execute("SELECT full_name, balance FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if user:
        text = (f"👤 **የተጠቃሚ ፕሮፋይል**\n\n"
                f"🆔 ID: `{user_id}`\n"
                f"📛 ስም: {user[0]}\n"
                f"💵 ቀሪ ሂሳብ (Balance): **{user[1]:.2f} ብር**")
        bot.send_message(message.chat.id, text, parse_mode="Markdown")

# Deposit ሲባል (Auto Approve)
@bot.message_handler(func=lambda msg: msg.text == "💰 Deposit (ገንዘብ አስገባ)")
def deposit_start(message):
    msg = bot.send_message(message.chat.id, "💵 ምን ያህል ብር ነው ማስገባት የሚፈልጉት? (ለምሳሌ፡ 100)")
    bot.register_next_step_handler(msg, process_deposit_amount)

def process_deposit_amount(message):
    try:
        amount = float(message.text)
        if amount < 10:
            bot.send_message(message.chat.id, "❌ ዝቅተኛው ማስገባት የሚቻለው መጠን 10 ብር ነው። እንደገና ይሞክሩ።")
            return
        
        text = (f"💳 **የክፍያ አማራጭ፡ Telebirr (ቴሌብር)**\n\n"
                f"📲 የቴሌብር ቁጥር: `{TELEBIRR_NUMBER}`\n"
                f"💰 የሚከፈል መጠን: **{amount:.2f} ብር**\n\n"
                f"👉 ገንዘቡን ካስገቡ በኋላ የቴሌብር የክፍያ መልዕክቱን (Transaction SMS) ወይም ስክሪንሹት እዚህ ይላኩ (በራሱ ይጸድቃል)።")
        msg = bot.send_message(message.chat.id, text, parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_auto_deposit, amount)
    except ValueError:
        bot.send_message(message.chat.id, "❌ እባክዎ ትክክለኛ ቁጥር ያስገቡ።")

def process_auto_deposit(message, amount):
    user_id = message.from_user.id
    full_name = message.from_user.first_name
    proof_hash = get_proof_hash(message)

    if not proof_hash:
        bot.send_message(message.chat.id, "❌ እባክዎ የክፍያ መልዕክት (SMS) ወይም ስክሪንሹት ብቻ ይላኩ።")
        return

    cursor.execute("SELECT user_id FROM used_proofs WHERE proof_hash = ?", (proof_hash,))
    if cursor.fetchone():
        bot.send_message(message.chat.id, "🚫 ይህ የክፍያ መረጃ/ደረሰኝ ቀድሞ ጥቅም ላይ ውሏል! ሁለተኛ ጊዜ አይሰራም።")
        return

    # Auto Approve
    cursor.execute("INSERT INTO used_proofs (proof_hash, user_id, amount) VALUES (?, ?, ?)",
                   (proof_hash, user_id, amount))
    cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()

    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    new_balance = cursor.fetchone()[0]

    bot.send_message(
        message.chat.id,
        f"✅ **በራሱ ጸድቋል (Auto Approved)!**\n\n"
        f"💵 የተጨመረ መጠን: **{amount:.2f} ብር**\n"
        f"💰 አዲስ ቀሪ ሂሳብ: **{new_balance:.2f} ብር**",
        parse_mode="Markdown"
    )

    admin_text = (f"⚡ **Auto Approved Deposit**\n\n"
                  f"👤 ተጠቃሚ: {full_name} (`{user_id}`)\n"
                  f"💰 መጠን: **{amount:.2f} ብር**\n"
                  f"📄 መረጃ: {message.text or 'ፎቶ ተልኳል'}")
    bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")
    if message.photo:
        bot.send_photo(ADMIN_ID, message.photo[-1].file_id)

# Withdraw ሲባል (Admin Approve ያስፈልገዋል)
@bot.message_handler(func=lambda msg: msg.text == "💸 Withdraw (ገንዘብ አውጣ)")
def withdraw_start(message):
    user_id = message.from_user.id
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    balance = row[0] if row else 0.0
    
    if balance < 20:
        bot.send_message(message.chat.id, f"❌ ገንዘብ ለማውጣት ቢያንስ 20 ብር ሊኖርዎት ይገባል። ያለዎት ቀሪ ሂሳብ: {balance:.2f} ብር")
        return
        
    msg = bot.send_message(message.chat.id, f"💵 ያለዎት ቀሪ ሂሳብ **{balance:.2f} ብር** ነው። ስንት ብር ማውጣት ይፈልጋሉ?", parse_mode="Markdown")
    bot.register_next_step_handler(msg, process_withdraw_amount, balance)

def process_withdraw_amount(message, balance):
    try:
        amount = float(message.text)
        if amount > balance or amount < 20:
            bot.send_message(message.chat.id, "❌ በቂ ቀሪ ሂሳብ የለዎትም ወይም ከዝቅተኛው መጠን በታች ነው።")
            return
        msg = bot.send_message(message.chat.id, "📲 ገንዘቡ የሚላክበትን የእርስዎን **የቴሌብር ስልክ ቁጥር** ያስገቡ (ለምሳሌ: 0911223344):")
        bot.register_next_step_handler(msg, process_withdraw_phone, amount)
    except ValueError:
        bot.send_message(message.chat.id, "❌ እባክዎ ትክክለኛ ቁጥር ያስገቡ።")

def process_withdraw_phone(message, amount):
    phone = message.text.strip()
    user_id = message.from_user.id
    full_name = message.from_user.first_name

    # በድጋሚ ባላንስ መኖሩን ማረጋገጥ
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    current_bal = cursor.fetchone()[0]
    if amount > current_bal:
        bot.send_message(message.chat.id, "❌ በቂ ቀሪ ሂሳብ የለዎትም።")
        return

    # ሂሳቡን በ Pending ቀንሶ ጥያቄውን መመዝገብ
    cursor.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, user_id))
    cursor.execute('''
        INSERT INTO pending_withdrawals (user_id, amount, phone, status)
        VALUES (?, ?, ?, 'pending')
    ''', (user_id, amount, phone))
    conn.commit()
    withdraw_id = cursor.lastrowid

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("✅ አጽድቅ / ተከፍሏል (Admin Approve)", callback_data=f"app_wd_{withdraw_id}"),
        InlineKeyboardButton("❌ ውድቅ አድርግ (Admin Reject)", callback_data=f"rej_wd_{withdraw_id}")
    )

    admin_text = (f"🚨 **አዲስ የ Withdraw ጥያቄ! (አድሚን እንዲያጸድቅ ይጠብቃል)**\n\n"
                  f"🆔 ጥያቄ #: `{withdraw_id}`\n"
                  f"👤 ተጠቃሚ: {full_name} (`{user_id}`)\n"
                  f"💰 የሚወጣ መጠን: **{amount:.2f} ብር**\n"
                  f"📲 የቴሌብር ቁጥር: `{phone}`")
    
    bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown", reply_markup=markup)
    bot.send_message(message.chat.id, "⏳ የገንዘብ ማውጣት ጥያቄዎ ተመዝግቧል። አድሚኑ ሲያጸድቅ በቴሌብር ይላክልዎታል።")

# አድሚን ብቻ የሚያጸድቀው የ Withdraw Callback Handler
@bot.callback_query_handler(func=lambda call: True)
def handle_admin_actions(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ ይህን ማድረግ የሚችለው አድሚኑ ብቻ ነው!", show_alert=True)
        return

    data = call.data.split('_')
    if len(data) < 3 or data[1] != "wd":
        return

    action = data[0]
    withdraw_id = int(data[2])

    cursor.execute("SELECT user_id, amount, phone, status FROM pending_withdrawals WHERE id = ?", (withdraw_id,))
    row = cursor.fetchone()
    if not row:
        bot.answer_callback_query(call.id, "❌ ጥያቄው አልተገኘም።", show_alert=True)
        return

    user_id, amount, phone, status = row
    if status != 'pending':
        bot.answer_callback_query(call.id, "⚠️ ይህ የ Withdraw ጥያቄ ቀድሞ ተወስኖበታል!", show_alert=True)
        return

    if action == "app":
        cursor.execute("UPDATE pending_withdrawals SET status = 'approved' WHERE id = ?", (withdraw_id,))
        conn.commit()
        bot.edit_message_text(
            f"✅ [በአድሚን ጸድቋል / ተከፍሏል]\nጥያቄ #{withdraw_id} | ተጠቃሚ: `{user_id}` | መጠን: **{amount:.2f} ብር** | ቁጥር: `{phone}`",
            call.message.chat.id, call.message.message_id, parse_mode="Markdown"
        )
        bot.send_message(user_id, f"💸 የጠየቁት **{amount:.2f} ብር** በአድሚን ተረጋግጦ በቴሌብር (`{phone}`) ተልኮልዎታል! እናመሰግናለን።", parse_mode="Markdown")
        bot.answer_callback_query(call.id, "Withdraw በአድሚን ጸድቋል!")

    elif action == "rej":
        cursor.execute("UPDATE pending_withdrawals SET status = 'rejected' WHERE id = ?", (withdraw_id,))
        cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        conn.commit()
        bot.edit_message_text(
            f"❌ [በአድሚን ውድቅ ተደርጓል - ገንዘብ ተመልሷል]\nጥያቄ #{withdraw_id} | ተጠቃሚ: `{user_id}` | መጠን: **{amount:.2f} ብር**",
            call.message.chat.id, call.message.message_id, parse_mode="Markdown"
        )
        bot.send_message(user_id, f"❌ የገንዘብ ማውጣት ጥያቄዎ (**{amount:.2f} ብር**) በአድሚን ውድቅ ስለተደረገ ገንዘቡ ወደ ቀሪ ሂሳብዎ ተመልሷል።", parse_mode="Markdown")
        bot.answer_callback_query(call.id, "ውድቅ ተደርጎ ባላንሱ ተመልሷል።")

print("ቦቱ እየሰራ ነው...")
bot.infinity_polling()
