from unittest.mock import MagicMock, Mock, patch

from src.data_loader import DataLoader


@patch("src.data_loader.get_db_connection")
def test_load_countries_saves_country(mock_get_connection: Mock) -> None:
    """Проверяет сохранение страны, полученной из Nominatim"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_cursor.fetchone.return_value = None

    loader = DataLoader()
    loader.nominatim.get_country_bounds = Mock(
        return_value={
            "lamin": 41.15,
            "lamax": 51.05,
            "lomin": 3.31,
            "lomax": 7.09,
        }
    )

    with patch("src.data_loader.time.sleep"):
        loader.load_countries()

    assert mock_cursor.execute.called
    assert mock_connection.commit.called
    loader.nominatim.get_country_bounds.assert_called()


@patch("src.data_loader.get_db_connection")
def test_load_countries_skips_existing_country(mock_get_connection: Mock) -> None:
    """Проверяет, что уже существующая страна не запрашивается повторно"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_cursor.fetchone.return_value = (1,)

    loader = DataLoader()
    loader.nominatim.get_country_bounds = Mock()

    loader.load_countries()

    loader.nominatim.get_country_bounds.assert_not_called()


@patch("src.data_loader.get_db_connection")
def test_load_countries_skips_country_without_bounds(
    mock_get_connection: Mock,
) -> None:
    """Проверяет обработку страны, для которой API не вернул границы"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_cursor.fetchone.return_value = None

    loader = DataLoader()
    loader.nominatim.get_country_bounds = Mock(return_value=None)

    with patch("src.data_loader.time.sleep"):
        loader.load_countries()

    loader.nominatim.get_country_bounds.assert_called()
    mock_connection.commit.assert_not_called()


@patch("src.data_loader.get_db_connection")
def test_load_aeroplanes_saves_planes(mock_get_connection: Mock) -> None:
    """Проверяет получение и сохранение самолётов"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        (1, "France", 41.15, 51.05, 3.31, 7.09),
    ]

    loader = DataLoader()
    loader.opensky.get_aeroplanes_in_bounds = Mock(
        return_value=[
            {
                "icao24": "abc123",
                "callsign": "AFR123",
                "origin_country": "France",
                "velocity": 230.5,
            }
        ]
    )

    with patch("src.data_loader.time.sleep"):
        loader.load_aeroplanes()

    loader.opensky.get_aeroplanes_in_bounds.assert_called_once_with(
        {
            "lamin": 41.15,
            "lamax": 51.05,
            "lomin": 3.31,
            "lomax": 7.09,
        }
    )

    assert mock_cursor.execute.call_count >= 2
    mock_connection.commit.assert_called()


@patch("src.data_loader.get_db_connection")
def test_load_aeroplanes_handles_empty_response(
    mock_get_connection: Mock,
) -> None:
    """Проверяет обработку ситуации, когда OpenSky не вернул самолёты"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        (1, "France", 41.15, 51.05, 3.31, 7.09),
    ]

    loader = DataLoader()
    loader.opensky.get_aeroplanes_in_bounds = Mock(return_value=[])

    with patch("src.data_loader.time.sleep"):
        loader.load_aeroplanes()

    loader.opensky.get_aeroplanes_in_bounds.assert_called_once()
    mock_connection.commit.assert_called()
