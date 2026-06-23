import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

BOT_TOKEN = "8900088793:AAHnUCjlV4r88LXLpZExc7J0FghyEkpBirk"
ADMIN_ID = 6460595231
ADMIN_USERNAME = "@Arbazkhanpk"
STORE_LINK = "https://t.me/+Jh9WsLJ7Wzc0MGE0"
STOCK_FILE = "/root/stock.json"
PREORDER_FILE = "/root/preorder.json"

# Conversation states
(STOCK_IMAGE, STOCK_NAME, STOCK_PRICE, STOCK_DESC, STOCK_QTY,
 PRE_IMAGE, PRE_NAME, PRE_PRICE, PRE_DESC) = range(9)

logging.basicConfig(level=logging.INFO)

# =============================================
# FILE MANAGEMENT
# =============================================

def load_file(path):
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return []

def save_file(path, data):
    with open(path, 'w') as f:
        json.dump(data, f)

# =============================================
# TEXTS
# =============================================

TEXTS = {
    "en": {
        "choose_lang": "🌍 Please select your language:",
        "welcome": "Welcome {name}! 👋\n\nYou are connected with Our Store ✅\n\nChoose an option below 👇",
        "btn_stock": "📦 In Stock",
        "btn_preorder": "🔖 Pre Order",
        "btn_store": "🛒 Store Link",
        "btn_contact": "📩 Contact Admin",
        "stock_empty": "📦 No products in stock right now!\nCheck back soon 🔜",
        "preorder_empty": "🔖 No pre-order products right now!\nCheck back soon 🔜",
        "buy_sent": "✅ Your request has been sent to admin!\nAdmin will contact you soon 😊",
        "preorder_sent": "✅ Your pre-order request has been sent!\nAdmin will contact you soon 😊",
        "admin_only": "❌ Only admin can use this!",
        "broadcast_sent": "✅ Broadcast sent to {count} users!",
        "broadcast_usage": "Usage: /broadcast Your message",
        "users_count": "👥 Total users: {count}",
    },
    "ru": {
        "choose_lang": "🌍 Выберите язык:",
        "welcome": "Добро пожаловать {name}! 👋\n\nВы подключились к нашему магазину ✅\n\nВыберите опцию ниже 👇",
        "btn_stock": "📦 В наличии",
        "btn_preorder": "🔖 Предзаказ",
        "btn_store": "🛒 Ссылка на магазин",
        "btn_contact": "📩 Контакт",
        "stock_empty": "📦 Товаров нет!\nЗаходите позже 🔜",
        "preorder_empty": "🔖 Предзаказов нет!\nЗаходите позже 🔜",
        "buy_sent": "✅ Запрос отправлен админу!\nАдмин свяжется с вами 😊",
        "preorder_sent": "✅ Предзаказ отправлен!\nАдмин свяжется с вами 😊",
        "admin_only": "❌ Только для администратора!",
        "broadcast_sent": "✅ Отправлено {count} пользователям!",
        "broadcast_usage": "Использование: /broadcast Сообщение",
        "users_count": "👥 Всего пользователей: {count}",
    },
    "zh": {
        "choose_lang": "🌍 请选择语言：",
        "welcome": "欢迎 {name}！👋\n\n您已连接到我们的商店 ✅\n\n请选择下面的选项 👇",
        "btn_stock": "📦 现货",
        "btn_preorder": "🔖 预订",
        "btn_store": "🛒 商店链接",
        "btn_contact": "📩 联系管理员",
        "stock_empty": "📦 暂无现货！\n请稍后再来 🔜",
        "preorder_empty": "🔖 暂无预订商品！\n请稍后再来 🔜",
        "buy_sent": "✅ 您的请求已发送给管理员！\n管理员将尽快联系您 😊",
        "preorder_sent": "✅ 您的预订请求已发送！\n管理员将尽快联系您 😊",
        "admin_only": "❌ 仅管理员！",
        "broadcast_sent": "✅ 已发送给 {count} 用户！",
        "broadcast_usage": "用法：/broadcast 消息",
        "users_count": "👥 总用户数：{count}",
    },
}

user_lang = {}
all_users = set()
admin_temp = {}

def gl(uid): return user_lang.get(uid, "en")
def t(uid, k): return TEXTS[gl(uid)][k]

# =============================================
# KEYBOARDS
# =============================================

def lang_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇨🇳 中文", callback_data="lang_zh")],
    ])

def main_keyboard(uid):
    tx = TEXTS[gl(uid)]
    return ReplyKeyboardMarkup([
        [KeyboardButton(tx["btn_stock"]), KeyboardButton(tx["btn_preorder"])],
        [KeyboardButton(tx["btn_store"])],
        [KeyboardButton(tx["btn_contact"])],
    ], resize_keyboard=True)

# =============================================
# START
# =============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    all_users.add(uid)
    await update.message.reply_text(
        TEXTS["en"]["choose_lang"],
        reply_markup=lang_keyboard()
    )

# =============================================
# CALLBACKS
# =============================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    name = q.from_user.first_name or "Friend"
    username = q.from_user.username or "No username"
    all_users.add(uid)
    await q.answer()
    d = q.data

    # Language selection
    if d.startswith("lang_"):
        lang = d.split("_")[1]
        user_lang[uid] = lang
        await q.message.delete()
        await context.bot.send_message(
            chat_id=uid,
            text=TEXTS[lang]["welcome"].format(name=name),
            reply_markup=main_keyboard(uid)
        )

    # Buy Now
    elif d.startswith("buy_"):
        idx = int(d.split("_")[1])
        stock = load_file(STOCK_FILE)
        if idx < len(stock):
            item = stock[idx]
            # Notify admin
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"🛍️ *New Order!*\n\n"
                    f"📦 Product: *{item['name']}*\n"
                    f"💰 Price: {item['price']}\n"
                    f"📝 {item['description']}\n\n"
                    f"👤 User: @{username}\n"
                    f"🆔 User ID: `{uid}`\n\n"
                    f"💬 \"I want to buy it.\""
                ),
                parse_mode='Markdown'
            )
            # Notify user
            await context.bot.send_message(
                chat_id=uid,
                text=t(uid, "buy_sent")
            )

    # Pre Order Now
    elif d.startswith("pre_"):
        idx = int(d.split("_")[1])
        preorders = load_file(PREORDER_FILE)
        if idx < len(preorders):
            item = preorders[idx]
            # Notify admin
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"📦 *New Pre Order!*\n\n"
                    f"🔖 Product: *{item['name']}*\n"
                    f"💰 Price: {item['price']}\n"
                    f"📝 {item['description']}\n\n"
                    f"👤 User: @{username}\n"
                    f"🆔 User ID: `{uid}`\n\n"
                    f"💬 \"I'm interested in this account.\""
                ),
                parse_mode='Markdown'
            )
            # Notify user
            await context.bot.send_message(
                chat_id=uid,
                text=t(uid, "preorder_sent")
            )

# =============================================
# MESSAGES
# =============================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    all_users.add(uid)
    text = update.message.text
    lang = gl(uid)
    tx = TEXTS[lang]

    if text == tx["btn_stock"]:
        stock = load_file(STOCK_FILE)
        if not stock:
            await update.message.reply_text(tx["stock_empty"])
            return
        await update.message.reply_text("📦 *In Stock Products:*\n" + "─"*25, parse_mode='Markdown')
        for i, item in enumerate(stock):
            qty_text = f"📊 Available: {item.get('quantity', '1x')}\n" if item.get('quantity') else ""
            caption = (
                f"🛍️ *{item['name']}*\n"
                f"{'─'*20}\n"
                f"💰 *Price:* {item['price']}\n"
                f"{qty_text}"
                f"📝 {item['description']}"
            )
            btn = InlineKeyboardMarkup([[
                InlineKeyboardButton("🛒 Buy Now", callback_data=f"buy_{i}")
            ]])
            if item.get('photo_id'):
                await context.bot.send_photo(
                    chat_id=uid,
                    photo=item['photo_id'],
                    caption=caption,
                    parse_mode='Markdown',
                    reply_markup=btn
                )
            else:
                await update.message.reply_text(caption, parse_mode='Markdown', reply_markup=btn)

    elif text == tx["btn_preorder"]:
        preorders = load_file(PREORDER_FILE)
        if not preorders:
            await update.message.reply_text(tx["preorder_empty"])
            return
        await update.message.reply_text("🔖 *Pre Order Products:*\n" + "─"*25, parse_mode='Markdown')
        for i, item in enumerate(preorders):
            caption = (
                f"🔖 *{item['name']}*\n"
                f"{'─'*20}\n"
                f"💰 *Price:* {item['price']}\n"
                f"📝 {item['description']}"
            )
            btn = InlineKeyboardMarkup([[
                InlineKeyboardButton("📋 Pre Order Now", callback_data=f"pre_{i}")
            ]])
            if item.get('photo_id'):
                await context.bot.send_photo(
                    chat_id=uid,
                    photo=item['photo_id'],
                    caption=caption,
                    parse_mode='Markdown',
                    reply_markup=btn
                )
            else:
                await update.message.reply_text(caption, parse_mode='Markdown', reply_markup=btn)

    elif text == tx["btn_store"]:
        await update.message.reply_text(
            "🛒 *Our Official Store*\n\n"
            "👆 Click below to visit our store:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🛒 Visit Store", url=STORE_LINK)
            ]])
        )

    elif text == tx["btn_contact"]:
        await update.message.reply_text(
            "📩 *Contact Admin*\n\n"
            "👆 Click below to contact our admin:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📩 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME.replace('@', '')}")
            ]])
        )

# =============================================
# ADMIN - ADD STOCK PRODUCT
# =============================================

async def addstock_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return ConversationHandler.END
    admin_temp[uid] = {'type': 'stock'}
    await update.message.reply_text(
        "➕ *Adding Stock Product*\n\n"
        "📸 Send product photo (square only, 400x400 recommended)\n"
        "Or /skip to continue without photo:",
        parse_mode='Markdown'
    )
    return STOCK_IMAGE

async def stock_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    photo = update.message.photo[-1]
    if photo.width != photo.height:
        await update.message.reply_text(
            f"❌ Photo must be square!\n"
            f"Your size: {photo.width}x{photo.height}\n\n"
            f"📸 Please send a square photo (400x400):"
        )
        return STOCK_IMAGE
    admin_temp[uid]['photo_id'] = photo.file_id
    await update.message.reply_text("✅ Photo saved!\n\n📛 Enter product name:")
    return STOCK_NAME

async def stock_skip_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['photo_id'] = None
    await update.message.reply_text("⏭️ No photo\n\n📛 Enter product name:")
    return STOCK_NAME

async def stock_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['name'] = update.message.text
    await update.message.reply_text(f"✅ Name: {update.message.text}\n\n💰 Enter price:")
    return STOCK_PRICE

async def stock_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['price'] = update.message.text
    await update.message.reply_text(f"✅ Price: {update.message.text}\n\n📝 Enter description:")
    return STOCK_DESC

async def stock_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['description'] = update.message.text
    await update.message.reply_text(
        f"✅ Description saved!\n\n"
        f"📊 Enter quantity (e.g. 1x, 2x, 3x)\n"
        f"Or /skip to not show quantity:"
    )
    return STOCK_QTY

async def stock_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['quantity'] = update.message.text
    stock = load_file(STOCK_FILE)
    stock.append(admin_temp[uid])
    save_file(STOCK_FILE, stock)
    await update.message.reply_text(
        f"🎉 *Product added to Stock!*\n\n"
        f"🛍️ {admin_temp[uid]['name']}\n"
        f"💰 {admin_temp[uid]['price']}\n"
        f"📊 {admin_temp[uid]['quantity']}",
        parse_mode='Markdown'
    )
    admin_temp.pop(uid, None)
    return ConversationHandler.END

async def stock_skip_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['quantity'] = None
    stock = load_file(STOCK_FILE)
    stock.append(admin_temp[uid])
    save_file(STOCK_FILE, stock)
    await update.message.reply_text(
        f"🎉 *Product added to Stock!*\n\n"
        f"🛍️ {admin_temp[uid]['name']}\n"
        f"💰 {admin_temp[uid]['price']}",
        parse_mode='Markdown'
    )
    admin_temp.pop(uid, None)
    return ConversationHandler.END

# =============================================
# ADMIN - ADD PREORDER PRODUCT
# =============================================

async def addpreorder_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return ConversationHandler.END
    admin_temp[uid] = {'type': 'preorder'}
    await update.message.reply_text(
        "➕ *Adding Pre Order Product*\n\n"
        "📸 Send product photo (square only, 400x400 recommended)\n"
        "Or /skip to continue without photo:",
        parse_mode='Markdown'
    )
    return PRE_IMAGE

async def pre_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    photo = update.message.photo[-1]
    if photo.width != photo.height:
        await update.message.reply_text(
            f"❌ Photo must be square!\n"
            f"Your size: {photo.width}x{photo.height}\n\n"
            f"📸 Please send a square photo (400x400):"
        )
        return PRE_IMAGE
    admin_temp[uid]['photo_id'] = photo.file_id
    await update.message.reply_text("✅ Photo saved!\n\n📛 Enter product name:")
    return PRE_NAME

async def pre_skip_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['photo_id'] = None
    await update.message.reply_text("⏭️ No photo\n\n📛 Enter product name:")
    return PRE_NAME

async def pre_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['name'] = update.message.text
    await update.message.reply_text(f"✅ Name: {update.message.text}\n\n💰 Enter price:")
    return PRE_PRICE

async def pre_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['price'] = update.message.text
    await update.message.reply_text(f"✅ Price: {update.message.text}\n\n📝 Enter description:")
    return PRE_DESC

async def pre_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp[uid]['description'] = update.message.text
    preorders = load_file(PREORDER_FILE)
    preorders.append(admin_temp[uid])
    save_file(PREORDER_FILE, preorders)
    await update.message.reply_text(
        f"🎉 *Product added to Pre Order!*\n\n"
        f"🔖 {admin_temp[uid]['name']}\n"
        f"💰 {admin_temp[uid]['price']}",
        parse_mode='Markdown'
    )
    admin_temp.pop(uid, None)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    admin_temp.pop(uid, None)
    await update.message.reply_text("❌ Cancelled!")
    return ConversationHandler.END

# =============================================
# ADMIN PANEL
# =============================================

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    stock = load_file(STOCK_FILE)
    preorders = load_file(PREORDER_FILE)
    await update.message.reply_text(
        f"⚙️ *Admin Panel*\n\n"
        f"📦 Stock products: {len(stock)}\n"
        f"🔖 Pre-order products: {len(preorders)}\n"
        f"👥 Total users: {len(all_users)}\n\n"
        f"*Commands:*\n"
        f"/addstock — Add stock product\n"
        f"/addpreorder — Add pre-order product\n"
        f"/liststock — View stock list\n"
        f"/listpreorder — View pre-order list\n"
        f"/removestock 1 — Remove stock item\n"
        f"/removepreorder 1 — Remove pre-order item\n"
        f"/clearstock — Clear all stock\n"
        f"/clearpreorder — Clear all pre-orders\n"
        f"/broadcast message — Send to all users\n"
        f"/users — Total user count",
        parse_mode='Markdown'
    )

async def list_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    stock = load_file(STOCK_FILE)
    if not stock:
        await update.message.reply_text("📦 Stock is empty!")
        return
    msg = "📦 *Stock List:*\n\n"
    for i, item in enumerate(stock):
        msg += f"{i+1}. {item['name']} — {item['price']}\n"
    msg += "\nRemove: /removestock 1"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def list_preorder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    preorders = load_file(PREORDER_FILE)
    if not preorders:
        await update.message.reply_text("🔖 Pre-order list is empty!")
        return
    msg = "🔖 *Pre-Order List:*\n\n"
    for i, item in enumerate(preorders):
        msg += f"{i+1}. {item['name']} — {item['price']}\n"
    msg += "\nRemove: /removepreorder 1"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def remove_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    if not context.args:
        await update.message.reply_text("Usage: /removestock 1")
        return
    try:
        idx = int(context.args[0]) - 1
        stock = load_file(STOCK_FILE)
        if 0 <= idx < len(stock):
            removed = stock.pop(idx)
            save_file(STOCK_FILE, stock)
            await update.message.reply_text(f"✅ Removed: {removed['name']}")
        else:
            await update.message.reply_text("❌ Invalid number!")
    except:
        await update.message.reply_text("Usage: /removestock 1")

async def remove_preorder(update: Update, context: ContextTypes.DEFAULT_
                          TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    if not context.args:
        await update.message.reply_text("Usage: /removepreorder 1")
        return
    try:
        idx = int(context.args[0]) - 1
        preorders = load_file(PREORDER_FILE)
        if 0 <= idx < len(preorders):
            removed = preorders.pop(idx)
            save_file(PREORDER_FILE, preorders)
            await update.message.reply_text(f"✅ Removed: {removed['name']}")
        else:
            await update.message.reply_text("❌ Invalid number!")
    except:
        await update.message.reply_text("Usage: /removepreorder 1")

async def clear_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    save_file(STOCK_FILE, [])
    await update.message.reply_text("✅ All stock cleared!")

async def clear_preorder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    save_file(PREORDER_FILE, [])
    await update.message.reply_text("✅ All pre-orders cleared!")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    if not context.args:
        await update.message.reply_text(t(uid, "broadcast_usage"))
        return
    msg = " ".join(context.args)
    count = 0
    for u in all_users:
        try:
            await context.bot.send_message(chat_id=u, text=f"📢 *Broadcast:*\n\n{msg}", parse_mode='Markdown')
            count += 1
        except:
            pass
    await update.message.reply_text(t(uid, "broadcast_sent").format(count=count))

async def users_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    await update.message.reply_text(t(uid, "users_count").format(count=len(all_users)))

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    stock = load_file(STOCK_FILE)
    preorders = load_file(PREORDER_FILE)
    await update.message.reply_text(
        f"⚙️ *Admin Panel*\n\n"
        f"📦 Stock: {len(stock)}\n"
        f"🔖 Pre-orders: {len(preorders)}\n"
        f"👥 Users: {len(all_users)}\n\n"
        f"*Commands:*\n"
        f"/addstock\n/addpreorder\n/liststock\n/listpreorder\n"
        f"/removestock 1\n/removepreorder 1\n"
        f"/clearstock\n/clearpreorder\n"
        f"/broadcast message\n/users",
        parse_mode='Markdown'
    )

async def list_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    stock = load_file(STOCK_FILE)
    if not stock:
        await update.message.reply_text("📦 Stock is empty!")
        return
    msg = "📦 *Stock List:*\n\n"
    for i, item in enumerate(stock):
        msg += f"{i+1}. {item['name']} — {item['price']}\n"
    msg += "\nRemove: /removestock 1"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def list_preorder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid != ADMIN_ID:
        await update.message.reply_text(t(uid, "admin_only"))
        return
    preorders = load_file(PREORDER_FILE)
    if not preorders:
        await update.message.reply_text("🔖 Pre-order list is empty!")
        return
    msg = "🔖 *Pre-Order List:*\n\n"
    for i, item in enumerate(preorders):
        msg += f"{i+1}. {item['name']} — {item['price']}\n"
    msg += "\nRemove: /removepreorder 1"
    await update.message.reply_text(msg, parse_mode='Markdown')

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    stock_conv = ConversationHandler(
        entry_points=[CommandHandler("addstock", addstock_start)],
        states={
            STOCK_IMAGE: [
                MessageHandler(filters.PHOTO, stock_image),
                CommandHandler("skip", stock_skip_image),
            ],
            STOCK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, stock_name)],
            STOCK_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, stock_price)],
            STOCK_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, stock_desc)],
            STOCK_QTY: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, stock_qty),
                CommandHandler("skip", stock_skip_qty),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    preorder_conv = ConversationHandler(
        entry_points=[CommandHandler("addpreorder", addpreorder_start)],
        states={
            PRE_IMAGE: [
                MessageHandler(filters.PHOTO, pre_image),
                CommandHandler("skip", pre_skip_image),
            ],
            PRE_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, pre_name)],
            PRE_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, pre_price)],
            PRE_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, pre_desc)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("users", users_count))
    app.add_handler(CommandHandler("liststock", list_stock))
    app.add_handler(CommandHandler("listpreorder", list_preorder))
    app.add_handler(CommandHandler("removestock", remove_stock))
    app.add_handler(CommandHandler("removepreorder", remove_preorder))
    app.add_handler(CommandHandler("clearstock", clear_stock))
    app.add_handler(CommandHandler("clearpreorder", clear_preorder))
    app.add_handler(stock_conv)
    app.add_handler(preorder_conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
