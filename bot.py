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

def texto_bienvenida(user):
    nombre = user.first_name or "Cliente"
    user_at = f"@{user.username}" if user.username else "sin @"
    return (
        f"👋 ¡Bienvenido a Hi-Again Store! 🛍️\n\n"
        f"Tu tienda de confianza para Estrellas ⭐ y Premium 💜\n"
        f"Entrega rápida y segura.\n\n"
        f"👤 Tu user: {user_at}\n"
        f"🆔 Tu ID: {user.id}\n\n"
        f"¿Qué quieres comprar hoy? 👇"
    )

def menu_principal():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👉🏻 Información", callback_data="info")],
    ])

def menu_info():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⭐ ESTRELLAS", callback_data="menu_estrellas")],
        [InlineKeyboardButton("💜 PREMIUM", callback_data="premium")],
        [InlineKeyboardButton("⬅️ Volver", callback_data="volver")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        texto_bienvenida(update.message.from_user),
        reply_markup=menu_principal()
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # --- NUEVO: BOTON RESPONDER PARA EL ADMIN ---
    if data.startswith("responder_"):
        if query.from_user.id != ADMIN_ID:
            return
        cliente_id = int(data.replace("responder_", ""))
        context.user_data["respondiendo_a"] = cliente_id
        await query.message.reply_text(
            f"✍️ Estás respondiendo al cliente ID {cliente_id}\n\n"
            "Escribe ahora el mensaje y se lo mando yo por el bot.\n\n"
            "Para cancelar escribe /cancelar"
        )
        return

    if data == "info":
        await query.edit_message_text(
            "ℹ️ INFORMACIÓN - Hi-Again Store 🛍️\n\n"
            "⭐ Estrellas de Telegram para regalar en chats, reacciones y más.\n"
            "💜 Premium 6 meses: todas las funciones Premium por 6 meses.\n\n"
            "✅ Pago por Yape / Plin\n"
            "✅ Entrega rápida\n"
            "✅ Soporte en este mismo chat\n\n"
            "Elige qué quieres ver 👇",
            reply_markup=menu_info()
        )

    elif data == "volver":
        await query.edit_message_text(
            texto_bienvenida(query.from_user),
            reply_markup=menu_principal()
        )

    elif data == "menu_estrellas":
        keyboard = []
        for texto, cantidad, precio in ESTRELLAS:
            keyboard.append([InlineKeyboardButton(texto, callback_data=f"star_{cantidad}")])
        keyboard.append([InlineKeyboardButton("⬅️ Volver a Información", callback_data="info")])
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
                [InlineKeyboardButton("⬅️ Volver a Información", callback_data="info")],
            ])
        )

    elif data == "comprar":
        pedido = context.user_data.get("pedido", "Pedido")
        context.user_data["esperando_user"] = True
        await query.edit_message_text(
            f"🛒 Estás comprando:\n📦 {pedido}\n\n"
            "Para atenderte en este mismo chat, mándame tu user:\n\n"
            "👤 Tu user sin @\nEjemplo: ejemplo123\n\n"
            "Solo escribe tu user y yo te aviso cuando lo reciba ✅"
        )

async def cancelar
