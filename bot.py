import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online")
    def log_message(self, *a):
        pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

ESTRELLAS = [
    ("50 ⭐ - S/ 4.90", "50", "S/ 4.90"),
    ("75 ⭐ - S/ 6.90", "75", "S/ 6.90"),
    ("100 ⭐ - S/ 7.90", "100", "S/ 7.90"),
    ("150 ⭐ - S/ 11.90", "150", "S/ 11.90"),
    ("250 ⭐ - S/ 18.90", "250", "S/ 18.90"),
    ("350 ⭐ - S/ 25.90", "350", "S/ 25.90"),
    ("500 ⭐ - S/ 36.90", "500", "S/ 36.90"),
    ("750 ⭐ - S/ 52.20", "750", "S/ 52.20"),
    ("1,000 ⭐ - S/ 75.90", "1000", "S/ 75.90"),
    ("1,500 ⭐ - S/ 119.90", "1500", "S/ 119.90"),
    ("2,500 ⭐ - S/ 189.90", "2500", "S/ 189.90"),
    ("5,000 ⭐ - S/ 350.90", "5000", "S/ 350.90"),
]

def menu_principal():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👉🏻 Información", callback_data="info")],
        [InlineKeyboardButton("⭐ ESTRELLAS - desde S/ 4.90", callback_data="menu_estrellas")],
        [InlineKeyboardButton("💜 PREMIUM 6 MESES - S/ 77.90", callback_data="premium")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "👋 ¡Bienvenido a Hi-Again Store! 🛍️\n\nTu tienda de confianza para Estrellas ⭐ y Premium 💜\nEntrega rápida y segura.\n\n¿ Qué quieres comprar hoy ? 👇",
        reply_markup=menu_principal()
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "info":
        await query.edit_message_text(
            "ℹ️ INFORMACIÓN - Hi-Again Store 🛍️\n\n"
            "⭐ Estrellas de Telegram para regalar en chats, reacciones y más.\n"
            "💜 Premium 6 meses: todas las funciones Premium por 6 meses.\n\n"
            "💜 PREMIUM 6 MESES: S/ 77.90\nEn la app sale S/ 89.40, con nosotros te ahorras S/ 11.50 🔥\n\n"
            "✅ Pago por Yape / Plin\n✅ Entrega rápida\n✅ Soporte en este mismo chat\n\n"
            "Para comprar, vuelve y elige Estrellas o Premium 👇",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Volver al menú", callback_data="volver")]])
        )

    elif data == "volver":
        await query.edit_message_text(
            "👋 ¡Bienvenido a Hi-Again Store! 🛍️\n\n¿ Qué quieres comprar hoy ? 👇",
            reply_markup=menu_principal()
        )

    elif data == "menu_estrellas":
        keyboard = []
        for texto, cantidad, precio in ESTRELLAS:
            keyboard.append([InlineKeyboardButton(texto, callback_data=f"star_{cantidad}")])
        keyboard.append([InlineKeyboardButton("⬅️ Volver", callback_data="volver")])
        await query.edit_message_text("⭐ Elige cuántas estrellas quieres:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("star_"):
        cantidad = data.replace("star_", "")
        precio = [p for _, c, p in ESTRELLAS if c == cantidad][0]
        context.user_data["pedido"] = f"{cantidad} ⭐ - {precio}"
        await query.edit_message_text(
            f"⭐ Has elegido: {cantidad} estrellas\n💰 Precio: {precio}\n\n¿Quieres comprarlo?",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🛒 COMPRAR", callback_data="comprar")],
                [InlineKeyboardButton("⬅️ Volver a Estrellas", callback_data="menu_estrellas")],
            ])
        )

    elif data == "premium":
        context.user_data["pedido"] = "PREMIUM 6 MESES - S/ 77.90"
        await query.edit_message_text(
            "💜 PREMIUM 6 MESES\n💰 Precio: S/ 77.90\nEn la app sale S/ 89.40, te ahorras S/ 11.50 🔥\n\n¿Quieres comprarlo?",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🛒 COMPRAR", callback_data="comprar")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="volver")],
            ])
        )

    elif data == "comprar":
        pedido = context.user_data.get("pedido", "Pedido")
        context.user_data["esperando_user"] = True
        await query.edit_message_text(
            f"🛒 Estás comprando:\n📦 {pedido}\n\n"
            "Para atenderte en este mismo chat, mándame así:\n\n"
            "👤 Tu @ de Telegram\nEjemplo: @ejemplo123\n\n"
            "Solo escribe tu @ y yo te aviso cuando lo reciba ✅"
        )

async def recibir_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("esperando_user"):
        await update.message.reply_text("Toca /start para ver el catálogo 😊")
        return

    username = update.message.text.strip()
    pedido = context.user_data.get("pedido", "Pedido")
    nombre = update.message.from_user.first_name
    user_id = update.message.from_user.id
    user_at = f"@{update.message.from_user.username}" if update.message.from_user.username else "sin @"

    await update.message.reply_text(
        f"✅ ¡Pedido recibido!\n\n📦 {pedido}\n👤 Tu @: {username}\n\n"
        "Quédate en este chat, en un momento te escribo para el pago 💜\nNo tienes que ir a ningún otro lado."
    )

    if ADMIN_ID:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"🔔 NUEVO PEDIDO\n\n📦 {pedido}\n👤 Cliente: {nombre} ({user_at})\n🆔 ID: {user_id}\n✍️ @ que mandó: {username}\n\nRespóndele en este chat."
        )
    context.user_data.clear()

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje))
app.run_polling()
