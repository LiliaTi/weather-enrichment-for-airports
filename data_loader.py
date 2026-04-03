import pandas as pd
import os
from typing import List
from config import AIRPORTS_FILE_PATH, COUNTRY_CODE, RESULT_COLUMNS

def load_airports(file_path: str = AIRPORTS_FILE_PATH) -> pd.DataFrame:
    '''
    Загружает данные об аэропортах из локального CSV-файла
    '''
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл {file_path} не найден")

    try:
        return pd.read_csv(file_path)
    except pd.errors.EmptyDataError:
        raise pd.errors.EmptyDataError("Файл пустой")

def is_valid_iata(code: str) -> bool:
    '''
    Проверяет корректность IATA кода
    '''
    if pd.isna(code):
        return False
    code_str = str(code).strip().upper()
    return (len(code_str) == 3 and
            code_str.isalpha() and
            code_str not in ['N/A', '\\N', 'NULL', 'NONE', ''])

def filter_airports(
    raw_df: pd.DataFrame,
    country_code: str = COUNTRY_CODE,
    result_columns: List[str] = RESULT_COLUMNS
) -> pd.DataFrame:
    '''
    Отбирает аэропорты по стране и валидному IATA коду
    '''
    required_columns = ['iso_country', 'iata_code'] + result_columns
    missing_columns = [col for col in required_columns if col not in raw_df.columns]
    if missing_columns:
        raise ValueError(f"Отсутствуют колонки: {missing_columns}")

    country_filtered = raw_df[raw_df['iso_country'] == country_code].copy()
    valid_iata_mask = country_filtered['iata_code'].apply(is_valid_iata)
    filtered = country_filtered[valid_iata_mask]

    return filtered[result_columns].reset_index(drop=True)