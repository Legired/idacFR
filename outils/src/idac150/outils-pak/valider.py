import json,shutil,glob,os,sys
os.chdir('@RACINE@/idac150/ui')
carte=json.load(open('carte.json',encoding='utf-8')); cv=json.load(open('carte-valide.json',encoding='utf-8'))
n=0
for fam in sys.argv[1:]:
  for f in glob.glob('familles/%s/*.png'%fam):
    b=os.path.basename(f); v=carte[b]
    shutil.copy(f,'valide/'+b); cv[b]=v[:-5] if v.endswith('.uexp') else v; n+=1
  open('familles-validees.txt','a',encoding='utf-8').write(fam+'\n')
json.dump(cv,open('carte-valide.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(n,len(cv))
