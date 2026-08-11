from src.api import NominatimClient, OpenSkyClient


def main() -> None:
    """Проверяет работу клиентов Nominatim и OpenSky"""

    print("=" * 60)
    print("ПРОВЕРКА API КЛИЕНТОВ")
    print("=" * 60)

    nominatim = NominatimClient()

    print("\n[1] Получаем координаты Франции...")
    bounds = nominatim.get_country_bounds("France")

    if bounds is None:
        print("Не удалось получить координаты")
        return

    print("Координаты получены:")
    print(bounds)

    opensky = OpenSkyClient()

    print("\n[2] Получаем самолёты в воздушном пространстве Франции...")

    aeroplanes = opensky.get_aeroplanes_in_bounds(bounds)

    print(f"Получено самолётов: {len(aeroplanes)}")

    if aeroplanes:
        print("\nПервые 5 самолётов:")

        for plane in aeroplanes[:5]:
            print(
                f"  • {plane['icao24']} | "
                f"{plane['callsign']} | "
                f"{plane['origin_country']} | "
                f"{plane['velocity']} м/с"
            )
    else:
        print("Самолёты не обнаружены")


if __name__ == "__main__":
    main()
