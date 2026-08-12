from typing import Any

from src.database import get_db_connection


class DBManager:
    """Предоставляет методы для получения данных из базы данных"""

    def __init__(self) -> None:
        """Создает подключение к базе данных"""
        self.conn = get_db_connection()

    def get_countries_and_aeroplanes_count(
        self,
    ) -> list[tuple[str, int]]:
        """Возвращает список стран и количество самолетов в их воздушном пространстве"""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    c.name,
                    COUNT(a.icao24)
                FROM countries AS c
                LEFT JOIN aeroplanes AS a
                    ON a.country_id = c.id
                GROUP BY c.id, c.name
                ORDER BY c.name;
                """
            )
            return cursor.fetchall()

    def get_all_aeroplanes(
        self,
    ) -> list[tuple[Any, ...]]:
        """Возвращает список всех воздушных судов"""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    icao24,
                    callsign,
                    origin_country,
                    velocity,
                    country_id
                FROM aeroplanes
                ORDER BY icao24;
                """
            )
            return cursor.fetchall()

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость всех воздушных судов"""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT AVG(velocity)
                FROM aeroplanes
                WHERE velocity IS NOT NULL;
                """
            )
            result = cursor.fetchone()

        if result is None or result[0] is None:
            return None

        return float(result[0])

    def get_aeroplanes_with_higher_speed(
        self,
    ) -> list[tuple[Any, ...]]:
        """Возвращает воздушные суда со скоростью выше средней"""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    icao24,
                    callsign,
                    origin_country,
                    velocity,
                    country_id
                FROM aeroplanes
                WHERE velocity > (
                    SELECT AVG(velocity)
                    FROM aeroplanes
                    WHERE velocity IS NOT NULL
                )
                ORDER BY velocity DESC;
                """
            )
            return cursor.fetchall()

    def get_aeroplanes_with_keyword(
        self,
        keyword: str,
    ) -> list[tuple[Any, ...]]:
        """Возвращает воздушные суда, в позывном которых содержится ключевое слово"""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    icao24,
                    callsign,
                    origin_country,
                    velocity,
                    country_id
                FROM aeroplanes
                WHERE callsign ILIKE %s
                ORDER BY icao24;
                """,
                (f"%{keyword}%",),
            )
            return cursor.fetchall()

    def close(self) -> None:
        """Закрывает подключение к базе данных"""
        self.conn.close()
