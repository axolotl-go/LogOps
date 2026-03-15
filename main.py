import os
from dotenv import load_dotenv
import telebot

load_dotenv()

API_TOKEN = os.getenv('TOKEN')
PASSWORD = "123456"

bot = telebot.TeleBot(API_TOKEN)

# usuarios autenticados en memoria
authenticated_users = set()

# DECORADOR DE AUTORIZACION
def login_required(func):
    def wrapper(message, *args, **kwargs):
        user_id = message.from_user.id

        if user_id not in authenticated_users:
            bot.reply_to(message, "Debes autenticarte primero usando /auth")
            return

        return func(message, *args, **kwargs)

    return wrapper

# AUTH COMMAND
@bot.message_handler(commands=['auth'])
def auth_command(message):
    msg = bot.reply_to(message, "Ingresa la contraseña")
    bot.register_next_step_handler(msg, process_password)


def process_password(message):
    user_id = message.from_user.id
    password = message.text

    if password == PASSWORD:
        authenticated_users.add(user_id)

        bot.reply_to(message, "Autenticado correctamente")
    else:
        bot.reply_to(message, "Contraseña incorrecta")


# COMANDOS PROTEGIDOS
@bot.message_handler(commands=['status'])
@login_required
def status(message):
    bot.reply_to(message, "Servidor activo")

@bot.message_handler(commands=['logs'])
@login_required
def logs(message):
    file = open('test.log', 'r')

    bot.reply_to(message, file.read())

@bot.message_handler(commands=['run'])
@login_required
@bot.edited_message_handler(commands=['run'])
def run(message):
    os.system("./server")

@bot.message_handler(commands=['logout'])
@login_required
def logout(message):
    user_id = message.from_user.id
    authenticated_users.discard(user_id)

    bot.reply_to(message, "Sesión cerrada")

# START BOT
print("Bot running...")

bot.infinity_polling()