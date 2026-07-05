"""
Project Manager Bot — агентство «Поиск»
Первый рабочий цикл: приём данных клиента → генерация договора →
загрузка на Google Drive → отправка файла в Telegram.
"""
import asyncio
import logging
import os
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile

import config
import claude_client
import contract
import drive

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def is_allowed(message: Message) -> bool:
    if config.ALLOWED_USER_ID == 0:
        return True  # если не настроено ограничение — пропускаем всех (для теста)
    return message.from_user.id == config.ALLOWED_USER_ID


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я Project Manager агентства «Поиск».\n\n"
        "Пришли мне данные клиента и задачи текстом — сгенерирую договор "
        "и положу его в нужную папку на Drive.\n\n"
        "Например:\n"
        "«Договор для ООО Ромашка, веб-дизайн, 145000 рублей, "
        "аванс 70%, дедлайн 15 августа 2026, "
        "контакт Иванов Иван, email ivanov@mail.ru»"
    )


@dp.message(Command("id"))
async def cmd_id(message: Message):
    await message.answer(f"Твой Telegram ID: `{message.from_user.id}`", parse_mode="Markdown")


@dp.message(F.text.startswith("Договор"))
async def handle_contract_request(message: Message):
    if not is_allowed(message):
        return

    status = await message.answer("Разбираю данные и собираю договор…")

    try:
        # 1. Извлекаем структурированные данные через Claude
        data = claude_client.extract_contract_data(message.text)

        # Подставляем сегодняшнюю дату в номер договора, если не пришла
        if not data.get("номер_договора"):
            data["номер_договора"] = datetime.now().strftime("%d%m%y")

        # 2. Генерируем файл договора
        safe_name = data["заказчик_название"].replace("«", "").replace("»", "").replace("/", "-")
        filename = f"Договор № {data['номер_договора']} — {safe_name}.docx"
        local_path = os.path.join(OUTPUT_DIR, filename)
        contract.generate_contract(data, local_path)

        # 3. Создаём/находим папку проекта и загружаем туда файл
        project_folder_name = f"{safe_name} — {data['название_услуги']} — {datetime.now().strftime('%B %Y')}"
        folder_id = drive.get_or_create_project_folder(project_folder_name)
        uploaded = drive.upload_file(
            local_path,
            filename,
            folder_id,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

        # 4. Отправляем файл пользователю в Telegram
        await message.answer_document(
            FSInputFile(local_path),
            caption=(
                f"Готово! Договор № {data['номер_договора']} для {data['заказчик_название']}.\n\n"
                f"Сумма: {data['сумма']} ₽, аванс {data.get('аванс_процент', 50)}%.\n"
                f"Папка проекта на Drive: {uploaded.get('webViewLink', '—')}"
            ),
        )

        await status.delete()

    except Exception as e:
        logger.exception("Ошибка при генерации договора")
        await status.edit_text(f"Не получилось собрать договор.\nОшибка: {e}")


@dp.message()
async def fallback(message: Message):
    if not is_allowed(message):
        return
    await message.answer(
        "Пока умею только собирать договоры. Начни сообщение со слова «Договор» "
        "и опиши данные клиента и задачи."
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
