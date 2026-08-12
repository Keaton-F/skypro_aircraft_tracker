import time

from src.api import NominatimClient, OpenSkyClient
from src.database import get_db_connection


class DataLoader:
    """Загружает данные из API и сохраняет их в базу данных"""

    COUNTRIES = [
        "France",
        "Germany",
        "Italy",
        "Spain",
        "United Kingdom",
        "Poland",
        "Norway",
        "Sweden",
        "Finland",
        "Austria",
    ]

    def __init__(self) -> None:
        self.nominatim = NominatimClient()
        self.opensky = OpenSkyClient()

    def load_countries(self) -> None:
        """Получает границы стран из Nominatim и сохраняет их в БД"""
        conn = get_db_connection()

        try:
            with conn.cursor() as cursor:
                for country_name in self.COUNTRIES:
                    cursor.execute(
                        "SELECT id FROM countries WHERE name = %s;",
                        (country_name,),
                    )

                    if cursor.fetchone():
                        continue

                    bounds = self.nominatim.get_country_bounds(country_name)

                    if bounds is None:
                        continue

                    cursor.execute(
                        """
                        INSERT INTO countries
                            (name, lamin, lamax, lomin, lomax)
                        VALUES
                            (%s, %s, %s, %s, %s)
                        ON CONFLICT (name) DO NOTHING;
                        """,
                        (
                            country_name,
                            bounds["lamin"],
                            bounds["lamax"],
                            bounds["lomin"],
                            bounds["lomax"],
                        ),
                    )

                    conn.commit()
                    time.sleep(1.5)

        finally:
            conn.close()

    def load_aeroplanes(self) -> None:
        """Получает самолёты из OpenSky и сохраняет их в БД"""
        conn = get_db_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("TRUNCATE TABLE aeroplanes;")
                conn.commit()

                cursor.execute(
                    """
                    SELECT id, name, lamin, lamax, lomin, lomax
                    FROM countries;
                    """
                )

                countries = cursor.fetchall()

                for country in countries:
                    country_id, country_name, lamin, lamax, lomin, lomax = country

                    bounds = {
                        "lamin": float(lamin),
                        "lamax": float(lamax),
                        "lomin": float(lomin),
                        "lomax": float(lomax),
                    }

                    planes = self.opensky.get_aeroplanes_in_bounds(bounds)

                    for plane in planes:
                        cursor.execute(
                            """
                            INSERT INTO aeroplanes
                                (
                                    icao24,
                                    callsign,
                                    origin_country,
                                    velocity,
                                    country_id
                                )
                            VALUES
                                (%s, %s, %s, %s, %s)
                            ON CONFLICT (icao24) DO UPDATE
                            SET
                                callsign = EXCLUDED.callsign,
                                velocity = EXCLUDED.velocity,
                                country_id = EXCLUDED.country_id;
                            """,
                            (
                                plane["icao24"],
                                plane["callsign"],
                                plane["origin_country"],
                                plane["velocity"],
                                country_id,
                            ),
                        )

                    conn.commit()
                    time.sleep(2)

        finally:
            conn.close()
