import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import MAX_WORKERS
from weather_api import get_weather
import requests


def enrich_airports_with_weather(
        df: pd.DataFrame,
        max_workers: int = MAX_WORKERS
) -> pd.DataFrame:
    """
    Обрабатывает все аэропорты используя многопоточность
    """
    result_df = df.copy()
    n = len(result_df)

    temperatures = [None for _ in range(n)]
    humidities = [None for _ in range(n)]

    print(f"Обработка {n} аэропортов с {max_workers} потоками...")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_index = {}

        for index, row in result_df.iterrows():
            future = executor.submit(
                get_weather,
                row['latitude_deg'],
                row['longitude_deg']
            )
            future_to_index[future] = index

        completed = 0
        for future in as_completed(future_to_index):
            index = future_to_index[future]
            try:
                temp, humidity = future.result()
                temperatures[index] = temp
                humidities[index] = humidity
                completed += 1

                if completed % 10 == 0:
                    print(f"Обработано: {completed}/{n}")

            except requests.exceptions.Timeout:
                print(f"Таймаут для аэропорта {index}")
            except requests.exceptions.ConnectionError:
                print(f"Ошибка соединения для аэропорта {index}")
            except requests.exceptions.HTTPError as e:
                print(f"HTTP ошибка для аэропорта {index}: {e}")
            except requests.exceptions.RequestException as e:
                print(f"Сетевая ошибка для аэропорта {index}: {e}")
            except KeyError as e:
                print(f"Отсутствует ключ для аэропорта {index}: {e}")
            except ValueError as e:
                print(f"Ошибка значения для аэропорта {index}: {e}")

    result_df['temperature'] = temperatures
    result_df['humidity'] = humidities

    print(f"Завершено! Успешно: {completed}/{n}")
    return result_df