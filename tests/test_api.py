from unittest.mock import Mock, patch

import requests

from src.api import NominatimClient, OpenSkyClient


@patch("src.api.requests.get")
def test_get_country_bounds(mock_get: Mock) -> None:
    """Проверяет корректное преобразование bounding box страны."""
    mock_response = Mock()
    mock_response.json.return_value = [
        {
            "boundingbox": [
                "41.151",
                "51.055",
                "3.314",
                "7.092",
            ]
        }
    ]
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = NominatimClient()

    result = client.get_country_bounds("Belgium")

    assert result == {
        "lamin": 41.151,
        "lamax": 51.055,
        "lomin": 3.314,
        "lomax": 7.092,
    }


@patch("src.api.requests.get")
def test_get_country_bounds_returns_none_when_country_not_found(
    mock_get: Mock,
) -> None:
    """Проверяет обработку ситуации, когда страна не найдена."""
    mock_response = Mock()
    mock_response.json.return_value = []
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = NominatimClient()

    assert client.get_country_bounds("DefinitelyNotACountry") is None


@patch("src.api.requests.get")
def test_get_country_bounds_handles_request_error(mock_get: Mock) -> None:
    """Проверяет обработку ошибки HTTP-запроса."""
    mock_get.side_effect = requests.RequestException

    client = NominatimClient()

    assert client.get_country_bounds("France") is None


@patch("src.api.requests.get")
def test_get_aeroplanes_in_bounds(mock_get: Mock) -> None:
    """Проверяет преобразование ответа OpenSky в список самолетов."""
    mock_response = Mock()
    mock_response.json.return_value = {
        "states": [
            [
                "abc123",
                " AFL123 ",
                "France",
                None,
                None,
                2.0,
                48.0,
                10000.0,
                False,
                230.5,
            ]
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = OpenSkyClient()

    result = client.get_aeroplanes_in_bounds(
        {
            "lamin": 40.0,
            "lamax": 50.0,
            "lomin": 0.0,
            "lomax": 10.0,
        }
    )

    assert result == [
        {
            "icao24": "abc123",
            "callsign": "AFL123",
            "origin_country": "France",
            "velocity": 230.5,
        }
    ]


@patch("src.api.requests.get")
def test_get_aeroplanes_returns_empty_list_when_no_states(
    mock_get: Mock,
) -> None:
    """Проверяет обработку ответа OpenSky без самолетов."""
    mock_response = Mock()
    mock_response.json.return_value = {"states": None}
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = OpenSkyClient()

    result = client.get_aeroplanes_in_bounds(
        {
            "lamin": 40.0,
            "lamax": 50.0,
            "lomin": 0.0,
            "lomax": 10.0,
        }
    )

    assert result == []


@patch("src.api.requests.get")
def test_get_aeroplanes_handles_request_error(mock_get: Mock) -> None:
    """Проверяет обработку ошибки запроса к OpenSky."""
    mock_get.side_effect = requests.RequestException

    client = OpenSkyClient()

    result = client.get_aeroplanes_in_bounds(
        {
            "lamin": 40.0,
            "lamax": 50.0,
            "lomin": 0.0,
            "lomax": 10.0,
        }
    )

    assert result == []

@patch("src.api.requests.get")
def test_get_country_bounds_returns_none_for_invalid_bounding_box(
    mock_get: Mock,
) -> None:
    """Проверяет обработку некорректного bounding box."""
    mock_response = Mock()
    mock_response.json.return_value = [
        {
            "display_name": "France",
            "boundingbox": ["42.0", "51.0"],
        }
    ]
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = NominatimClient()

    assert client.get_country_bounds("France") is None


@patch("src.api.requests.get")
def test_get_aeroplanes_skips_invalid_state(mock_get: Mock) -> None:
    """Проверяет пропуск некорректной записи воздушного судна."""
    mock_response = Mock()
    mock_response.json.return_value = {
        "states": [
            ["invalid", "state"],
            [
                "abc123",
                " AFL123 ",
                "France",
                None,
                None,
                2.0,
                48.0,
                10000.0,
                False,
                230.5,
            ],
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = OpenSkyClient()

    result = client.get_aeroplanes_in_bounds(
        {
            "lamin": 40.0,
            "lamax": 50.0,
            "lomin": 0.0,
            "lomax": 10.0,
        }
    )

    assert result == [
        {
            "icao24": "abc123",
            "callsign": "AFL123",
            "origin_country": "France",
            "velocity": 230.5,
        }
    ]
