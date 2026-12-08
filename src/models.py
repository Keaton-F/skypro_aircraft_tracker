from dataclasses import dataclass


@dataclass
class Country:
    """Представляет страну и ее географические границы"""

    name: str
    lamin: float
    lamax: float
    lomin: float
    lomax: float
    id: int | None = None


@dataclass
class Aeroplane:
    """Представляет воздушное судно, находящееся в воздушном пространстве страны"""

    icao24: str
    callsign: str | None
    origin_country: str
    velocity: float | None
    country_id: int
