import socket, concurrent.futures, ipaddress
net = ipaddress.ip_network("192.168.68.0/22")
def probe(ip):
    s = socket.socket(); s.settimeout(0.6)
    try:
        s.connect((str(ip), 5025))
        s.sendall(b"*IDN?\n")
        s.settimeout(1.5)
        r = s.recv(256)
        return (str(ip), r.decode(errors="replace").strip())
    except Exception:
        return None
    finally:
        s.close()
with concurrent.futures.ThreadPoolExecutor(256) as ex:
    for res in ex.map(probe, net.hosts()):
        if res: print(res)
