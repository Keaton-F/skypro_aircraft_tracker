from dotenv import load_dotenv

from src.data_loader import DataLoader
from src.database import create_tables


def main() -> None:
    """Проверяет загрузку данных через DataLoader"""
    load_dotenv()

    print("Создание таблиц...")
    create_tables()

    loader = DataLoader()

    print("Загрузка стран...")
    loader.load_countries()

    print("Загрузка самолётов...")
    loader.load_aeroplanes()

    print("Готово!")


if __name__ == "__main__":
    main()
