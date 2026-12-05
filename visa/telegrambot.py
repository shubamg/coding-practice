from telegram.ext import Updater
from telegram.ext import CommandHandler
from telegram import Update
from telegram.ext import CallbackContext
import logging

# @visaRelatedMessageParserBot
# visaHelper

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    level=logging.INFO)

updater = Updater(token='5318051383:AAHkKk-2XPug4Q7UgsCsY3YCFcWnXQkv2RU', use_context=True)
dispatcher = updater.dispatcher


def start(update: Update, context: CallbackContext):
    context.bot.send_message(chat_id=update.effective_chat.id, text="I'm a bot, please talk to me!")


start_handler = CommandHandler('start', start)
dispatcher.add_handler(start_handler)
updater.start_polling()
