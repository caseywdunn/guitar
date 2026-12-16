import socket, sys, time
HOST="192.168.68.92"; PORT=5025
class SDS:
    def __init__(self, host=HOST):
        self.s=socket.create_connection((host,PORT),timeout=5)
    def write(self,c): self.s.sendall((c+"\n").encode())
    def query(self,c,timeout=5):
        self.write(c); self.s.settimeout(timeout)
        buf=b""
        while not buf.endswith(b"\n"):
            d=self.s.recv(65536)
            if not d: break
            buf+=d
        return buf.decode(errors="replace").strip()
    def query_raw(self,c,timeout=15):
        self.write(c); self.s.settimeout(timeout)
        buf=b""; last=time.time()
        while True:
            try:
                d=self.s.recv(1<<20)
                if not d: break
                buf+=d; last=time.time()
            except socket.timeout:
                break
            if len(buf)>0 and time.time()-last>1: break
            self.s.settimeout(1.0)
        return buf
    def close(self): self.s.close()
if __name__=="__main__":
    d=SDS()
    for c in sys.argv[1:]:
        if c.endswith("?"): print(c,"->",d.query(c))
        else: d.write(c); print(c,"sent")
