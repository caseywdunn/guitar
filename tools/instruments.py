"""Find the bench instruments on the LAN. Both are on DHCP and move.

addresses() returns {'scope': ip, 'gen': ip}. It tries the addresses that
worked last time (cached in tools/.instruments.json), then scans the subnet
for anything answering *IDN? on the SCPI port. GEN and SCOPE in the
environment override both.
"""
import os, json, socket, ipaddress, concurrent.futures

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.instruments.json')
NET = ipaddress.ip_network('192.168.68.0/22')
KINDS = {'SDS': 'scope', 'SDG': 'gen'}


def idn(ip, timeout=0.6):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect((str(ip), 5025))
        s.sendall(b'*IDN?\n')
        s.settimeout(1.5)
        return s.recv(256).decode(errors='replace').strip()
    except Exception:
        return None
    finally:
        s.close()


def kind(reply):
    for tag, k in KINDS.items():
        if reply and ',' + tag in reply:
            return k


def addresses():
    found = {}
    try:
        for k, ip in json.load(open(CACHE)).items():
            if kind(idn(ip, 1.5)) == k:
                found[k] = ip
    except Exception:
        pass
    if len(found) < 2:
        with concurrent.futures.ThreadPoolExecutor(256) as ex:
            hosts = list(NET.hosts())
            for ip, reply in zip(hosts, ex.map(idn, hosts)):
                if kind(reply):
                    found[kind(reply)] = str(ip)
        json.dump(found, open(CACHE, 'w'))
    for k, env in (('gen', 'GEN'), ('scope', 'SCOPE')):
        if os.environ.get(env):
            found[k] = os.environ[env]
    missing = [k for k in ('scope', 'gen') if k not in found]
    if missing:
        raise SystemExit('not found on the network: ' + ', '.join(missing))
    return found


if __name__ == '__main__':
    print(addresses())
