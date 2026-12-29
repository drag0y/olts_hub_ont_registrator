class OntConfigs():
    '''
    Конфигурации для ОНУ
    '''
    def __init__(self, pon_type):
        self.ONT_ROUTER = [
            'FD704',
        ]

        if pon_type == 'gpon':
            self.ONTAUTHMETHOD = '1'
            self.ONTMANAGEMENTMODE = '1'
            self.ONTENTRYSTATUS = '4'
            self.ONTLINEPROFNAME = 'lp_gpon' # Название линейного профиля для Gpon
            self.ONTSERVICEPROFNAME = 'sp_gpon' # Название сервисного профиля для Gpon

            self.HWEXTSRVFLOWPARA5 = '1'
            self.HWEXTSRVFLOWPARATYPE = '4'
            self.HWEXTSRVFLOWMULTISERVICETYPE = '1'
            self.HWEXTSRVFLOWTAGTRANSFORM2 = '2'
            self.HWEXTSRVFLOWTAGTRANSFORM3 = '3'
            self.HWEXTSRVFLOWROWSTATUS = '4'

        elif pon_type == 'epon':
            self.ONTAUTHMETHOD = '3'
            self.ONTMANAGEMENTMODE = '1'
            self.ONTENTRYSTATUS = '4'
            self.ONTLINEPROFNAME = 'lp_epon' # Название линейного профиля для Epon
            self.ONTSERVICEPROFNAME = 'sp_epon' # Название сервисного профиля для Epon

            self.HWEXTSRVFLOWPARA5 = '-1'
            self.HWEXTSRVFLOWPARATYPE = '6'
            self.HWEXTSRVFLOWMULTISERVICETYPE = '255'
            self.HWEXTSRVFLOWROWSTATUS = '4'
            self.HWEXTSRVFLOWTAGTRANSFORM = '4'
