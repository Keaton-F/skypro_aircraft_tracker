from src.models import Aeroplane, Country


def test_country_creation() -> None:
    """Проверяет создание объекта Country"""

    country = Country(
        name="Poland",
        lamin=49.0,
        lamax=54.83,
        lomin=14.12,
        lomax=24.15,
    )

    assert country.name == "Poland"
    assert country.lamin == 49.0
    assert country.id is None


def test_aeroplane_creation() -> None:
    """Проверяет создание объекта Aeroplane"""

    plane = Aeroplane(
        icao24="3C1234",
        callsign="DLH123",
        origin_country="Germany",
        velocity=230.5,
        country_id=1,
    )

    assert plane.icao24 == "3C1234"
    assert plane.callsign == "DLH123"
    assert plane.velocity == 230.5
    assert plane.country_id == 1


def test_aeroplane_can_have_no_callsign() -> None:
    """Проверяет, что позывной самолета может отсутствовать"""

    plane = Aeroplane(
        icao24="3C1234",
        callsign=None,
        origin_country="Germany",
        velocity=230.5,
        country_id=1,
    )

    assert plane.callsign is None
