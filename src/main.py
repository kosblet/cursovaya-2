# src/main.py
from src.api import HH
from src.json_savers import JSONSaver
from src.utils import validate_currency
from src.vacancy import Vacancy


# --- Функции фильтрации и сортировки (перенесены из data/hh.py) ---
def filter_vacancies_by_salary(
    vacancies: list, min_salary: float, currency: str = "RUR"
) -> list:
    """Фильтрует вакансии по минимальной зарплате и валюте."""
    filtered = []
    for vacancy in vacancies:
        if not isinstance(vacancy, Vacancy):
            continue
        if vacancy.currency != currency:
            continue
        salary = vacancy.salary_from if vacancy.salary_from > 0 else vacancy.salary_to
        if salary >= min_salary:
            filtered.append(vacancy)
    return filtered


def filter_vacancies_by_keywords(vacancies: list, keywords: list) -> list:
    """Фильтрует вакансии по ключевым словам."""
    if not keywords:
        return vacancies
    return [v for v in vacancies if any(k.lower() in v.title.lower() for k in keywords)]


def sort_vacancies(vacancies: list) -> list:
    """Сортирует вакансии по зарплате по убыванию."""
    valid_vacancies = [v for v in vacancies if isinstance(v, Vacancy)]
    return sorted(valid_vacancies, key=lambda v: v.get_salary(), reverse=True)


def get_top_vacancies(vacancies: list, top_n: int) -> list:
    """Возвращает топ N вакансий."""
    return vacancies[:top_n]


def print_vacancies(vacancies: list) -> None:
    """Выводит вакансии в консоль."""
    if not vacancies:
        print("Нет подходящих вакансий.")
        return
    for idx, vacancy in enumerate(vacancies, 1):
        salary_str = (
            f"от {vacancy.salary_from:.0f} до {vacancy.salary_to:.0f} {vacancy.currency}"
            if vacancy.salary_from > 0 or vacancy.salary_to > 0
            else "Зарплата не указана"
        )
        print(f"{idx}. {vacancy.title}")
        print(f"   Компания: {vacancy.company}")
        print(f"   {salary_str}")
        print(f"   Ссылка: {vacancy.url}")
        print("-" * 60)


# --- Конец функций ---


def main() -> None:
    """Основная функция для взаимодействия с пользователем."""
    file_worker = JSONSaver()
    hh_parser = HH(file_worker)

    keyword = input(
        "Введите ключевое слово для поиска вакансий (например, Python): "
    ).strip()
    if not keyword:
        print("Ошибка: ключевое слово не может быть пустым.")
        return

    try:
        print(f"Загрузка вакансий для '{keyword}'...")
        vacancies_data = hh_parser.load_vacancies(keyword)
        if not vacancies_data:
            print("Не удалось загрузить вакансии.")
            return
        print(f"Загружено {len(vacancies_data)} вакансий.")
    except Exception as e:
        print(f"Ошибка при загрузке вакансий: {e}")
        return

    # 👉 Теперь мы читаем ОТФОРМАТИРОВАННЫЕ данные из файла — они уже готовы к Vacancy.from_dict
    saved_vacancies_data = file_worker.get_vacancies()
    vacancies = [Vacancy.from_dict(item) for item in saved_vacancies_data]

    try:
        min_salary = float(input("Введите минимальную желаемую зарплату: "))
    except ValueError:
        print("Ошибка: введите числовое значение.")
        return

    currency_input = input(
        "Введите валюту (RUR, KZT, UZS, USD, или пусто для RUR): "
    ).strip()
    currency = validate_currency(currency_input) if currency_input else "RUR"
    if currency_input and currency != currency_input.upper():
        print(
            f"Валюта '{currency_input}' не поддерживается. Используется '{currency}'."
        )

    keywords_input = input(
        "Введите ключевые слова для фильтрации (через пробел): "
    ).strip()
    keywords = keywords_input.split() if keywords_input else []

    try:
        top_n = int(input("Введите количество вакансий для вывода: "))
        if top_n <= 0:
            raise ValueError
    except ValueError:
        print("Ошибка: введите положительное число.")
        return

    suitable = filter_vacancies_by_salary(vacancies, min_salary, currency)
    suitable = filter_vacancies_by_keywords(suitable, keywords)
    suitable = sort_vacancies(suitable)
    suitable = get_top_vacancies(suitable, top_n)

    print("\nРезультаты поиска:")
    print_vacancies(suitable)


if __name__ == "__main__":
    main()
