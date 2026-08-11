from unittest.mock import MagicMock, patch

import psycopg2

from src.database import create_tables, get_db_connection


@patch("src.database.psycopg2.connect")
def test_get_db_connection(mock_connect: MagicMock) -> None:
    """Проверяет создание подключения к PostgreSQL"""
    get_db_connection()

    mock_connect.assert_called_once_with(
        dbname=None,
        user=None,
        password=None,
        host=None,
        port=None,
    )


@patch("src.database.psycopg2.connect")
def test_create_tables(mock_connect: MagicMock) -> None:
    """Проверяет создание необходимых таблиц"""
    mock_connection = MagicMock()
    mock_connect.return_value = mock_connection

    create_tables()

    assert mock_connection.cursor.call_count == 1
    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()

    cursor = mock_connection.cursor.return_value.__enter__.return_value

    assert cursor.execute.call_count == 2


@patch("src.database.psycopg2.connect")
def test_create_tables_rolls_back_on_database_error(
    mock_connect: MagicMock,
) -> None:
    """Проверяет откат транзакции при ошибке базы данных"""
    mock_connection = MagicMock()
    mock_connect.return_value = mock_connection

    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.execute.side_effect = psycopg2.DatabaseError

    try:
        create_tables()
    except psycopg2.DatabaseError:
        pass

    mock_connection.rollback.assert_called_once()
    mock_connection.close.assert_called_once()
    mock_connection.commit.assert_not_called()
