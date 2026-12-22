import sys,re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0,'.')
from pak import Pak
P='@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak'
p=Pak(P)
for n in sys.argv[2:]:
    d=p.get(n); print('==',n,len(d))
    k=0
    for m in re.finditer(rb'[\x01-\xff]\xff\xff\xff', d):  # negative int32 length => utf16 FString
        L=-int.from_bytes(d[m.start():m.start()+4],'little',signed=True)
        if 1<L<400:
            s=d[m.start()+4:m.start()+4+2*L]
            try: t=s[:-2].decode('utf-16le')
            except: continue
            if s[-2:]!=b'\0\0': continue
            print(hex(m.start()), d[m.start()-24:m.start()].hex(), repr(t)); k+=1
            if k>=int(sys.argv[1]): break
