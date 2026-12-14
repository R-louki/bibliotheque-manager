import json
src=open('cards2.py',encoding='utf-8-sig').read().split('font = base64')[0]
g={}; exec(compile(src,'c','exec'),g)
AR = {0:"المقدمة",1:"الإيمان",2:"الطهارة",4:"الصلاة",11:"الجنائز",25:"الوصية",34:"الصيد والذبائح وما يؤكل من الحيوان",45:"البر والصلة والآداب",46:"القدر",53:"الجنة وصفة نعيمها وأهلها",55:"الزهد والرقائق"}
cards=[]
for r in g['rows']:
    i,theme,sn,hs,qv,txt,tf,h,m,nh=r
    src=g['C'][i-1][4]; hh=h[0]; ref=hh['reference']
    if src=='B': cite="صحيح البخاري، حديث رقم %s" % hh['hadithnumber']
    elif ref['book']==0: cite="صحيح مسلم، كتاب الذكر والدعاء والتوبة والاستغفار"
    else: cite="صحيح مسلم، كتاب %s، رقم الحديث في الكتاب %s" % (AR[ref['book']], ref['hadith'])
    t=m[0].replace('\u200f',' ').strip()
    cards.append({"i":i,"th":theme,"s":sn,"h":hs,"q":qv,"ht":t,"hc":cite})
    if src=='M' and ref['book']==0: print('INTRO',i,theme,t[:80])
json.dump({"v":1,"cards":cards},open('tamal.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import os; print(len(cards),'cartes',os.path.getsize('tamal.json'),'octets')
print(cards[0])
