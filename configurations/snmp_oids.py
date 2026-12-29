class SnmpOids():
    '''
    SNMP OIDы для поиска и регистрации ОНУ
    '''
    def __init__(self, pon_type):
        self.PONPORTS = '1.3.6.1.2.1.31.1.1.1.1' # Получить список портов
        self.HWEXTSRVFLOWINDEXNEXT = '1.3.6.1.4.1.2011.5.14.5.1' # Ищем свободный сервис порт

        self.HWEXTSRVFLOWPARA1 = '1.3.6.1.4.1.2011.5.14.5.2.1.2'
        self.HWEXTSRVFLOWPARA2 = '1.3.6.1.4.1.2011.5.14.5.2.1.3'
        self.HWEXTSRVFLOWPARA3 = '1.3.6.1.4.1.2011.5.14.5.2.1.4'
        self.HWEXTSRVFLOWPARA4 = '1.3.6.1.4.1.2011.5.14.5.2.1.5'
        self.HWEXTSRVFLOWPARA5 = '1.3.6.1.4.1.2011.5.14.5.2.1.6'
        self.HWEXTSRVFLOWPARATYPE = '1.3.6.1.4.1.2011.5.14.5.2.1.7'
        self.HWEXTSRVFLOWVLANID = '1.3.6.1.4.1.2011.5.14.5.2.1.8'
        self.HWEXTSRVFLOWMULTISERVICETYPE = '1.3.6.1.4.1.2011.5.14.5.2.1.11'
        self.HWEXTSRVFLOWMULTISERVICEUSERPARA = '1.3.6.1.4.1.2011.5.14.5.2.1.12'
        self.HWEXTSRVFLOWROWSTATUS = '1.3.6.1.4.1.2011.5.14.5.2.1.15'
#        self.HWEXTSRVFLOWINNERVLANID ='1.3.6.1.4.1.2011.5.14.5.2.1.16'
#        self.HWEXTSRVFLOWDESCINFO ='1.3.6.1.4.1.2011.5.14.5.2.1.17'
        self.HWEXTSRVFLOWTAGTRANSFORM = '1.3.6.1.4.1.2011.5.14.5.2.1.18'
        self.HWEXTSRVFLOWNNIINNERVLANID = '1.3.6.1.4.1.2011.5.14.5.2.1.25'
    
        if pon_type == 'gpon':
            self.UNREGONU = '1.3.6.1.4.1.2011.6.128.1.1.2.48.1.2' # Незареганые ОНУ
            self.UNREGONUMODEL = '1.3.6.1.4.1.2011.6.128.1.1.2.48.1.7' # Модель ОНУ

            self.ONTAUTHMETHOD = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.2'
            self.ONT = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.3'
            self.ONTMANAGEMENTMODE = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.6'
            self.ONTENTRYSTATUS = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.10'
            self.ONTLINEPROFNAME = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.7'
            self.ONTSERVICEPROFNAME = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.8'
            self.ONTDESC = '1.3.6.1.4.1.2011.6.128.1.1.2.43.1.9'

            self.ONTNATIVEVLAN = '1.3.6.1.4.1.2011.6.128.1.1.2.62.1.7' # Добавляем Нативный влан для ОНУ
            self.ONTPORTDHCP =   '1.3.6.1.4.1.2011.6.128.1.1.2.49.1'   # Для ОНУ роутеров делаем ipconfig

        elif pon_type == 'epon':
            self.UNREGONU = '1.3.6.1.4.1.2011.6.128.1.1.2.58.1.2' # Незареганые ОНУ
            #self.UNREGONUMODEL = '1.3.6.1.4.1.2011.6.128.1.1.2.58.1.12' # Модель ОНУ

            self.ONTAUTHMETHOD = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.2'
            self.ONT = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.3'
            self.ONTMANAGEMENTMODE = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.6'
            self.ONTENTRYSTATUS = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.10'
            self.ONTLINEPROFNAME = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.7'
            self.ONTSERVICEPROFNAME = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.8'
            self.ONTDESC = '1.3.6.1.4.1.2011.6.128.1.1.2.53.1.9'