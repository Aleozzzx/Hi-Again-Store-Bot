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

    if data.startswith("responder_"):
        if query.from_user.id != ADMIN_ID:
            return
        cliente_id = int(data.replace("responder_", ""))
        context.user_data["respondiendo_a"] = cliente_id
        await query.message.reply_text(
            f"✍️ Estás respondiendo al cliente ID {cliente_id}\n\n"
            "Escribe ahora el mensaje o manda la foto y se lo mando yo por el bot.\n\n"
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

async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("respondiendo_a", None)
    await update.message.reply_text("❌ Respuesta cancelada.")

async def recibir_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    user = msg.from_user

    # --- ADMIN RESPONDIENDO (TEXTO O FOTO) ---
    if user.id == ADMIN_ID and context.user_data.get("respondiendo_a"):
        cliente_id = context.user_data["respondiendo_a"]
        try:
            if msg.photo:
                await context.bot.send_photo(
                    chat_id=cliente_id,
                    photo=msg.photo[-1].file_id,
                    caption=msg.caption or "💬 Hi-Again Store:"
                )
            else:
                await context.bot.send_message(
                    chat_id=cliente_id,
                    text=f"💬 Hi-Again Store:\n\n{msg.text}"
                )
            await msg.reply_text("✅ Enviado al cliente por el bot.")
        except Exception as e:
            await msg.reply_text(f"❌ No se pudo enviar. El cliente tiene que haberle dado /start al bot antes.\nError: {e}")
        context.user_data.pop("respondiendo_a", None)
        return

    # --- CLIENTE MANDANDO SU USER PARA EL PEDIDO ---
    if context.user_data.get("esperando_user") and msg.text:
        username = msg.text.strip().lstrip("@")
        pedido = context.user_data.get("pedido", "Pedido")
        nombre = user.first_name
        user_id = user.id
        user_at = f"@{user.username}" if user.username else "sin @"

        await msg.reply_text(
            f"✅ ¡Pedido recibido!\n\n📦 {pedido}\n👤 Tu user: {username}\n\n"
            "Quédate en este chat, en un momento te escribo para el pago 💜\nNo tienes que ir a ningún otro lado.\n\nYa puedes mandar tu comprobante por aquí mismo 📸"
        )

        if ADMIN_ID:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"🔔 NUEVO PEDIDO\n\n📦 {pedido}\n👤 Cliente: {nombre} ({user_at})\n🆔 ID: {user_id}\n✍️ User que mandó: {username}\n\nToca Responder para hablarle por el bot 👇",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("💬 RESPONDER", callback_data=f"responder_{user_id}")]
                ])
            )
        context.user_data.clear()
        return

    # --- CLIENTE MANDA MENSAJE O FOTO DESPUES DEL PEDIDO (COMPROBANTE) ---
    if user.id != ADMIN_ID and ADMIN_ID:
        nombre = user.first_name
        user_at = f"@{user.username}" if user.username else "sin @"
        teclado = InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 RESPONDER", callback_data=f"responder_{user.id}")]
        ])
        if msg.photo:
            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=msg.photo[-1].file_id,
                caption=f"📸 NUEVO COMPROBANTE / FOTO\n\n👤 {nombre} ({user_at})\n🆔 ID: {user.id}\n✍️ Texto: {msg.caption or 'sin texto'}",
                reply_markup=teclado
            )
            await msg.reply_text("✅ Foto recibida, ya la estoy revisando 💜")
        elif msg.text:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"💬 NUEVO MENSAJE DEL CLIENTE\n\n👤 {nombre} ({user_at})\n🆔 ID: {user.id}\n\n{msg.text}",
                reply_markup=teclado
            )
            await msg.reply_text("✅ Mensaje recibido, en un momento te respondo 💜")
        return

    await msg.reply_text("Toca /start para ver el catálogo 😊")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("cancelar", cancelar))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO & ~filters.COMMAND, recibir_mensaje))
app.run_polling()
