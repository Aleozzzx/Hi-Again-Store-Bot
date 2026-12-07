import os
import threading
from flask import Flask
import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 8633420087

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot Hi Again Store ACTIVO"

pedidos = {}

def teclado():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.add(KeyboardButton("⭐ Ver Estrellas"))
    m.add(KeyboardButton("💜 Premium"))
    m.add(KeyboardButton("🛒 Comprar"))
    return m

@bot.message_handler(commands=['start'])
def start(message):
    if message.chat.id == ADMIN_ID:
        bot.send_message(message.chat.id, "Hola jefe, bot prendido. Te van a llegar los pedidos aca.")
        return
    bot.send_message(message.chat.id, "Bienvenido a Hi Again Store\n\nQue quieres comprar hoy?\nElige abajo", reply_markup=teclado())

@bot.message_handler(func=lambda m: m.text == "⭐ Ver Estrellas")
def estrellas(message):
    bot.send_message(message.chat.id, "PRECIOS ESTRELLAS\n\n50 estrellas - S/ 3.90\n100 estrellas - S/ 7.50\n200 estrellas - S/ 14.90\n500 estrellas - S/ 36.90\n1000 estrellas - S/ 72.90\n\nYape / Plin\nPara pedir dale a Comprar", reply_markup=teclado())

@bot.message_handler(func=lambda m: m.text == "💜 Premium")
def premium(message):
    bot.send_message(message.chat.id, "TELEGRAM PREMIUM\n\n6 Meses - S/ 77.90\n\nYape / Plin\nPara pedir dale a Comprar", reply_markup=teclado())

@bot.message_handler(func=lambda m: m.text == "🛒 Comprar")
def comprar(message):
    bot.send_message(message.chat.id, "PARA PEDIR\n\nEscribe asi:\nQuiero 100 estrellas\n\nY yo te atiendo por aca mismo", reply_markup=teclado())

@bot.message_handler(func=lambda m: m.chat.id != ADMIN_ID and m.text and "quiero" in m.text.lower())
def pedido(message):
    bot.send_message(message.chat.id, "Pedido recibido!\nTe escribo en un toque, espera mi mensaje aca mismo", reply_markup=teclado())
    nombre = message.from_user.username or message.from_user.first_name
    aviso = bot.send_message(ADMIN_ID, f"NUEVO PEDIDO\n\nDe: @{nombre}\nId: {message.chat.id}\nPedido: {message.text}\n\nResponde a ESTE mensaje para contestarle")
    pedidos[aviso.message_id] = message.chat.id

@bot.message_handler(func=lambda m: m.chat.id == ADMIN_ID and m.reply_to_message)
def responder(message):
    cliente_id = pedidos.get(message.reply_to_message.message_id)
    if cliente_id:
        bot.send_message(cliente_id, f"Hi Again Store:\n{message.text}")
        bot.send_message(ADMIN_ID, "Enviado al cliente")
    else:
        bot.send_message(ADMIN_ID, "Responde al mensaje del pedido, no a otro")

def run_bot():
    print("Bot prendido...")
    bot.infinity_polling()

threading.Thread(target=run_bot).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
