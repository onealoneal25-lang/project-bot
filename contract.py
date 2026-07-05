"""
Генерация договора: заполнение плейсхолдеров в .docx шаблоне.
"""
import shutil
import zipfile
import re
from num2words import num2words

import config


def sum_to_words(amount: int) -> str:
    """145000 -> 'сто сорок пять тысяч рублей 00 копеек'"""
    rub = num2words(amount, lang="ru")
    return f"{rub} рублей 00 копеек"


def calc_hours(amount: int) -> int:
    return round(amount / config.HOURLY_RATE)


def build_placeholders(data: dict) -> dict:
    """
    data — словарь с данными от Claude (см. bot.py), собираем все плейсхолдеры.
    """
    amount = int(data["сумма"])
    advance_percent = int(data.get("аванс_процент", 50))
    advance_amount = round(amount * advance_percent / 100)

    placeholders = {
        "{{НОМЕР_ДОГОВОРА}}": data["номер_договора"],
        "{{НАЗВАНИЕ_УСЛУГИ}}": data["название_услуги"],
        "{{ЗАКАЗЧИК_НАЗВАНИЕ}}": data["заказчик_название"],
        "{{ДАТА}}": data["дата"],
        "{{СУММА_ЦИФРЫ}}": f"{amount:,}".replace(",", " "),
        "{{СУММА_ПРОПИСЬЮ}}": sum_to_words(amount),
        "{{АВАНС_ПРОЦЕНТ}}": str(advance_percent),
        "{{АВАНС_СУММА_ЦИФРЫ}}": f"{advance_amount:,}".replace(",", " "),
        "{{АВАНС_СУММА_ПРОПИСЬЮ}}": sum_to_words(advance_amount),
        "{{ДЕДЛАЙН}}": data["дедлайн"],
        "{{КОНТАКТ_ФИО}}": data["контакт_фио"],
        "{{КОНТАКТ_EMAIL}}": data["контакт_email"],
        "{{ЧАСЫ}}": str(calc_hours(amount)),
        "{{ФОРМАТ_РЕЗУЛЬТАТА}}": data["формат_результата"],
        "{{ЗАКАЗЧИК_ЮРАДРЕС}}": data.get("заказчик_юрадрес", ""),
        "{{ЗАКАЗЧИК_ИНН}}": data.get("заказчик_инн", ""),
        "{{ЗАКАЗЧИК_КПП}}": data.get("заказчик_кпп", ""),
        "{{ЗАКАЗЧИК_ОГРН}}": data.get("заказчик_огрн", ""),
        "{{ЗАКАЗЧИК_РС}}": data.get("заказчик_рс", ""),
        "{{ЗАКАЗЧИК_БАНК}}": data.get("заказчик_банк", ""),
        "{{ЗАКАЗЧИК_КС}}": data.get("заказчик_кс", ""),
        "{{ЗАКАЗЧИК_БИК}}": data.get("заказчик_бик", ""),
        "{{ЗАКАЗЧИК_ТЕЛЕФОН}}": data.get("заказчик_телефон", ""),
        "{{ЗАКАЗЧИК_ПОДПИСЬ_ФИО}}": data.get("заказчик_подпись_фио", ""),
    }
    return placeholders


def fill_template(output_path: str, placeholders: dict) -> None:
    """
    Копирует шаблон, заменяет плейсхолдеры прямо в XML словаря document.xml.
    """
    shutil.copy(config.CONTRACT_TEMPLATE_PATH, output_path)

    # Читаем document.xml, заменяем, записываем обратно (docx = zip)
    with zipfile.ZipFile(output_path, "r") as zin:
        names = zin.namelist()
        contents = {name: zin.read(name) for name in names}

    xml = contents["word/document.xml"].decode("utf-8")
    for key, value in placeholders.items():
        # экранируем XML-спецсимволы в значении
        safe_value = (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        xml = xml.replace(key, safe_value)

    contents["word/document.xml"] = xml.encode("utf-8")

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in contents.items():
            zout.writestr(name, data)


def generate_contract(data: dict, output_path: str) -> str:
    placeholders = build_placeholders(data)
    fill_template(output_path, placeholders)
    return output_path
