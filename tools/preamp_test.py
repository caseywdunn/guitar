"""Tillman preamp characterization: SDG1032X -> preamp -> SDS1202X-E.
Scope C1 = preamp input (10X probe), C2 = preamp output (direct, 1X)."""
import sys, time, math, json
import numpy as np
from sds import SDS

GEN="192.168.68.87"; SCOPE="192.168.68.92"

def f(x):  # parse scope numeric reply, handles units like "1.23E+00V" or "****"
    x=x.strip()
    for tok in x.split(","):
        pass
    try: return float(x.rstrip("VSHzsdeg%"))
    except: return float("nan")

class Rig:
    def __init__(self):
        self.g=SDS(GEN); self.s=SDS(SCOPE)
        for inst in (self.s, self.g):
            def mk(_w):
                def paced(c): _w(c); time.sleep(0.15)
                return paced
            inst.write=mk(inst.write)
        self.s.write("CHDR OFF")
    # ---- generator ----
    def gen_setup(self, freq=1000, vpp=0.2, out=False):
        g=self.g
        g.write("C1:OUTP LOAD,HZ")
        g.write(f"C1:BSWV WVTP,SINE,FRQ,{freq},AMP,{vpp},OFST,0,PHSE,0")
        self.gen_out(out)
    def gen(self, freq=None, vpp=None):
        if freq is not None: self.g.write(f"C1:BSWV FRQ,{freq}")
        if vpp is not None: self.g.write(f"C1:BSWV AMP,{vpp}")
    def gen_out(self, on):
        for _ in range(3):
            self.g.write(f"C1:OUTP {'ON' if on else 'OFF'}"); time.sleep(0.3)
            if ("ON" if on else "OFF") in self.g.query("C1:OUTP?").split(",")[0]: return
        raise RuntimeError("generator output did not switch")
    # ---- scope ----
    def scope_setup(self):
        s=self.s
        s.write("C1:TRA ON"); s.write("C2:TRA ON")
        s.write("C1:ATTN 10"); s.write("C2:ATTN 1")
        s.write("C1:CPL D1M"); s.write("C2:CPL D1M")
        s.write("C1:OFST 0"); s.write("C2:OFST 0")
        s.write("TRSE EDGE,SR,C1,HT,OFF"); s.write("C1:TRLV 0"); s.write("TRMD AUTO")
        s.write("BWL C1,ON"); s.write("BWL C2,ON")   # 20 MHz limit, less noise
        s.write("ACQW SAMPLING"); s.write("MSIZ 70K")
    def tdiv_for(self, freq, cycles=5):
        want=cycles/freq/14
        steps=[1e-9*m*10**e for e in range(0,10) for m in (1,2,5)]
        return min(steps,key=lambda x:abs(math.log(x/want)))
    def autoscale(self, freq, cycles=5):
        s=self.s
        s.write(f"TDIV {self.tdiv_for(freq,cycles)}")
        for ch in ("C1","C2"):
            s.write(f"{ch}:VDIV 2")
        time.sleep(0.4); self.s.write("CLSW"); time.sleep(0.6)
        for ch in ("C1","C2"):
            pk=self.meas(ch,"PKPK")
            if not math.isnan(pk) and pk>0:
                steps=[1e-3*m*10**e for e in range(0,4) for m in (1,2,5)]
                want=pk/6
                v=min([x for x in steps if x>=want] or [steps[-1]])
                s.write(f"{ch}:VDIV {v}")
        time.sleep(0.4)
    def meas(self, ch, kind):
        r=self.s.query(f"{ch}:PAVA? {kind}")
        # reply like "PKPK,1.23E+00V" with CHDR OFF
        try: return float(r.split(",")[-1].rstrip("VSHzsdeg%"))
        except: return float("nan")
    def dc(self, ch):  # mean level
        return self.meas(ch,"MEAN")
    def waveform(self, ch):
        s=self.s
        vdiv=float(s.query(f"{ch}:VDIV?")); ofst=float(s.query(f"{ch}:OFST?"))
        sara=float(s.query("SARA?"))
        s.write("WFSU SP,0,NP,0,FP,0")
        raw=s.query_raw(f"{ch}:WF? DAT2")
        i=raw.find(b"#9"); n=int(raw[i+2:i+11]); data=raw[i+11:i+11+n]
        codes=np.frombuffer(data,dtype=np.int8).astype(float)
        return np.arange(len(codes))/sara, codes*(vdiv/25.0)-ofst
    def screenshot(self, path):
        bmp=self.s.query_raw("SCDP"); open(path,"wb").write(bmp)
    def close(self): self.g.close(); self.s.close()

def sine_fit(t, v, freq):
    """Least-squares amplitude/phase at freq. Returns (amp_peak, phase_deg, dc)."""
    w=2*math.pi*freq
    A=np.column_stack([np.sin(w*t),np.cos(w*t),np.ones_like(t)])
    x,*_=np.linalg.lstsq(A,v,rcond=None)
    return math.hypot(x[0],x[1]), math.degrees(math.atan2(x[1],x[0])), x[2]

def thd(t, v, freq, nh=10):
    """THD from LS fit of harmonics (robust to short records)."""
    w=2*math.pi*freq
    cols=[]
    for k in range(1,nh+1): cols+= [np.sin(k*w*t),np.cos(k*w*t)]
    cols.append(np.ones_like(t))
    A=np.column_stack(cols); x,*_=np.linalg.lstsq(A,v,rcond=None)
    amps=[math.hypot(x[2*i],x[2*i+1]) for i in range(nh)]
    return math.sqrt(sum(a*a for a in amps[1:]))/amps[0]*100, amps

if __name__=="__main__":
    r=Rig()
    cmd=sys.argv[1] if len(sys.argv)>1 else "setup"
    if cmd=="setup":
        r.gen_setup(1000,0.2,out=False); r.scope_setup(); r.autoscale(1000)
        print("gen:",r.g.query("C1:BSWV?")); print("gen out:",r.g.query("C1:OUTP?"))
        for q in ["C1:ATTN?","C2:ATTN?","C1:CPL?","C2:CPL?","TDIV?","TRMD?","C1:VDIV?","C2:VDIV?"]:
            print(q,r.s.query(q))
    elif cmd=="bias":
        # C1 probe on drain, generator off. Read DC.
        r.gen_out(False); r.s.write("C1:VDIV 2"); r.s.write("C1:OFST -4"); r.s.write("TDIV 0.005"); time.sleep(1)
        print("C1 mean (V):", r.meas("C1","MEAN"), " pkpk:", r.meas("C1","PKPK"))
        r.s.write("C1:OFST 0")
    elif cmd=="gain":
        vpp=float(sys.argv[2]) if len(sys.argv)>2 else 0.2
        r.gen_setup(1000,vpp,out=True); time.sleep(0.5); r.autoscale(1000); time.sleep(0.5)
        t,v1=r.waveform("C1"); t,v2=r.waveform("C2")
        a1,p1,d1=sine_fit(t,v1,1000); a2,p2,d2=sine_fit(t,v2,1000)
        print(f"in {2*a1*1e3:.1f} mVpp  out {2*a2*1e3:.1f} mVpp  gain {a2/a1:.3f} ({20*math.log10(a2/a1):.2f} dB)  phase {((p2-p1+180)%360)-180:.1f} deg  out DC {d2*1e3:.1f} mV")
        r.screenshot("gain1k.bmp")
    elif cmd=="sweep":
        vpp=float(sys.argv[2]) if len(sys.argv)>2 else 0.2
        freqs=[20,30,50,70,100,150,200,300,500,700,1000,1500,2000,3000,5000,7000,10000,15000,20000,30000,50000]
        r.gen_setup(1000,vpp,out=True); rows=[]
        for fr in freqs:
            r.gen(freq=fr); r.autoscale(fr); time.sleep(0.3)
            t,v1=r.waveform("C1"); t,v2=r.waveform("C2")
            a1,p1,_=sine_fit(t,v1,fr); a2,p2,_=sine_fit(t,v2,fr)
            g=a2/a1; ph=((p2-p1+180)%360)-180
            rows.append((fr,2*a1,2*a2,g,20*math.log10(g),ph)); print(f"{fr:>6} Hz  in {2*a1*1e3:7.1f} mVpp  out {2*a2*1e3:7.1f} mVpp  {20*math.log10(g):6.2f} dB  {ph:7.1f} deg",flush=True)
        json.dump(rows,open("sweep.json","w"))
    elif cmd=="headroom":
        r.gen_setup(1000,0.1,out=True); rows=[]
        for vpp in [0.1,0.2,0.5,0.8,1.0,1.5,2.0,2.5,3.0,3.5,4.0]:
            r.gen(vpp=vpp); r.autoscale(1000); time.sleep(0.3)
            t,v1=r.waveform("C1"); t,v2=r.waveform("C2")
            a1,_,_=sine_fit(t,v1,1000); a2,_,_=sine_fit(t,v2,1000)
            th,_=thd(t,v2,1000)
            rows.append((vpp,2*a1,2*a2,a2/a1,th,v2.max(),v2.min()))
            print(f"set {vpp:4.1f}  in {2*a1:5.3f} Vpp  out {2*a2:5.3f} Vpp  gain {a2/a1:5.3f}  THD {th:5.2f}%  out max {v2.max():+.2f} min {v2.min():+.2f}",flush=True)
        json.dump(rows,open("headroom.json","w"))
    elif cmd=="thd":
        for vpp in [0.2,1.0,2.0]:
            r.gen_setup(1000,vpp,out=True); r.autoscale(1000,cycles=20); time.sleep(0.3)
            t,v2=r.waveform("C2"); th,amps=thd(t,v2,1000)
            print(f"in {vpp} Vpp: THD {th:.3f}%  harmonics dB rel: "+" ".join(f"H{k+1}:{20*math.log10(a/amps[0]):.1f}" for k,a in enumerate(amps[:6])))
    elif cmd=="noise":
        r.gen_setup(1000,0.002,out=True); r.s.write("C2:VDIV 0.002"); r.s.write("TDIV 0.002"); r.s.write("BWL C2,ON"); time.sleep(1.5)
        t,v2=r.waveform("C2"); a,_,_=sine_fit(t,v2,1000)
        resid=v2-np.mean(v2); print(f"output RMS {np.std(resid)*1e6:.0f} uV  pkpk {np.ptp(v2)*1e3:.2f} mV  (incl. 1kHz residual {2*a*1e3:.2f} mVpp)")
        r.screenshot("noise.bmp")
    elif cmd=="zout":
        rl=float(sys.argv[2]) if len(sys.argv)>2 else 10000
        r.gen_setup(1000,0.5,out=True); r.autoscale(1000); time.sleep(0.3)
        t,v2=r.waveform("C2"); a,_,_=sine_fit(t,v2,1000)
        print(f"output now: {2*a*1e3:.1f} mVpp. Now attach the {rl:.0f} ohm load and press Enter."); input()
        r.autoscale(1000); time.sleep(0.3); t,v2=r.waveform("C2"); b,_,_=sine_fit(t,v2,1000)
        print(f"loaded: {2*b*1e3:.1f} mVpp  -> Zout = {rl*(a/b-1):.0f} ohm")
    elif cmd=="off":
        r.gen_out(False); print("gen off")
    r.close()
