from fastapi import APIRouter

from configurations.config import settings


router_logging = APIRouter(
    prefix='/api/logging',
    tags=['logging'],
)

LOGFILE = settings.LOGFILE


@router_logging.get("/read_logs", summary='Просмотр логов')
def read_logs():
    '''
    Просмотр логов
    '''
    logs = []

    try:
        with open(LOGFILE, 'r') as f:
            for l in f:
                logs.append(l)
        logs = list(reversed(logs))

        return {'ok': True, 'results': logs}

    except FileNotFoundError:
        return {'ok': False, 'msg': 'Не удалось прочесть логи', 'results': logs}