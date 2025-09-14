# src/api.py
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests


class Parser(ABC):
    """Абстрактный класс для работы с API сервиса с вакансиями."""

    @abstractmethod
    def connect_to_api(self) -> None:
        """Подключается к API."""
        pass

    @abstractmethod
    def load_vacancies(self, keyword: str) -> List[Dict[str, Any]]:
        """Загружает вакансии по ключевому слову."""
        pass


class HH(Parser):
    """Класс для работы с API hh.ru."""

    def __init__(self, file_worker: Any) -> None:
        # Исправлен URL (убран пробел в конце)
        self.__url: str = "https://api.hh.ru/vacancies"
        self.__headers: Dict[str, str] = {"User-Agent": "HH-User-Agent"}
        self.__params: Dict[str, Any] = {"text": "", "page": 0, "per_page": 100}
        self.__vacancies: List[Dict[str, Any]] = []
        self.__file_worker = file_worker

    def connect_to_api(self) -> None:
        """Подключается к API hh.ru и проверяет статус."""
        try:
            response = requests.get(
                self.__url, headers=self.__headers, params={"per_page": 1}
            )
            # Проверяем статус-код напрямую, как в оригинальном примере
            if response.status_code != 200:
                raise ConnectionError(
                    f"Ошибка подключения к API: {response.status_code}"
                )
        except requests.RequestException as e:
            # Перехватываем любые сетевые ошибки
            raise ConnectionError(f"Ошибка подключения к API: {e}")

    def load_vacancies(self, keyword: str) -> List[Dict[str, Any]]:
        """Загружает вакансии с hh.ru по ключевому слову."""
        self.connect_to_api()  # Подключение перед загрузкой
        self.__params["text"] = keyword
        self.__params["page"] = 0
        self.__vacancies = []
        try:
            while self.__params["page"] < 20:  # Ограничение для тестирования
                # print(f"Загрузка страницы {self.__params['page'] + 1}...") # Отладка
                response = requests.get(
                    self.__url, headers=self.__headers, params=self.__params
                )
                # Используем raise_for_status для других ошибок (4xx, 5xx)
                response.raise_for_status()
                data = response.json()
                items = data.get("items", [])
                if not items:
                    # print("Получен пустой список вакансий от API.")
                    break
                # 🔥 КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ 1: Фильтруем None и не-dict
                filtered_items = [
                    item
                    for item in items
                    if item is not None and isinstance(item, dict)
                ]
                self.__vacancies.extend(filtered_items)

                if self.__params["page"] >= data.get("pages", 1) - 1:
                    break
                self.__params["page"] += 1
                time.sleep(0.5)  # Задержка между запросами
        except requests.RequestException as e:
            print(f"Ошибка при загрузке вакансий: {e}")
            return []  # Возвращаем пустой список в случае ошибки

        # 🔥 КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ 2: Перед сохранением ещё раз фильтруем
        clean_vacancies = [
            v for v in self.__vacancies if v is not None and isinstance(v, dict)
        ]
        # print(f"Всего загружено {len(self.__vacancies)} вакансий. " \
        #       f"После фильтрации None: {len(clean_vacancies)} вакансий.")

        # Сохраняем вакансии через file_worker
        for vacancy in clean_vacancies:
            # Дополнительная защита перед вызовом add_vacancy
            if vacancy is not None and isinstance(vacancy, dict):
                self.__file_worker.add_vacancy(vacancy)

        return clean_vacancies  # Возвращаем отфильтрованный список
