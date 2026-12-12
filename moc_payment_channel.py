import logging
import random
import time

# Настраиваем запись логов в файл app.log, который слушает alerter
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [PaymentGateway] %(message)s", # задаем формат строки
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)

BANKS = ["TBank", "Sberbank", "Alfa-Bank", "VTB", "BNP Paribas"]
METHODS = ["SBP", "CARD", "MIR_PAY", "P2P"]

EVENTS = [
    ("INFO", "Payment processed successfully tx_id={tx} method={method}, amount={amount}"),
    ("INFO", "Card authorization approved tx_id={tx} bank={bank} amount={amount}"),
    ("INFO", "Webhook callback delivered to merchant tx_id={tx} status=200"),
    ("WARNING", "High response latency from acquiring bank={bank} ({latency}ms) tx_id={tx}"),
    ("ERROR", "Payment gateway timeout: bank={bank} host unreachable tx_id={tx} method={method}"),
    ("ERROR", "Database deadlock detected while updating transaction status tx_id={tx}"),
    ("CRITICAL", "500 Internal Server Error: Acquiring channel bank={bank} connection lost tx_id={tx}"),
]

if __name__ == "__main__":
    print("Симулятор платёжного шлюза запущен. Начинаем запись логов в app.log...")
    while True:
        tx_id = random.randint(100000, 999999)
        bank = random.choice(BANKS)
        method = random.choice(METHODS)
        amount = f"{random.uniform(100.0, 50000.0):.2f}"
        latency = random.randint(1500, 4500)
        level, template = random.choice(EVENTS)
        message = template.format(tx=tx_id, bank=bank, method=method, amount=amount, latency=latency)

        if level == "INFO":
            logging.info(message)
        elif level == "WARNING":
            logging.warning(message)
        elif level == "ERROR":
            logging.error(message)
        elif level == "CRITICAL":
            logging.critical(message)

        print(f"Записали в лог: [{level}] {message}")
        time.sleep(3)  # Генерируем новое событие каждые 3 секунды
