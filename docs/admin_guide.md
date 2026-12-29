## Подготовка NetBox

Для работы программы, необходимо добавить нужные ОЛТы в НетБокс, а так же добавить данные о портах.  

<div align="center">
  <img src="/docs/images/nb_olts.jpg" width="600" alt="olts nb" />
</div>

ОЛТы должны быть помечены тегами, Epon и Gpon. Это важное разделение, т.к. SNMP OIDы у них отличаются.  

У ОЛТа должна быть добавлена платформа. Платформа может быть записана в любом формате, главное, что бы в платформе было слово "huawei", по нему скрипт отсеивает ОЛТы других вендоров.  

Ниже показаны варианты настройки PON портов. В зависимости от их настроек будут настраиваться ОНУ.

<div align="center">
  <img src="/docs/images/ports_qinq.jpg" width="600" alt="ports qinq" />
</div>

<div align="center">
  <img src="/docs/images/ports_tag.jpg" width="600" alt="ports tag" />
</div>

Если абонентский влан (CVLAN) разворачивается из QinQ, то режим порта выбираем QinQ, сервисный влан (SVLAN) выбираем влан, который разворачиваем, в НетБоксе такой влан создаётся с ролью Q-in-Q как "Служба". Иначе его нельзя будет выбрать в настройках порта. Абонентский влан (CVLAN) ставим не тегированым. При таких настройка на ОЛТе зарегистрируется ОНУ с такой конфигурацией.  

<div align="center">
  <img src="/docs/images/gpon_native_qinq.jpg" width="600" alt="gpon native qinq" />
</div>

В данном примере у нас S-VLAN 123 и C-VLAN 102, влан 102 будет подан абоненту без тега.  
В зависимости от модели ОНУ, можно подать влан как native или как ipconfig dhcp, такая команда нужна для ОНУ роутера.  
Конкретно в примере показано с настройкой порта как тегированного. Но с QinQ так же будет работать. 

<div align="center">
  <img src="/docs/images/gpon_onu_router.jpg" width="600" alt="gpon onu router" />
</div>

Модели для настройки ОНУ роутера прописываются в списке, в файле __configurations/ont_configs.py__

```
self.ONT_ROUTER = [
            'FD704',
        ]
```
ОНУ, у которой в названии модели будет "FD704", будет настроена как роутер. Это поведение можно менять, добавляя или удаляя модель из списка.  
Реализовано только для Gpon.
В этом же файле __configurations/ont_configs.py__ прописываются названия сервисного и линейного профиля.  
Замените названия на те которые прописаны на ОЛТах.  

```
self.ONTLINEPROFNAME = 'lp_gpon' # Название линейного профиля для Gpon
self.ONTSERVICEPROFNAME = 'sp_gpon' # Название сервисного профиля для Gpon
```

```
self.ONTLINEPROFNAME = 'lp_epon' # Название линейного профиля для Epon
self.ONTSERVICEPROFNAME = 'sp_epon' # Название сервисного профиля для Epon
```

Для Epon проверка модели ОНУ не реализована. Для Epon все ОНУ будут работать как обычные ОНУ, а не роутеры.  

Пример конфигурации Epon ОНУ.  

<div align="center">
  <img src="/docs/images/epon_cvlan_untagged.jpg" width="600" alt="epon untagged vlan" />
</div>

Epon ОНУ c QinQ вланом будет настроена так:  

```
service-port 0 vlan 123 epon 0/1/1 ont 0 tag-transform add-double inner-vlan 101
```

## Регистрация ОНУ

На странице http://your_ip:5001/docs#/ будет доступен API.  

<div align="center">
  <img src="/docs/images/api_handlers.jpg" width="600" alt="api handlers" />
</div>

По ссылке /api/registrator/unregonu можно посмотреть не зарегистрированные ОНУ.  
По ссылке /api/registrator/registration_unregonu будет запущен процесс регистрации. Эта "ручка" работает с токеном, который указывали в __SELF_TOKEN__.

<div align="center">
  <img src="/docs/images/registration_response.jpg" width="600" alt="registration response" />
</div>

Запустить регистрацию можно так:  

```
curl -X POST http://your_ip:5001/api/registrator/registration_unregonu \
  -H "Authorization: Bearer your_token" \
  -H "Content-Type: application/json" \
```

Данную команду можно добавить в __cron__, и в определённый интервал времени будет происходить регистрация ОНУ.

По ссылке /api/logging/read_logs можно посмотреть логи.  

## Dashboard
По ссылке http://your_ip:5001/ будет доступен Dashboard который мониторит работу скрипта регистрации.  

<div align="center">
  <img src="/docs/images/main_dashboard.jpg" width="600" alt="main dashboard" />
</div>

<div align="center">
  <img src="/docs/images/registration_logs.jpg" width="600" alt="registration logs" />
</div>

В Дашборде отображаются найденные не зарегистрированные ОНУ и логи.  
Управлять запуском регистрации из Дашборда нельзя.  
