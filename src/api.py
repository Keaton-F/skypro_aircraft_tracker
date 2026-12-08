from typing import Any

import requests


class NominatimClient:
    """Клиент для получения географических координат стран через Nominatim"""

    BASE_URL = "https://nominatim.openstreetmap.org/search"

    def __init__(self, user_agent: str = "skypro-aircraft-tracker") -> None:
        """Инициализирует клиент Nominatim"""
        self.headers = {
            "User-Agent": user_agent,
            "Accept-Language": "en",
        }

    def get_country_bounds(self, country_name: str) -> dict[str, float] | None:
        """Возвращает bounding box страны или None, если страна не найдена"""
        params: dict[str, str | int] = {
            "country": country_name,
            "format": "json",
            "limit": 1,
        }

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                headers=self.headers,
                timeout=10,
            )
            response.raise_for_status()
            data: list[dict[str, Any]] = response.json()

            if not data:
                return None

            bounding_box = data[0].get("boundingbox")

            if not bounding_box or len(bounding_box) != 4:
                return None

            return {
                "lamin": float(bounding_box[0]),
                "lamax": float(bounding_box[1]),
                "lomin": float(bounding_box[2]),
                "lomax": float(bounding_box[3]),
            }

        except (requests.RequestException, ValueError, TypeError):
            return None


class OpenSkyClient:
    """Клиент для получения данных о самолетах через OpenSky"""

    BASE_URL = "https://opensky-network.org/api/states/all"

    def get_aeroplanes_in_bounds(
        self,
        bounds: dict[str, float],
    ) -> list[dict[str, Any]]:
        """Возвращает самолеты, находящиеся внутри переданных границ"""
        params = {
            "lamin": bounds["lamin"],
            "lamax": bounds["lamax"],
            "lomin": bounds["lomin"],
            "lomax": bounds["lomax"],
        }

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()
            states = data.get("states") if isinstance(data, dict) else None

            if not states:
                return []

            aeroplanes = []

            for state in states:
                if len(state) < 10:
                    continue

                velocity = state[9]

                aeroplanes.append(
                    {
                        "icao24": state[0],
                        "callsign": state[1].strip() if state[1] else None,
                        "origin_country": state[2],
                        "velocity": float(velocity) if velocity is not None else None,
                    }
                )

            return aeroplanes

        except (requests.RequestException, ValueError, TypeError):
            return []
