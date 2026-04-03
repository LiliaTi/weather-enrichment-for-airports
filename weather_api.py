import requests
import time
from typing import Tuple, Optional
from config import WEATHER_URL, TIMEOUT, MAX_RETRIES, CACHE_TTL_HOURS
from cache import get_cached_weather, save_to_cache, init_cache_db


def is_plausible_weather(temperature: float, humidity: float) -> bool:
    """
    Проверяет правдоподобность погодных данных
    """
    if not (-50 <= temperature <= 45):
        return False
    if not (10 <= humidity <= 100):
        return False
    if humidity > 95 and temperature < -10:
        return False
    if humidity < 20 and temperature < 0:
        return False
    return True


def get_weather(
        lat: float,
        lon: float,
        max_retries: int = MAX_RETRIES,
        api_url: str = WEATHER_URL,
        use_cache: bool = True,
        cache_ttl_hours: int = CACHE_TTL_HOURS
) -> Tuple[Optional[float], Optional[float]]:
    """
    Получает текущую температуру и влажность по координатам с кэшированием
    """
    # Инициализируем кэш
    init_cache_db()

    # Проверяем кэш
    if use_cache:
        cached_data = get_cached_weather(lat, lon, ttl_hours=cache_ttl_hours)
        if cached_data and cached_data[0] is not None:
            return cached_data

    # Параметры запроса
    request_params = {
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,relative_humidity_2m',
        'timezone': 'auto',
        'forecast_days': 1
    }

    for attempt in range(max_retries):
        try:
            response = requests.get(api_url, params=request_params, timeout=TIMEOUT)
            response.raise_for_status()

            data = response.json()
            current_data = data['current']
            temperature = current_data['temperature_2m']
            humidity = current_data['relative_humidity_2m']

            # Валидация данных
            if not is_plausible_weather(temperature, humidity):
                print(f"Неправдоподобные данные для ({lat}, {lon}): {temperature}°C, {humidity}%")
                return None, None

            # Сохраняем в кэш
            if use_cache:
                save_to_cache(lat, lon, temperature, humidity)

            return temperature, humidity

        except requests.exceptions.Timeout:
            print(f"Таймаут попытка {attempt + 1}/{max_retries} для ({lat}, {lon})")
            if attempt < max_retries - 1:
                time.sleep(2)
        except requests.exceptions.ConnectionError:
            print(f"Ошибка соединения попытка {attempt + 1}/{max_retries} для ({lat}, {lon})")
            if attempt < max_retries - 1:
                time.sleep(3)
        except requests.exceptions.HTTPError as e:
            print(f"HTTP ошибка {e} для ({lat}, {lon})")
            return None, None
        except requests.exceptions.RequestException as e:
            print(f"Сетевая ошибка попытка {attempt + 1}/{max_retries} для ({lat}, {lon}): {e}")
            if attempt < max_retries - 1:
                time.sleep(1)
        except (KeyError, ValueError) as e:
            print(f"Ошибка формата данных для ({lat}, {lon}): {e}")
            return None, None

    print(f"Все {max_retries} попыток не удались для координат ({lat}, {lon})")
    return None, None