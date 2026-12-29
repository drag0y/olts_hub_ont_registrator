import subprocess


def snmpwalk(host_ip, snmp_r, oid, timeout=5):
    '''
    Функция для получения данных по SNMP через snmpwalk
    '''
    cmd = [
        'snmpwalk',
        '-v2c',
        '-t', '2',
        '-r', '1',
        '-c', snmp_r,
        host_ip, oid,
    ]
#    print(cmd)
    try:
        process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        stdout, stderr = process.communicate(timeout=timeout)
#        print('STDOUT', stdout)
#        print('STDERR', stderr)
    except subprocess.TimeoutExpired:
        process.kill()
        process.communicate()
        raise TimeoutError(f'{host_ip} не отвечает')

    if process.returncode != 0:
        raise RuntimeError(f"{host_ip}: код {process.returncode}, {stderr.decode('utf-8', 'replace').strip()}")

    text = stdout.decode('utf-8', 'replace')
    if 'No Response' in text or 'Unknown host' in text:
        raise ConnectionError(text.strip())
    if 'No Such Object' in text or 'No Such Instance' in text:
        return []

    return [line for line in text.splitlines() if line.strip()]


def snmpset(host_ip, snmp_w, oid, timeout=5):
    '''
    Функция для конфигурации устройства по SNMP
    '''
    cmd = [
        'snmpset',
        '-v2c',
        '-t', '2',
        '-r', '1',
        '-c', snmp_w, 
        host_ip,
    ] + oid
#    print(cmd)

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        stdout, stderr = process.communicate(timeout=timeout)
#        print('STDOUT', stdout)
#        print('STDERR', stderr)
    except subprocess.TimeoutExpired:
        process.kill()
        process.communicate()
        raise TimeoutError(f'{host_ip} не отвечает')

    if process.returncode != 0:
        raise RuntimeError(f"{host_ip}: код {process.returncode}, {stderr.decode('utf-8', 'replace').strip()}")

    text = stdout.decode('utf-8', 'replace')
    if 'No Response' in text or 'Unknown host' in text:
        raise ConnectionError(text.strip())
    if 'No Such Object' in text or 'No Such Instance' in text:
        return []

    return [line for line in text.splitlines() if line.strip()]