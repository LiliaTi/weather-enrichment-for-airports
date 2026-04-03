import sqlite3
from datetime import datetime, timedelta
from typing import Tuple, Optional
import os
from config import CACHE_DB_PATH
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_cache_db(db_path: str = CACHE_DB_PATH) -> None:
    """
    Инициализирует базу данных для кэширования
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS weather_cache (
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                temperature REAL,
                humidity REAL,
                timestamp DATETIME NOT NULL,
                PRIMARY KEY (lat, lon)
            )
        ''')
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"Ошибка инициализации кэша: {e}")





def get_cached_weather(
        lat: float,
        lon: float,
        db_path: str = CACHE_DB_PATH,
        ttl_hours: int = 6
) -> Optional[Tuple[float, float]]:
    """
    Получает данные из кэша если они существуют и еще актуальны.

    Args:
        lat: широта
        lon: долгота
        db_path: путь к базе данных
        ttl_hours: время жизни кэша в часах (time to live)

    Returns:
        Кортеж (температура, влажность) или None если данных нет в кэше
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.execute('''
            SELECT temperature, humidity 
            FROM weather_cache 
            WHERE lat = ? AND lon = ? AND timestamp > ?
        ''', (lat, lon, datetime.now() - timedelta(hours=ttl_hours)))

        result = cursor.fetchone()
        conn.close()

        if result:
            logger.info(f"Данные найдены в кэше для ({lat}, {lon})")
            return result[0], result[1]
        else:
            logger.debug(f"Данных нет в кэше для ({lat}, {lon})")
            return None

    except sqlite3.Error as e:
        logger.error(f"Ошибка чтения из кэша: {e}")
        return None


def save_to_cache(
        lat: float,
        lon: float,
        temperature: float,
        humidity: float,
        db_path: str = CACHE_DB_PATH
) -> None:
    """
    Сохраняет данные о погоде в кэш.

    Args:
        lat: широта
        lon: долгота
        temperature: температура
        humidity: влажность
        db_path: путь к базе данных
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('''
            INSERT OR REPLACE INTO weather_cache 
            (lat, lon, temperature, humidity, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (lat, lon, temperature, humidity, datetime.now()))
        conn.commit()
        conn.close()
        logger.info(f"Данные сохранены в кэш для ({lat}, {lon})")
    except sqlite3.Error as e:
        logger.error(f"Ошибка записи в кэш: {e}")