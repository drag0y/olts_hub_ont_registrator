import re

from configurations.config import settings

from services.snmpwalk import snmpwalk
from services.nb_connect import get_nb
from services.logger import log_write
from configurations.snmp_oids import SnmpOids
from configurations.regexes import Regexes


SNMP_R = settings.SNMP_R


def find_unreg_onu(olt):
    '''
    Функция поиска незареганных ОНУ
    '''
    onu_list = []

    # Ищем незарегистрированные ОНУ на ОЛТе
    oids = SnmpOids(olt['pon_type'])

    try:
        unregont = snmpwalk(
            host_ip=olt['ip_address'],
            snmp_r=SNMP_R,
            oid=oids.UNREGONU,
        )
        # Если незареганных ОНУ нет, то идём на следующий ОЛТ
        # Если есть, то собираем данные
        if len(unregont) == 0:
            return []
        else:
            re_s = Regexes(olt['pon_type'])
            for u in unregont:
                match_u = re.search(re_s.RE_UNREGONT, u)
                if match_u:
                    onu_id = match_u.group('onuid')
                    onu = match_u.group('onu').replace(' ', '')
                    port_oid = match_u.group('portoid')
                else:
                    continue

                # Смотрим модель ОНУ если ОЛТ - Gpon
                if olt['pon_type'] == 'gpon':
                    model = snmpwalk(
                        host_ip=olt['ip_address'],
                        snmp_r=SNMP_R,
                        oid=f'{oids.UNREGONUMODEL}.{port_oid}.{onu_id}',
                    )

                    match_m = re.search(re_s.RE_UNREGONTMODEL, model[0])
                    if match_m:
                        find_model = match_m.group('onu_model')
                        onu_model = bytes.fromhex(find_model).decode("utf-8").rstrip('\x00')
                    else:
                        onu_model = None
                else:
                    onu_model = None

                # Смотрим пон порт конкретной ОНУ, из OID получаем название порта, типа '0/1/0'
                port = snmpwalk(
                    host_ip=olt['ip_address'],
                    snmp_r=SNMP_R,
                    oid=f'{oids.PONPORTS}.{match_u.group('portoid')}',
                )

                match_port = re.search(re_s.RE_PONPORTS, port[0])
                if match_port:
                    pon_port = match_port.group('ponport')

                # Ищем в Нетбоксе информацию о конкретном порте
                port_nb = get_nb(f'api/dcim/interfaces/?device={olt["hostname"]}&name={pon_port}')

                for i in port_nb["results"]:
                    if i['mode'] == None:
                        log_write(f'Для ОНУ {onu} на ОЛТе {olt["hostname"]} {olt["ip_address"]} не настроен порт {pon_port} в Нетбокс')
                        continue
                    else:
                        onu_list.append(
                            {
                                'onu': onu,
                                'model': onu_model,
                                'portoid': port_oid,
                                'pon_port': pon_port,
                                'mode': i['mode']['value'],
                                'cvlan': i['untagged_vlan']['vid'],
                                'svlan': None if i['qinq_svlan'] == None else i['qinq_svlan']['vid']
                            }
                        )
                        log_write(f'Найдена незарегистрированная ОНУ {onu} {onu_model} на ОЛТе {olt["hostname"]} {olt["ip_address"]}')

        return onu_list

    except TimeoutError:
        log_write(f'ОЛТ {olt["hostname"]} {olt["ip_address"]} не отвечает')
        return onu_list
    except RuntimeError:
        log_write(f'ОЛТ {olt["hostname"]} {olt["ip_address"]} не отвечает')
        return onu_list
    except ConnectionError:
        log_write(f'ОЛТ {olt["hostname"]} {olt["ip_address"]} не отвечает')
        return onu_list
    except:
        log_write(f'Неизвестная ошибка, OLT {olt["hostname"]} {olt["ip_address"]}')
        return onu_list