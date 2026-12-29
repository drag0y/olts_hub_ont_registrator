from fastapi import APIRouter, Depends, HTTPException
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time

from configurations.config import settings

from services.get_olts import get_olts
from services_onu.find_unreg_onu import find_unreg_onu
from services_onu.reg_onu import reg_onu
from services.auth import authenticate


registration_lock = threading.Lock()

MAX_WORKERS = settings.MAX_WORKERS

router_registrator = APIRouter(
#    dependencies=[Depends(authenticate)],
    prefix='/api/registrator',
    tags=['registrator'],
)


@router_registrator.get(
    '/unregonu', 
    summary='Поиск незарегистрированных ОНУ'
)
def findunregonu():
    '''
    Поиск незарегистрированных ОНУ
    '''
    reg_list = []
    count_onu = 0
    olts_list = get_olts()

    if olts_list['ok'] == False:
        return {'ok': False, 'msg': olts_list['msg'], 'results': []}

    def process_olt(o):
        unregonu = {
            'unregonu': find_unreg_onu(o),
        }

        if len(unregonu['unregonu']) > 0:
            return {**o, **unregonu}

        return None

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(process_olt, o)
            for o in olts_list['results']
        ]

        for future in as_completed(futures):
            result = future.result()

            if result:
                count_onu += len(result['unregonu'])
                reg_list.append(result)

    return {
        'ok': True,
        'count_olt': len(reg_list),
        'count_onu': count_onu,
        'results': reg_list,
    }


@router_registrator.post(
        "/registration_unregonu",
        summary='Поиск и регистрация незарегистрированных ОНУ',
        dependencies=[Depends(authenticate)],
    )
def reg_unregonu():
    '''
    Поиск и регистрация незарегистрированных ОНУ
    '''
    if not registration_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Регистрация уже выполняется"
        )

    try:
        def process_onu(i):
            return reg_onu(i)


        t0 = time.perf_counter()
        result = []

        unreg_onu_list = findunregonu()

        if unreg_onu_list['ok'] == False:
            return {'ok': False, 'msg': unreg_onu_list['msg'], 'results': []}

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = [
                executor.submit(process_onu, i)
                for i in unreg_onu_list['results']
            ]

            for future in as_completed(futures):
                res = future.result()

                if res is not None:
                    result.append(res)

        t1 = time.perf_counter()

        return {
            'ok': True,
            'duration': float(format((t1 - t0), '.2f')),
            'results': result
        }

    finally:
        registration_lock.release()