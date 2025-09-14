# src/json_savers.py
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List


class FileWorker(ABC):
    """Абстрактный класс для работы с файлами."""

    @abstractmethod
    def add_vacancy(self, vacancy: Dict[str, Any]) -> None:
        """Добавляет вакансию в файл."""
        pass

    @abstractmethod
    def get_vacancies(self) -> List[Dict[str, Any]]:
        """Получает вакансии из файла."""
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy_url: str) -> None:
        """Удаляет вакансию из файла."""
        pass


class JSONSaver(FileWorker):
    """Класс для сохранения информации о вакансиях в JSON-файл."""

    def __init__(self, filename: str = "vacancies.json"):
        """Инициализирует JSONSaver с указанным именем файла."""
        # Исправлен путь к файлу данных
        self.__filename = os.path.join(
            os.path.dirname(__file__), "..", "data", filename
        )
        os.makedirs(os.path.dirname(self.__filename), exist_ok=True)

    def __load_vacancies(self) -> List[Dict[str, Any]]:
        """Загружает вакансии из JSON-файла."""
        if not os.path.exists(self.__filename):
            return []
        try:
            with open(self.__filename, "r", encoding="utf-8") as file:
                return json.load(file)
        except (
            json.JSONDecodeError,
            FileNotFoundError,
        ):  # Расширена обработка исключений
            print(
                f"Ошибка чтения JSON-файла {self.__filename}. Файл может быть пустым или поврежден."
            )
            return []

    def __save_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Сохраняет вакансии в JSON-файл."""
        with open(self.__filename, "w", encoding="utf-8") as file:
            json.dump(vacancies, file, ensure_ascii=False, indent=2)

    def add_vacancy(self, vacancy: Dict[str, Any]) -> None:
        """Добавляет вакансию в JSON-файл, если она не дублируется по URL."""
        # 🔥 КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ: Проверка на None и тип
        if not isinstance(vacancy, dict) or vacancy is None:
            # print("Предупреждение: Попытка добавить пустую или некорректную вакансию.")
            return  # Просто выходим, не вызывая .get() на None

        # Безопасное извлечение данных с значениями по умолчанию
        vacancy_name = (
            vacancy.get("name", "") if isinstance(vacancy.get("name"), str) else ""
        )
        employer_info = vacancy.get("employer", {}) or {}
        employer_name = (
            employer_info.get("name", "")
            if isinstance(employer_info.get("name"), str)
            else ""
        )

        salary_info = vacancy.get("salary", {}) or {}
        # Обработка случаев, когда salary.get("from") возвращает None или не int/float
        salary_from_raw = salary_info.get("from")
        salary_from = 0
        if isinstance(salary_from_raw, (int, float)) and salary_from_raw >= 0:
            salary_from = salary_from_raw

        salary_to_raw = salary_info.get("to")
        salary_to = 0
        if isinstance(salary_to_raw, (int, float)) and salary_to_raw >= 0:
            salary_to = salary_to_raw

        salary_currency = (
            salary_info.get("currency", "Не указано")
            if isinstance(salary_info.get("currency"), str)
            else "Не указано"
        )
        alternate_url = (
            vacancy.get("alternate_url", "")
            if isinstance(vacancy.get("alternate_url"), str)
            else ""
        )

        formatted_vacancy = {
            "title": vacancy_name,
            "company": employer_name,
            "salary_from": salary_from,
            "salary_to": salary_to,
            "currency": salary_currency,
            "url": alternate_url,
        }

        vacancies = self.__load_vacancies()
        # Проверка на дубликаты по URL
        if not any(
            isinstance(v, dict) and v.get("url") == formatted_vacancy["url"]
            for v in vacancies
        ):
            vacancies.append(formatted_vacancy)
            self.__save_vacancies(vacancies)
        # else:
        #     print(f"Дубликат вакансии с URL {formatted_vacancy['url']} не добавлен.")

    def get_vacancies(self) -> List[Dict[str, Any]]:
        """Возвращает список всех вакансий из JSON-файла."""
        return self.__load_vacancies()

    def delete_vacancy(self, vacancy_url: str) -> None:
        """Удаляет вакансию из JSON-файла по URL."""
        if not isinstance(vacancy_url, str):
            # print("Ошибка: URL вакансии должен быть строкой.")
            return
        vacancies = self.__load_vacancies()
        initial_count = len(vacancies)
        # Фильтрация по URL с проверкой типа
        vacancies = [
            v for v in vacancies if isinstance(v, dict) and v.get("url") != vacancy_url
        ]
        if len(vacancies) < initial_count:
            self.__save_vacancies(vacancies)
            # print(f"Вакансия с URL {vacancy_url} удалена.")
        # else:
        #     print(f"Вакансия с URL {vacancy_url} не найдена.")
