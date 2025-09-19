# SecundaTestApi
Инструкция по развертыванию
1.Клонируйте репозиторий и перейдите в директорию проекта

git clone <repository-url>
cd organization_directory

2.Соберите и запустите контейнеры

docker-compose up --build

3.Примените миграции (в отдельном терминале)

bash
docker-compose exec web alembic upgrade head

4.Заполните базу тестовыми данными

bash
docker-compose exec web python init_db.py

5.Откройте документацию API

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

Все эндпоинты доступны через HTTP запросы. Примеры:

1.Получить организацию по ID

bash
GET /organizations/1

2.Организации в здании

bash
GET /organizations/building/1

3.Организации по виду деятельности

bash
GET /organizations/activity/1

4.Поиск по названию

bash
GET /organizations/search/name/Рога

5.Организации в радиусе

bash
GET /organizations/radius/55.7558/37.6173/10

6.Список зданий

bash
GET /buildings/
