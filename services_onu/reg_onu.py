import re
import time

from configurations.config import settings

from services.snmpwalk import snmpwalk, snmpset
from services.logger import log_write
from configurations.snmp_oids import SnmpOids
from configurations.regexes import Regexes
from configurations.ont_configs import OntConfigs


SNMP_R = settings.SNMP_R
SNMP_W = settings.SNMP_W


def reg_onu(olt):
    '''
    Функция для регистрации ОНУ
    '''
    result = []
    oids = SnmpOids(olt['pon_type'])
    re_s = Regexes(olt['pon_type'])
    cfg = OntConfigs(olt['pon_type'])
    onu_indexes = list(range(64)) if olt['pon_type'] == 'epon' else list(range(128))

    for i in olt['unregonu']:
        # Смотрим занятые ID на порту
        find_index = snmpwalk(
            host_ip=olt['ip_address'],
            snmp_r=SNMP_R,
            oid=f'{oids.ONTENTRYSTATUS}.{i["portoid"]}',
        )

        indexes = []
        for f in find_index:
            match_i = re.search(re_s.RE_FINDEMPTYINDEX, f)
            if match_i:
                indexes.append(int(match_i.group('onuid')))
            else:
                continue

        unique_indexes = list(set(onu_indexes) - set(indexes))

        if len(unique_indexes) == 0:
            msg_empty_index = f'Нет места на порту {i["pon_port"]}, ОЛТ {olt["hostname"]} {olt["ip_address"]}'
            log_write(msg_empty_index)
            result.append(msg_empty_index)
            continue
        else:
            # Берём первый свободный индекс для ОНУ
            onu_id = unique_indexes[0]
            REGISTRATIONONT_CMD = [
                f'{oids.ONTAUTHMETHOD}.{i["portoid"]}.{onu_id}', 'i', cfg.ONTAUTHMETHOD,
                f'{oids.ONT}.{i["portoid"]}.{onu_id}', 'x', i["onu"],
                f'{oids.ONTMANAGEMENTMODE}.{i["portoid"]}.{onu_id}', 'i', cfg.ONTMANAGEMENTMODE,
                f'{oids.ONTENTRYSTATUS}.{i["portoid"]}.{onu_id}', 'i', cfg.ONTENTRYSTATUS,
                f'{oids.ONTLINEPROFNAME}.{i["portoid"]}.{onu_id}', 's', cfg.ONTLINEPROFNAME,
                f'{oids.ONTSERVICEPROFNAME}.{i["portoid"]}.{onu_id}', 's', cfg.ONTSERVICEPROFNAME,
                f'{oids.ONTDESC}.{i["portoid"]}.{onu_id}', 's', f'AutoReg_{time.strftime("%Y.%m.%d_%H:%M:%S")}',
            ]

            try:
                msg_reg_onu = f'Не удалось зарегистрировать ОНУ {i["onu"]} {i["model"]} на ОЛТе {olt["hostname"]} {olt["ip_address"]}. Проверьте, нет ли такой ОНУ на ОЛте.'

                snmp_reg_onu = snmpset(
                    host_ip=olt['ip_address'],
                    snmp_w=SNMP_W,
                    oid=REGISTRATIONONT_CMD
                )

            except RuntimeError:
                log_write(msg_reg_onu)
                result.append(msg_reg_onu)
                continue

            if len(snmp_reg_onu) == 0:
                log_write(msg_reg_onu)
                result.append(msg_reg_onu)
                continue

            # Ждём 3 секунды, что бы ОЛТ успел отработать регистрацию
            time.sleep(3)
            

            if olt['pon_type'] == 'gpon':
                # Если модель ОНУ (Gpon) есть в списке ОНУ роутеров, то делаем конфиг 'ont ipconfig dhcp vlan'
                # Иначе обычный натив влан
                ETHCONFIG_CMD = [
                    f'{oids.ONTNATIVEVLAN}.{i["portoid"]}.{onu_id}.1', 'i', str(i['cvlan']),
                ]

                for r in cfg.ONT_ROUTER:
                    if r in i['model']:
                        ETHCONFIG_CMD = [
                            f'{oids.ONTPORTDHCP}.1.{i["portoid"]}.{onu_id}.0', 'i', '1',
                            f'{oids.ONTPORTDHCP}.8.{i["portoid"]}.{onu_id}.0', 'i', str(i['cvlan']),
                        ]
    
                snmpset(
                    host_ip=olt['ip_address'],
                    snmp_w=SNMP_W,
                    oid=ETHCONFIG_CMD
                )

                # Ищем свободный сервис порт
                srv_port = snmpwalk(
                    host_ip=olt['ip_address'],
                    snmp_r=SNMP_R,
                    oid=f'{oids.HWEXTSRVFLOWINDEXNEXT}',
                )
    
                match_srv_port = re.search(re_s.RE_FINDSRVPORT, srv_port[0])
                if match_srv_port:
                    srv_port = match_srv_port.group('srvport')
                else:
                    log_write(f'Не удалось найти сервис порт на ОЛТе {olt["hostname"]} {olt["ip_address"]}')
                    continue
    
                frameid, slotid, portid = i['pon_port'].split('/')
    
                if i['mode'] == 'tagged':
                    ADDSERVICEPORT_CMD = [
                        f'{oids.HWEXTSRVFLOWPARA1}.{srv_port}', 'i', frameid,
                        f'{oids.HWEXTSRVFLOWPARA2}.{srv_port}', 'i', slotid,
                        f'{oids.HWEXTSRVFLOWPARA3}.{srv_port}', 'i', portid,
                        f'{oids.HWEXTSRVFLOWPARA4}.{srv_port}', 'i', str(onu_id),
                        f'{oids.HWEXTSRVFLOWPARA5}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARA5,
                        f'{oids.HWEXTSRVFLOWPARATYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARATYPE,
                        f'{oids.HWEXTSRVFLOWVLANID}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWMULTISERVICETYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWMULTISERVICETYPE,
                        f'{oids.HWEXTSRVFLOWMULTISERVICEUSERPARA}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWTAGTRANSFORM}.{srv_port}', 'i', cfg.HWEXTSRVFLOWTAGTRANSFORM2,
                        f'{oids.HWEXTSRVFLOWROWSTATUS}.{srv_port}', 'i', cfg.HWEXTSRVFLOWROWSTATUS,
                    ]
                elif i['mode'] == 'q-in-q':
                    ADDSERVICEPORT_CMD = [
                        f'{oids.HWEXTSRVFLOWPARA1}.{srv_port}', 'i', frameid,
                        f'{oids.HWEXTSRVFLOWPARA2}.{srv_port}', 'i', slotid,
                        f'{oids.HWEXTSRVFLOWPARA3}.{srv_port}', 'i', portid,
                        f'{oids.HWEXTSRVFLOWPARA4}.{srv_port}', 'i', str(onu_id),
                        f'{oids.HWEXTSRVFLOWPARA5}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARA5,
                        f'{oids.HWEXTSRVFLOWPARATYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARATYPE,
                        f'{oids.HWEXTSRVFLOWVLANID}.{srv_port}', 'i', str(i['svlan']),
                        f'{oids.HWEXTSRVFLOWMULTISERVICETYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWMULTISERVICETYPE,
                        f'{oids.HWEXTSRVFLOWMULTISERVICEUSERPARA}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWNNIINNERVLANID}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWTAGTRANSFORM}.{srv_port}', 'i', cfg.HWEXTSRVFLOWTAGTRANSFORM3,
                        f'{oids.HWEXTSRVFLOWROWSTATUS}.{srv_port}', 'i', cfg.HWEXTSRVFLOWROWSTATUS,
                    ]
    
                snmp_reg_srv_port = snmpset(
                    host_ip=olt['ip_address'],
                    snmp_w=SNMP_W,
                    oid=ADDSERVICEPORT_CMD
                )
    
                if len(snmp_reg_srv_port) == 0:
                    msg_reg_srv = f'Не удалось создать сервис порт для ОНУ {i["onu"]} {i["model"]} на ОЛТе {olt["hostname"]} {olt["ip_address"]}\n'
                    log_write(msg_reg_srv)
                    result.append(msg_reg_srv)
                    continue
                
                msg_result = f'Зарегистрирована ОНУ {i["onu"]} {i["model"]} на ОЛТе {olt["hostname"]} {olt["ip_address"]}'
                log_write(msg_result)
                result.append(msg_result)

            elif olt['pon_type'] == 'epon':
                # Ищем свободный сервис порт
                srv_port = snmpwalk(
                    host_ip=olt['ip_address'],
                    snmp_r=SNMP_R,
                    oid=f'{oids.HWEXTSRVFLOWINDEXNEXT}',
                )
    
                match_srv_port = re.search(re_s.RE_FINDSRVPORT, srv_port[0])
                if match_srv_port:
                    srv_port = match_srv_port.group('srvport')
                else:
                    log_write(f'Не удалось найти сервис порт на ОЛТе {olt["hostname"]} {olt["ip_address"]}.')
                    continue
    
                frameid, slotid, portid = i['pon_port'].split('/')
    
                if i['mode'] == 'tagged':
                    ADDSERVICEPORT_CMD = [
                        f'{oids.HWEXTSRVFLOWPARA1}.{srv_port}', 'i', frameid,
                        f'{oids.HWEXTSRVFLOWPARA2}.{srv_port}', 'i', slotid,
                        f'{oids.HWEXTSRVFLOWPARA3}.{srv_port}', 'i', portid,
                        f'{oids.HWEXTSRVFLOWPARA4}.{srv_port}', 'i', str(onu_id),
                        f'{oids.HWEXTSRVFLOWPARA5}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARA5,
                        f'{oids.HWEXTSRVFLOWPARATYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARATYPE,
                        f'{oids.HWEXTSRVFLOWVLANID}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWMULTISERVICETYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWMULTISERVICETYPE,
                        f'{oids.HWEXTSRVFLOWROWSTATUS}.{srv_port}', 'i', cfg.HWEXTSRVFLOWROWSTATUS,
                    ]
                elif i['mode'] == 'q-in-q':
                    ADDSERVICEPORT_CMD = [
                        f'{oids.HWEXTSRVFLOWPARA1}.{srv_port}', 'i', frameid,
                        f'{oids.HWEXTSRVFLOWPARA2}.{srv_port}', 'i', slotid,
                        f'{oids.HWEXTSRVFLOWPARA3}.{srv_port}', 'i', portid,
                        f'{oids.HWEXTSRVFLOWPARA4}.{srv_port}', 'i', str(onu_id),
                        f'{oids.HWEXTSRVFLOWPARA5}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARA5,
                        f'{oids.HWEXTSRVFLOWPARATYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWPARATYPE,
                        f'{oids.HWEXTSRVFLOWVLANID}.{srv_port}', 'i', str(i['svlan']),
                        f'{oids.HWEXTSRVFLOWMULTISERVICETYPE}.{srv_port}', 'i', cfg.HWEXTSRVFLOWMULTISERVICETYPE,
                        f'{oids.HWEXTSRVFLOWNNIINNERVLANID}.{srv_port}', 'i', str(i['cvlan']),
                        f'{oids.HWEXTSRVFLOWTAGTRANSFORM}.{srv_port}', 'i', cfg.HWEXTSRVFLOWTAGTRANSFORM,
                        f'{oids.HWEXTSRVFLOWROWSTATUS}.{srv_port}', 'i', cfg.HWEXTSRVFLOWROWSTATUS,
                    ]
    
                snmp_reg_srv_port = snmpset(
                    host_ip=olt['ip_address'],
                    snmp_w=SNMP_W,
                    oid=ADDSERVICEPORT_CMD
                )
    
                if len(snmp_reg_srv_port) == 0:
                    msg_reg_srv = f'Не удалось создать сервис порт для ОНУ {i["onu"]} на ОЛТе {olt["hostname"]} {olt["ip_address"]}'
                    log_write(msg_reg_srv)
                    result.append(msg_reg_srv)
                    continue
    
                msg_result = f'Зарегистрирована ОНУ {i["onu"]} на ОЛТе {olt["hostname"]} {olt["ip_address"]}'
                log_write(msg_result)
                result.append(msg_result)

    return {'ok': True, 'msg': result}