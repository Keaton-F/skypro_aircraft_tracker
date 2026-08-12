from unittest.mock import MagicMock, patch

from src.db_manager import DBManager


def create_manager(fetchall_result=None, fetchone_result=None):
    """Создает DBManager с замоканным подключением к базе данных"""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchall.return_value = fetchall_result or []
    mock_cursor.fetchone.return_value = fetchone_result

    with patch(
        "src.db_manager.get_db_connection",
        return_value=mock_connection,
    ):
        manager = DBManager()

    return manager, mock_connection, mock_cursor


def test_get_countries_and_aeroplanes_count():
    """Проверяет получение стран и количества самолетов"""
    expected = [
        ("France", 5),
        ("Germany", 3),
    ]

    manager, _, cursor = create_manager(fetchall_result=expected)

    result = manager.get_countries_and_aeroplanes_count()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_all_aeroplanes():
    """Проверяет получение всех воздушных судов"""
    expected = [
        ("abc123", "ACA123", "Canada", 250.5, 1),
        ("def456", "DLH456", "Germany", 230.2, 2),
    ]

    manager, _, cursor = create_manager(fetchall_result=expected)

    result = manager.get_all_aeroplanes()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_avg_speed():
    """Проверяет получение средней скорости"""
    manager, _, cursor = create_manager(fetchone_result=(240.5,))

    result = manager.get_avg_speed()

    assert result == 240.5
    cursor.execute.assert_called_once()


def test_get_avg_speed_when_no_data():
    """Проверяет получение средней скорости при отсутствии данных"""
    manager, _, cursor = create_manager(fetchone_result=(None,))

    result = manager.get_avg_speed()

    assert result is None
    cursor.execute.assert_called_once()


def test_get_aeroplanes_with_higher_speed():
    """Проверяет получение самолетов со скоростью выше средней"""
    expected = [
        ("abc123", "ACA123", "Canada", 300.0, 1),
    ]

    manager, _, cursor = create_manager(fetchall_result=expected)

    result = manager.get_aeroplanes_with_higher_speed()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_aeroplanes_with_keyword():
    """Проверяет поиск самолетов по ключевому слову"""
    expected = [
        ("abc123", "ACA123", "Canada", 250.5, 1),
    ]

    manager, _, cursor = create_manager(fetchall_result=expected)

    result = manager.get_aeroplanes_with_keyword("ACA")

    assert result == expected

    cursor.execute.assert_called_once()
    query, params = cursor.execute.call_args.args

    assert "ILIKE" in query
    assert params == ("%ACA%",)


def test_close():
    """Проверяет закрытие подключения к базе данных"""
    manager, connection, _ = create_manager()

    manager.close()

    connection.close.assert_called_once()
