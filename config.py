import os

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
GOOGLE_SERVICE_ACCOUNT_JSON = os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]  # весь JSON-ключ одной строкой

# ID папок на Google Drive
FOLDER_PROJECT_MANAGER = "1GWNaR7u3ZqSpRCAqfvWvjKU38RP3JtnH"
FOLDER_KP = "1Vu2l8eHZ7l5hSixoizvCmoQ-iZmSdPwh"
FOLDER_PROJECTS = "1SyPed8IMkiuEOWFqwTP3e8uUavbcFPsn"

# ID таблицы метрик
SPREADSHEET_ID = "1Rq2oQPQ7wYdMMJyonVoN-LWtlUhLMwUhH-QCJYaqrj8"

# Твой telegram user_id — чтобы бот отвечал только тебе
# Узнать свой ID можно у бота @userinfobot
ALLOWED_USER_ID = int(os.environ.get("ALLOWED_USER_ID", "0"))

# Путь к шаблону договора (кладём файл в templates/)
CONTRACT_TEMPLATE_PATH = "templates/contract_template.docx"

# Ставка для расчёта часов
HOURLY_RATE = 850
