from dotenv import load_dotenv

from src.database import create_tables


def main() -> None:
    """Запускает создание таблиц базы данных"""
    load_dotenv()

    print("Подключение к базе данных...")
    create_tables()
    print("Таблицы успешно созданы.")


if __name__ == "__main__":
    main()
