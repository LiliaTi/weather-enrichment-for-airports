# Пути к файлам
AIRPORTS_FILE_PATH = "airports.csv"
OUTPUT_FILE = "russian_airports_weather.parquet"

# Настройки API
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10
MAX_RETRIES = 3

# Настройки многопоточности
MAX_WORKERS = 5

# Настройки фильтрации
COUNTRY_CODE = "RU"
RESULT_COLUMNS = ["name", "iata_code", "latitude_deg", "longitude_deg"]

# Настройки кэша
CACHE_TTL_HOURS = 6
CACHE_DB_PATH = "weather_cache.db"