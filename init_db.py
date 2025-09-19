import sys
import os
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sys
import os
import time

# Добавляем текущую директорию в PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from sqlalchemy import text  # Добавляем импорт text
from app.database import SessionLocal, engine, Base
from app import models


def wait_for_db():
    """Ждем пока база данных станет доступной"""
    max_retries = 10
    retry_delay = 2

    for attempt in range(max_retries):
        try:
            # Пробуем подключиться к базе
            db = SessionLocal()
            db.execute(text("SELECT 1"))  # Используем text() для SQL выражений
            db.close()
            print("Database connection successful!")
            return True
        except OperationalError as e:
            print(f"Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                print("Max retries reached. Could not connect to database.")
                return False
        except Exception as e:
            print(f"Unexpected error in connection attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return False
    return None


def init_db():
    # Ждем пока база станет доступной
    if not wait_for_db():
        print("Failed to connect to database. Exiting.")
        return

    # Создаем таблицы
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    except Exception as e:
        print(f"Error creating tables: {e}")
        return

    db = SessionLocal()

    try:
        # Проверяем, есть ли уже данные
        existing_activities = db.query(models.Activity).count()
        if existing_activities > 0:
            print("Database already has data, skipping initialization")
            db.close()
            return

        print("Creating test data...")

        # Create parent activities first
        food = models.Activity(name="Еда", level=1)
        automobiles = models.Activity(name="Автомобили", level=1)

        db.add_all([food, automobiles])
        db.commit()

        # Refresh to get IDs
        db.refresh(food)
        db.refresh(automobiles)

        # Create child activities
        meat = models.Activity(name="Мясная продукция", parent_id=food.id, level=2)
        dairy = models.Activity(name="Молочная продукция", parent_id=food.id, level=2)
        trucks = models.Activity(name="Грузовые", parent_id=automobiles.id, level=2)
        cars = models.Activity(name="Легковые", parent_id=automobiles.id, level=2)
        parts = models.Activity(name="Запчасти", parent_id=automobiles.id, level=2)
        accessories = models.Activity(name="Аксессуары", parent_id=automobiles.id, level=2)

        db.add_all([meat, dairy, trucks, cars, parts, accessories])
        db.commit()

        # Create buildings
        building1 = models.Building(
            address="г. Москва, ул. Ленина 1, офис 3",
            latitude=55.7558,
            longitude=37.6173
        )

        building2 = models.Building(
            address="г. Санкт-Петербург, Невский пр. 100",
            latitude=59.9343,
            longitude=30.3351
        )

        db.add_all([building1, building2])
        db.commit()

        db.refresh(building1)
        db.refresh(building2)

        org1 = models.Organization(
            name='ООО "Рога и Копыта"',
            phone_numbers="2-222-222, 3-333-333",
            building_id=building1.id
        )

        org2 = models.Organization(
            name='ЗАО "АвтоМир"',
            phone_numbers="8-923-666-13-13, 4-444-444",
            building_id=building2.id
        )

        db.add_all([org1, org2])
        db.commit()

        db.refresh(org1)
        db.refresh(org2)

        org1.activities.extend([meat, dairy])
        org2.activities.extend([cars, parts])
        db.commit()

        print("Test data created successfully!")
        print(f"Created {db.query(models.Organization).count()} organizations")
        print(f"Created {db.query(models.Building).count()} buildings")
        print(f"Created {db.query(models.Activity).count()} activities")

    except Exception as e:
        print(f"Error creating test data: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()