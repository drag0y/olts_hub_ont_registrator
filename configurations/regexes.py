class Regexes():
    '''
    Класс с регулярными выражениями для парсинга SNMP вывода
    '''
    def __init__(self, pon_type):
    
        if pon_type == 'gpon':
            self.RE_UNREGONT = r'(?P<portoid>\d{10}).(?P<onuid>\d+) = (.+: "|.+: )(?P<onu>(\S+ ){7}\S+|.+(?="))'
            self.RE_UNREGONTMODEL = r'(?P<portoid>\d{10}).\d+ = (.+: "|.+: )(?P<onu_model>(\S+ )+\S+|.+(?="))'
            self.RE_PONPORTS = r'(?P<portoid>\d{10}).+ "(?P<pontype>.+) (?P<ponport>\d+\/\d+\/\d+)'
            self.RE_FINDEMPTYINDEX = r'(?P<portoid>\d{10}).(?P<onuid>\d+)'
            self.RE_FINDSRVPORT = r'INTEGER: (?P<srvport>\d+)'

        elif pon_type == 'epon':
            self.RE_UNREGONT = r'(?P<portoid>\d{10}).(?P<onuid>\d+) = Hex-STRING: (?P<onu>(.+))'
            self.RE_UNREGONTMODEL = r'(?P<portoid>\d{10}).\d+ = (.+: "|.+: )(?P<onu_model>(\S+ )+\S+|.+(?="))'
            self.RE_PONPORTS = r'(?P<portoid>\d{10}).+ "(?P<pontype>.+) (?P<ponport>\d+\/\d+\/\d+)'
            self.RE_FINDEMPTYINDEX = r'(?P<portoid>\d{10}).(?P<onuid>\d+)'
            self.RE_FINDSRVPORT = r'INTEGER: (?P<srvport>\d+)'
            