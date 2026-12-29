import ipaddress

from configurations.config import settings

from services.nb_connect import get_nb
from services.logger import log_write


EPON_TAG = settings.EPON_TAG
GPON_TAG = settings.GPON_TAG


def get_olts():
    '''
    Функция получает список ОЛТов из Нетбокса
    '''
    URLGETEPON = f"api/dcim/devices/?q=&tag={EPON_TAG}&limit=0"
    URLGETGPON = f"api/dcim/devices/?q=&tag={GPON_TAG}&limit=0"
  
    result = []

    # --- Получениие списка Epon ОЛТов, если такие есть, то передаём их в функцию snmpgetonu 
    if EPON_TAG:
        olts_list = get_nb(URLGETEPON)

        if olts_list['ok'] == False:
            log_write(f"Ошибка связи с NetBox, {olts_list['msg']}")
            return {'ok': False, 'msg': olts_list['msg'], 'results': []}

        if 'results' in olts_list:
            for o in olts_list["results"]:
                try:
                    if 'huawei' in o['platform']['slug']:
                        olt_addr = ipaddress.ip_interface(o["primary_ip4"]["address"])
                        olt_ip = str(olt_addr.ip)

                        olt = {
                        'hostname': o["name"],
                        'ip_address': olt_ip,
                        'pon_type': 'epon',
                        }
                        result.append(olt)
                    else:
                        continue

                except TypeError:
                    log_write(f'Ошибка обработки ОЛТа {o["name"]}, проверьте NetBox')


    # --- Получение списка Gpon ОЛТов, если такие есть, то передаём их в функцию snmpgetonu 
    if GPON_TAG:
        olts_list = get_nb(URLGETGPON)

        if olts_list['ok'] == False:
            log_write(f"Ошибка связи с NetBox, {olts_list['msg']}")
            return {'ok': False, 'msg': olts_list['msg'], 'results': []}

        if 'results' in olts_list:
            for o in olts_list["results"]:
                try:
                    if 'huawei' in o['platform']['slug']:
                        olt_addr = ipaddress.ip_interface(o["primary_ip4"]["address"])
                        olt_ip = str(olt_addr.ip)

                        olt = {
                        'hostname': o["name"],
                        'ip_address': olt_ip,
                        'pon_type': 'gpon',
                        }
                        result.append(olt)
                    else:
                        continue

                except TypeError:
                    log_write(f'Ошибка обработки ОЛТа {o["name"]}, проверьте NetBox')

    return {'ok': True, 'results': result}