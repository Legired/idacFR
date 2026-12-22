import sys,re,json; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0,r"@RACINE@/idac150/outils-pak")
from pak import Pak
p=Pak('@JEU@/2.10/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
def zstr(d,i,u16):
    if u16:
        j=i
        while d[j:j+2]!=b'\0\0': j+=2
        return d[i:j].decode('utf-16le'), j+2
    j=d.index(b'\0',i); return d[i:j].decode('latin1'), j+1
out=[]
L=[n for n in p.ents if n.endswith('.uexp') and '/IND/' in n and ('/UI/' in n or 'Blueprint' in n)]
for n in L:
    d=p.get(n); i=d.find(b'\x29\x01')
    while i>=0:
        try:
            k=i+2; t=d[k]
            if t in (0x1f,0x34):
                src,k=zstr(d,k+1,t==0x34); t2=d[k]
                if t2 in (0x1f,0x34):
                    key,k=zstr(d,k+1,t2==0x34); t3=d[k]
                    if t3 in (0x1f,0x34):
                        ns,k=zstr(d,k+1,t3==0x34)
                        out.append([ns,key,src,n])
        except Exception: pass
        i=d.find(b'\x29\x01',i+1)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(L),len(out))
