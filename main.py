from src.models import Aeroplane, Country


def main() -> None:
    """Проверяет создание объектов моделей проекта"""

    poland = Country(
        name="Poland",
        lamin=49.00,
        lamax=54.83,
        lomin=14.12,
        lomax=24.15,
    )

    plane = Aeroplane(
        icao24="3C1234",
        callsign="DLH123",
        origin_country="Germany",
        velocity=230.5,
        country_id=1,
    )

    print("=== Проверка модели Country ===")
    print(poland)

    print("\n=== Проверка модели Aeroplane ===")
    print(plane)


if __name__ == "__main__":
    main()
