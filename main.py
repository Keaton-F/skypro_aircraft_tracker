from dotenv import load_dotenv

from src.data_loader import DataLoader
from src.db_manager import DBManager
from src.database import create_tables


def print_top(items, limit=10):
    """Выводит первые limit элементов из списка"""
    for item in items[:limit]:
        print(item)

    if len(items) > limit:
        print(f"... и ещё {len(items) - limit}")


def main() -> None:
    """Запускает загрузку данных и демонстрирует работу с базой данных"""
    load_dotenv()

    create_tables()

    loader = DataLoader()
    loader.load_countries()
    loader.load_aeroplanes()

    manager = DBManager()

    print("\nСтраны и количество самолетов:")
    for country, count in manager.get_countries_and_aeroplanes_count():
        print(f"{country}: {count}")

    aeroplanes = manager.get_all_aeroplanes()

    print("\nВсе воздушные суда:")
    print_top(aeroplanes)

    print("\nСредняя скорость:")
    print(manager.get_avg_speed())

    faster_aeroplanes = manager.get_aeroplanes_with_higher_speed()

    print("\nСамолеты со скоростью выше средней:")
    print_top(faster_aeroplanes)

    print("\nПоиск самолетов по ключевому слову 'ACA':")
    print_top(manager.get_aeroplanes_with_keyword("ACA"))

    manager.close()


if __name__ == "__main__":
    main()
