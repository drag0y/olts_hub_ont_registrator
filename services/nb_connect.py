import requests

from configurations.config import settings


NB_URL = settings.NB_URL
NB_TOKEN = settings.NB_TOKEN.get_secret_value()


def get_nb(URL):
    '''
    Функция делает GET запрос на API NetBox
    '''
    HEADERS = {
    "Authorization": f'Token {NB_TOKEN}',
    }
    
    try:
        response = requests.get(str(NB_URL)+URL, headers=HEADERS, verify=False, timeout=(3, 10))
        result = response.json()

        return {'ok': True, 'results': result['results']}
    
    except requests.exceptions.ConnectTimeout:
        return {'ok': False, 'msg': 'Не удалось подключиться к NetBox', 'results': []}
    
    except KeyError:
        return {'ok': False, 'msg': result['detail'], 'results': []}
