import sys,os,glob
from PIL import Image
fam,out=sys.argv[1],sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 3
fs=sorted(glob.glob('@RACINE@/idac150/ui/familles/%s/*.png'%fam))
cw=max(Image.open(f).width for f in fs); ch=max(Image.open(f).height for f in fs)
cell=(2*cw+20, ch+8); rows=(len(fs)+cols-1)//cols
c=Image.new('RGB',(cols*cell[0]+ (cols-1)*16, rows*cell[1]),(30,70,40))
for i,f in enumerate(fs):
    x=(i%cols)*(cell[0]+16); y=(i//cols)*cell[1]
    for j,p in enumerate(['@RACINE@/idac150/ui/in/'+os.path.basename(f),f]):
        im=Image.open(p).convert('RGBA'); b=Image.new('RGBA',im.size,(30,70,40,255)); b.alpha_composite(im); c.paste(b.convert('RGB'),(x+j*(cw+20),y))
c.save(out); print(c.size)
