import logging

from app import bot

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)  # evita registrar la URL con el token

if __name__ == "__main__":
    bot.run()
