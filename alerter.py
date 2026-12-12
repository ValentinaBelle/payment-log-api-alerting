import os
import re
import time
import requests
from dotenv import load_dotenv

# Загружаем токен и ID чата из .env
load_dotenv()

BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
CHAT_ID = os.getenv("TG_CHAT_ID")
LOG_FILE = "app.log"

# Ловим 500-е ошибки и критичные уровни, \b защищает от ложных срабатываний на ID вроде tx_id=50012
ERROR_PATTERN = re.compile(r".*\b(ERROR|CRITICAL|URGENT|500|502|503|504)\b.*")

def send_telegram_alert(message: str) -> None:
    # Отправляет алерт в Telegram
    url = "https://api." + "telegram.org/bot" + str(BOT_TOKEN) + "/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": f"🚨 **Обнаружена ошибка в проде:**\n\n`{message}`",
        "parse_mode": "Markdown",
    }
    # Обрабатываем ошибки соединения сети
    # без обработки упадет с Traceback и потеряем мониторинг
    try:
        response = requests.post(url, json=payload, timeout=5) # ждем ответ от ТГ 5 сек
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Не удалось отправить алерт в Telegram: {e}")

# Читает новые строки в реальном времени (как tail -f Linux)
def tail_log_file(filepath: str) -> None:
    with open(filepath, "r", encoding="utf-8") as file:
        # Переходим в конец файла, чтобы не слать старые ошибки
        file.seek(0, os.SEEK_END)
        print(f"Мониторинг файла {filepath} запущен...")

        # Запускаем цикл мониторинга и читаем 1 строку
        while True:
            line = file.readline()
            if not line:
                time.sleep(1)  # Ждем появления новых логов 1 сек
                continue
           # Проверяем прочитанную строку на соответствие шаблону в Error Pattern
            if ERROR_PATTERN.match(line):
                send_telegram_alert(line.strip())


if __name__ == "__main__":
    # Создаем пустой лог-файл, если его еще нет
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, "w").close()

    tail_log_file(LOG_FILE) # вызов функции с переданным файлом
