import time
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

# Налаштування підключення (відповідають docker-compose.yml)
DB_USER = "user"
DB_PASSWORD = "password"
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "my_database"

# Формуємо URL для SQLAlchemy
db_url = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(db_url)

def fetch_data_with_retry(max_retries=10, delay_seconds=10):
    """Підключається до бази з retry-логікою та повертає DataFrame."""
    query = "SELECT * FROM titanic;"
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"[{attempt}/{max_retries}] Спроба підключення до бази даних...")
            # Якщо база ще не готова, pd.read_sql викине помилку і ми підемо в except
            df = pd.read_sql(query, engine)
            print("Підключення успішне! Дані успішно завантажено.\n")
            return df
            
        except Exception as e:
            print(f"База ще не готова. Помилка: {e}")
            if attempt < max_retries:
                print(f"Очікуємо {delay_seconds} секунд...\n")
                time.sleep(delay_seconds)
            else:
                print("Вичерпано ліміт спроб підключення.")
                raise Exception("Не вдалося підключитися до бази даних.")

def main():
    # 1. Отримуємо дані
    df = fetch_data_with_retry()
    
    # 2. Виводимо інформацію для перевірки результату
    print(f"Розмір таблиці: {df.shape[0]} рядків, {df.shape[1]} колонок.")
    print("\nПерші 5 рядків:")
    print(df.head())
    
    print("\nПеревірка порожніх значень (повинні бути NaN/NULL):")
    print(df[['Age', 'Cabin', 'Embarked']].isna().sum())

if __name__ == "__main__":
    main()