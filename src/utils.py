# src/utils.py
from typing import List, Optional


def validate_currency(
    currency: str, valid_currencies: Optional[List[str]] = None
) -> str:
    """Валидирует валюту, возвращает 'RUR', если валюта некорректная."""
    if valid_currencies is None:
        valid_currencies = ["RUR", "KZT", "UZS", "USD"]
    currency_upper = currency.upper() if currency else "RUR"
    return currency_upper if currency_upper in valid_currencies else "RUR"


def format_salary(salary_from: float, salary_to: float, currency: str) -> str:
    """Форматирует зарплату для вывода."""
    if salary_from == 0 and salary_to == 0:
        return "Зарплата не указана"
    if salary_from > 0 and salary_to > 0:
        return f"от {salary_from:.0f} до {salary_to:.0f} {currency}"
    elif salary_from > 0:
        return f"от {salary_from:.0f} {currency}"
    elif salary_to > 0:
        return f"до {salary_to:.0f} {currency}"
    else:
        return "Зарплата не указана"


def validate_url(url: str) -> str:
    """Проверяет и возвращает корректный URL."""
    if (
        not url
        or not isinstance(url, str)
        or not url.startswith(("http://", "https://"))
    ):
        return "Ссылка недоступна"
    return url.strip()


def clean_string(text: Optional[str]) -> str:
    """Очищает строку от лишних пробелов и символов."""
    return text.strip() if text and isinstance(text, str) else ""
