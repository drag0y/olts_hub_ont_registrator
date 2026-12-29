import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from configurations.config import settings

# Routers
from routers.registrator import router_registrator
from routers.logging import router_logging


HOST = settings.HOST
PORT = settings.PORT
DEBUG = settings.DEBUG


app = FastAPI(
    title="ONT Huawei Registrator",
    description="ONT Huawei Registrator",
    version="1.0"
)

routers = [
    router_registrator,
    router_logging
]

for router in routers:
    app.include_router(router)


# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")

# Главная страница
@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")


if __name__ == '__main__':
    '''
    Точка запуска приложения python main.py
    или альтернативный запуск uvicorn main:app --host 0.0.0.0 --port 5001 --reload
    '''
    uvicorn.run(
        'main:app',
        host=HOST,
        port=PORT,
        reload=DEBUG,
    )