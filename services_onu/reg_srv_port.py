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


def reg_srv_port():
    '''
    Функция для создания сервис портов
    '''
    pass