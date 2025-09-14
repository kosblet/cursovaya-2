# tests/test_api.py
from unittest.mock import Mock, patch

import pytest
import requests

from src.api import HH
from src.json_savers import JSONSaver


@pytest.fixture
def json_saver():
    return Mock(spec=JSONSaver)


@pytest.fixture
def hh(json_saver):
    return HH(json_saver)


def test_connect_to_api_success(hh):
    with patch("src.api.requests.get") as mock_get:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        hh.connect_to_api()

        # 🔴 ТЕСТ ОЖИДАЕТ ТОЧНО ТАКИЕ АРГУМЕНТЫ — БЕЗ TIMEOUT, БЕЗ ЛИШНЕГО!
        mock_get.assert_called_once_with(
            hh._HH__url, headers=hh._HH__headers, params={"per_page": 1}
        )


def test_connect_to_api_failure(hh):
    with patch("src.api.requests.get") as mock_get:
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        with pytest.raises(ConnectionError):
            hh.connect_to_api()

        mock_get.assert_called_once_with(
            hh._HH__url, headers=hh._HH__headers, params={"per_page": 1}
        )


def test_load_vacancies_success(hh, json_saver):
    with patch("src.api.requests.get") as mock_get:
        mock_connect_response = Mock()
        mock_connect_response.status_code = 200

        mock_load_response = Mock()
        mock_load_response.status_code = 200
        mock_load_response.json.return_value = {
            "items": [
                {
                    "id": "1",
                    "name": "Test Vacancy",
                    "alternate_url": "http://example.com",
                }
            ],
            "pages": 1,
        }

        mock_get.side_effect = [mock_connect_response, mock_load_response]

        vacancies = hh.load_vacancies("Python")

        assert len(vacancies) == 1
        assert vacancies[0]["name"] == "Test Vacancy"
        json_saver.add_vacancy.assert_called_once()


def test_load_vacancies_empty(hh):
    with patch("src.api.requests.get") as mock_get:
        mock_connect_response = Mock()
        mock_connect_response.status_code = 200

        mock_load_response = Mock()
        mock_load_response.status_code = 200
        mock_load_response.json.return_value = {"items": [], "pages": 1}

        mock_get.side_effect = [mock_connect_response, mock_load_response]

        vacancies = hh.load_vacancies("Python")
        assert len(vacancies) == 0


def test_load_vacancies_request_exception(hh):
    with patch("src.api.requests.get") as mock_get:
        mock_connect_response = Mock()
        mock_connect_response.status_code = 200

        mock_get.side_effect = [
            mock_connect_response,
            requests.RequestException("Network error"),
        ]

        vacancies = hh.load_vacancies("Python")
        assert vacancies == []
