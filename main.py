import pandas as pd
from data_loader import load_airports, filter_airports
from processing import enrich_airports_with_weather
from config import AIRPORTS_FILE_PATH, COUNTRY_CODE, RESULT_COLUMNS, OUTPUT_FILE


def main():
    """
    Главная функция приложения
    """
    print("Загрузка данных об аэропортах...")
    raw_df = load_airports(AIRPORTS_FILE_PATH)

    print("Фильтрация аэропортов России...")
    airports_df = filter_airports(raw_df, COUNTRY_CODE, RESULT_COLUMNS)
    print(f"Найдено {len(airports_df)} аэропортов")

    print("Получение данных о погоде...")
    result_df = enrich_airports_with_weather(airports_df)

    print("Сохранение результатов...")
    result_df.to_parquet(OUTPUT_FILE, index=False)
    print(f"Результаты сохранены в {OUTPUT_FILE}")

    # Статистика
    success_count = result_df['temperature'].notna().sum()
    print(f"Успешно получены данные для {success_count}/{len(result_df)} аэропортов")


if __name__ == "__main__":
    main()
