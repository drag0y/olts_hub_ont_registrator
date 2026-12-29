<div align="center">
  <img src="/docs/images/logo.png" width="250" alt="ONT Registrator logo" />
  <p><strong>ONT Huawei Registrator</strong></p>
</div>

##  v1.0

Программа для автоматической регистрации ONT/ONU на ОЛТах Huawei MA5800/5600.  
Работает в связке с NetBox.  

Принцип работы:  
Программа получает список ОЛТов из НетБокса, и по SNMP проверяет, есть ли на них незарегистрированные ОНУ.  
Если такие ОНУ есть, то берёт из НетБокса данные о порте, а именно влан (доступны варианты native влана, и q-in-q), и далее регистрирует ОНУ на ОЛТе, так же по SNMP.  

<div align="center">
<img src="./docs/images/main_dashboard.jpg" width="600" alt="main_dashboard">
<br>
<img src="./docs/images/api_handlers.jpg" width="600" alt="api_handlers">
</div>

Запуск поиска и регистрации происходит по API ручке.  
Можно добавить в __cron__ запуск __curl__, например, что бы раз в 5 минут срабатывал поиск с регистрацией.  

Dashboard выполняет функцию мониторинга, в котором отображается список найденных ОНУ. И в логах происходившие с этими ОНУ действия.

#### [Инструкция по установке](docs/install.md)
#### [Инструкция администратора](docs/admin_guide.md)

#### По любым вопросам можно писать на oltshub@gmail.com
#### [Программа для мониторинга ОНУ](https://github.com/drag0y/olts_hub)