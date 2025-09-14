# tests/test_main.py
from unittest.mock import Mock, patch

import pytest

from src.main import main


@pytest.fixture
def mock_inputs():
    """фикстура для имитации пользовательского ввода"""
    return ["Python", "100000", "RUR", "developer", "2"]


@pytest.fixture
def mock_file_vacancies_data():
    """фикстура для имитации данных вакансий из файла"""
    return [
        {
            "title": "Python Developer",
            "company": "Tech Corp",
            "salary_from": 100000,
            "salary_to": 150000,
            "currency": "RUR",
            "url": "http://example.com/1",
        },
        {
            "title": "Senior Python Developer",
            "company": "Big Tech",
            "salary_from": 120000,
            "salary_to": 180000,
            "currency": "RUR",
            "url": "http://example.com/2",
        },
    ]


@patch("builtins.input")
@patch("src.api.HH")
@patch("src.json_savers.JSONSaver")
def test_main(
    mock_json_saver_class,
    mock_hh_class,
    mock_input,
    mock_inputs,
    mock_file_vacancies_data,
):
    """тестирует основную функцию main"""

    # Настраиваем моки
    mock_input.side_effect = mock_inputs

    mock_file_worker_instance = Mock()
    mock_file_worker_instance.get_vacancies.return_value = mock_file_vacancies_data
    mock_json_saver_class.return_value = mock_file_worker_instance

    mock_hh_instance = Mock()
    mock_hh_instance.load_vacancies.return_value = None
    mock_hh_class.return_value = mock_hh_instance

    with patch("builtins.print") as mock_print:
        main()
        assert mock_print.called
