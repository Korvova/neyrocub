import json,sys,os,math
P=sys.argv[1]
def dump(n,o): json.dump(o,open(os.path.join(P,n),'w',encoding='utf8'),ensure_ascii=False,indent=1)
G="#25c463";B="#2a8cff";O="#ff9a1f"
HOOD=["hood_back","hood_top","hood_front","hood_left","hood_right","corner_a","corner_b","hood_handle","magnet_a","door_key","leaf_a","leaf_b","hood_bar_out","hood_bar_in","corner_c","corner_d","front_plate","hood_latch"]+[f"front_screw_{k}" for k in range(4)]+[f"hood_bolt_{k}" for k in range(7)]+[f"hood_nut_{k}" for k in range(7)]

Gs="#25c463"
def tab(fn,title,about,read):
    fl=[]
    fl.append({"path":["if(t < 0.4, -166 - 325 * t, if(t < 0.8, -296, -296 + 90 * (t - 0.8)))","if(t < 0.4, 130, if(t < 0.8, 130 - 325 * (t - 0.4), 0))","65 + 3 * (u - 0.5)"],"lines":4,"speed":150,"color":G})
    py="(mod(floor(u * 23.99), 6) - 2.5) * 9.6";pz="(floor(floor(u * 23.99) / 6) - 1.5) * 11"
    fl.append({"path":["-251 + 175 * t",f"min(1, t * 175 / 150) * {py}",f"65 + min(1, t * 175 / 150) * {pz}"],"lines":24,"speed":150,"color":G})
    gy="mod(floor(u * 14.99), 5)";gz="(floor(floor(u * 14.99) / 5) - 1) * 13"
    y0=f"(-22 + 4.6 * {gy})"
    fl.append({"path":[f"if(t < 0.6, -76 + (88.5 + {y0}) * t / 0.6, {y0} + 12.5)",f"if(t < 0.6, {y0}, {y0} + (24 - {y0}) * (t - 0.6) / 0.4)",f"65 + {gz}"],"lines":15,"speed":150,"color":G})
    y1=f"(3 + 4.6 * {gy})"
    if not read:
        fl.append({"path":["-76 + 100 * t",y1,f"65 + {gz}"],"lines":15,"speed":150,"color":O})
    else:
        fl.append({"path":["if(t < 0.4, 225 * t, 90 + 220 * (t - 0.4))",f"if(t < 0.4, {y1}, {y1} + (12.5 - {y1}) * (t - 0.4) * 220 / 150)",f"65 + {gz} * if(t < 0.4, 1, 1 - (t - 0.4) * 220 / 150)"],"lines":15,"speed":150,"color":O})
    rows=[{"name":"Свет слова","value":"в куб сбоку","parts":["word_mirror"],"color":"green","label":True},
      {"name":"Куб","value":"запоминает узор" if not read else "светит ответом","parts":["cube"],"color":"#f2a51e","label":True}]
    rows+=[{"name":"Экран","value":"слово и веса","parts":["screen"],"label":True}] if not read else [{"name":"Камера","value":"ловит ответ","parts":["camera"],"color":"blue","label":True}]
    dump(fn+'.tab.txt',{"title":title,"about":about,"show":"model","format":"3.154",
     "headline":"Светят слово и веса" if not read else "Светит только слово",
     "note":"Весь свет зелёный. Оранжевым показаны веса." if not read else "Весь свет зелёный. Оранжевым показан ответ куба.",
     "look":[0.55,-1,1.1],"hide":HOOD,"faint":["screen_stand","col_stand","l1_stand","cube_clamp","word_stand","cube","diffuser"],
     "let":{"shutter_turn":"70"},"rows":rows,"flows":fl})
tab('zapis','Запись','Как слово и веса записываются в куб',False)
tab('schityvanie','Считывание','Как куб отвечает на слово',True)
# ---------------- Try it
def tube(pts,d,**k): return dict({"tube":[list(p) for p in pts],"d":d,"finish":"glow","ghost":True},**k)
g="#39ff7a"
main=[tube([(-166,130,65),(-296,130,65)],6,color=g),tube([(-296,130,65),(-296,0,65)],6,color=g),tube([(-296,0,65),(-278,0,65)],6,color=g)]
halo=[tube([(-250,0,65),(-104,0,65)],[2,60],color=g),tube([(-96,0,65),(-84,0,65)],60,color=g)]
def flash(ws,ans):
    s=[]
    for y,h in ws: s+=[tube([(-74,y,65+h),(y+12,y,65+h)],3,color=g),tube([(y+12.5,y+1,65+h),(y+12.5,-1.2,65+h)],3,color=g)]
    s.append({"box":[30,28,36],"at":[0,15,65],"color":"#ffe08a","finish":"glow","ghost":True})
    for y,h in ans: s+=[tube([(27,y,65+h),(82,y,65+h)],3,color=g),tube([(99,12.5+(y-12.5)*.94,65+h*.94),(219,12.5+(y-12.5)*.14,65+h*.14)],3,color=g)]
    return s
props={"beam":{"on":"base","at":[0,0,0],"opacity":0,"shapes":main},"halo":{"on":"base","at":[0,0,0],"opacity":0,"shapes":halo}}
for i,(a_,b_) in enumerate([([(-20,8),(-9,-10)],[(5,10),(14,-4),(20,12)]),([(-16,-6),(-6,12)],[(8,-12),(17,6)]),([(-22,-12),(-12,3)],[(4,2),(11,14),(22,-8)])]): props[f"flash{i}"]={"on":"base","at":[0,0,0],"opacity":0,"shapes":flash(a_,b_)}
props["monitor"]={"at":[-215,-320,0],"turn":[0,0,18],"grams":"2 kg","material":"ABS","shapes":[
 {"box":[230,150,8],"at":[0,30,118],"turn":[78,0,0],"round":4,"color":"#20242a"},
 {"box":[214,134,1],"at":[0,25.9,118.9],"turn":[78,0,0],"color":"#eef4ee"},
 {"box":[120,90,8],"at":[0,30,4],"round":3,"color":"#20242a"},{"box":[30,8,60],"at":[0,40,34],"color":"#20242a"}]}
def label(txt,dz,ink,op): return {"on":"monitor","at":[0,0,0],"opacity":op,"shapes":[{"box":[200,30,0.6],"at":[0,24.6+dz*0.2126,119.2+dz],"turn":[78,0,0],"color":"#eef4ee","ink":ink,"text":txt,"ghost":True}]}
props["ask"]=label("Привет! Как дела?",38,"#20242a",1)
for i,s in enumerate(["Хорошо,","Хорошо, а у","Хорошо, а у тебя?"]): props[f"say{i}"]=label(s,-6,"#12803c",0)
st=[];t=0.4
for n in HOOD[:5]: st.append({"t":0,"for":0.05,"change":n,"opacity":0.15,"color":"#ffe2c0"})
st.append({"t":t,"for":0.4,"drive":"shutter_turn","to":70,"button":"Спросить куб"})
for i in range(3): st.append({"t":t,"for":0.05,"change":f"say{i}","opacity":0})
st+=[{"t":t+.4,"for":0.3,"change":"beam","opacity":1},{"t":t+.4,"for":0.3,"change":"halo","opacity":0.4}]
t=1.2
for i in range(3):
    st+=[{"t":t,"for":0.25,"change":f"flash{i}","opacity":1},{"t":t+.6,"for":0.2,"change":f"say{i}","opacity":1}]
    if i: st.append({"t":t+.6,"for":0.05,"change":f"say{i-1}","opacity":0})
    st.append({"t":t+1.0,"for":0.25,"change":f"flash{i}","opacity":0}); t+=1.4
st+=[{"t":t,"for":0.3,"change":"beam","opacity":0},{"t":t,"for":0.3,"change":"halo","opacity":0},{"t":t,"for":0.4,"drive":"shutter_turn","to":0}]
t+=1
hood=[{"t":t,"for":1.8,"drive":"hood","to":95,"most":"40 N·m","steady":True,"button":"Открыть крышку"}]+[{"t":t,"for":0.1,"change":n,"opacity":0} for n in ("beam","halo","flash0","flash1","flash2")]+[{"t":t,"for":0.2,"drive":"shutter_turn","to":0},{"t":t+2.4,"for":1.8,"drive":"hood","to":0,"most":"40 N·m","steady":True,"button":"Закрыть крышку"}]
dump('try_it.tab.txt',{"title":"Try it","about":"Как станок отвечает на вопрос","show":"world","format":"3.154","physics":8,"result":"illustrated","place":"workbench","scaleProp":False,
 "design":{"fixed":True},"joints":{"hood":{"start":0,"friction":"12 N·m"},"shutter_turn":{"start":0,"sound":"plain"}},"props":props,
 "camera":{"from":[34,24],"at":[-10,-30,100],"span":900},
 "scenes":[{"title":"Спросить куб","seconds":round(t+4.6,1),"expect":[],"inputs":["55 mm <= mirror_post.beam <= 75 mm"],"steps":st+hood}]})
low=["screws[4]"]
rest=[f"screws[{i}]" for i in range(33) if i!=4]
# ---------------- Build it
PR=["mirror_post","objective_stand","lens_stand","lens_ring","screen_frame","cube_stand","word_mirror_stand","camera_stand","light_trap","shutter_post","tray","panel_box","pointer_cradle"]
def S(title,note,moves=None,do=None,show=None):
    s={"title":title,"note":note}
    if moves: s["moves"]=moves
    if do: s["do"]=do
    if show: s["show"]=show
    return s
def add(n,on,fr="+z",**k): return dict({"add":n,"on":on,"from":fr},**k)
K={"by":"screw","with":"hex_key"}
q=10
OUT=[0,0.0872,0.9962] if False else [0,0.0872,-0.9962];INN=[0,-0.0872,0.9962]
steps=[
 S("Вставьте зеркала в держатели","Берите стекло только за край, в перчатках.\nКруглые зеркала держит винтик сбоку.\nПрямоугольное зеркало слова приклейте к стойке эпоксидкой, блестящей стороной наружу.",[add("m1_mount","m1_stand"),add("m1_mirror","m1_mount",slide=[q,-q,0]),add("m2_mount","m2_stand"),add("m2_mirror","m2_mount",slide=[q,q,0]),add("word_mirror","word_stand",[-1,1,0])]),
 S("Вставьте линзы и микрообъектив","Линза ложится на буртик, кольцо её прижимает.\nНе затягивайте: стекло должно лежать, а не скрипеть.",[add("col_lens","col_stand","+x"),add("col_ring","col_stand","+x"),add("l1_lens","l1_stand","+x"),add("l1_ring","l1_stand","+x"),add("obj1_glass","obj1_stand","-x"),add("pinhole","obj1_stand","+x")]),
 S("Вставьте камеру в стойку","Она входит сзади, объективом вперёд.\nНа объективе зелёный светофильтр 532 нм.",[add("camera","cam_stand","+x")]),
 S("Вверните ножки в плиту","Переверните плиту, вверните ножки рукой, поставьте обратно.\nЖёлтую колодку для указки положите рядом: она нужна только при настройке.",[{"on":"base","up":"-z"},add("feet","base","-z",**{"by":"screw","with":"hand"}),{"on":"base","up":"+z"},add("cradle","base")]),
 S("Расставьте стойки по ходу луча","Винты пока только наживите: стойки ещё сдвинете.",[add(["las_stand","sh_stand","m1_stand","m2_stand","obj1_stand","col_stand","screen_stand"],"base"),add(["word_stand","trap","l1_stand","cam_stand","tray_stand"],"base"),add("cube_stand","base"),add(rest,"base","+z",**K),add(low,"base","-y",slide=[0,0,18],**K)]),
 S("Опустите экран в рамку","Снимите с панели подсветку, оставьте голое стекло.\nШлейф сверху. Держите за края.",[add("screen","screen_stand")]),
 S("Прикрутите платы, реле и предохранители","Провода уложите вдоль переднего края, подальше от лучей.\nРейку прикрутите, реле и клеммы на неё защёлкиваются.",[add(["screen_board","brain","drive_board"],"tray_stand","+z",**{"by":"screw","with":"screwdriver"}),add("din","base"),add("din_screws","din","+z",**K),add(["relay","fuses"],"din","+z",by="snap")]),
 S("Прикрутите затвор","Магнит держат два винта M3. Без питания пружина держит флажок в луче.\nПроверьте рукой: отпустили, и луч закрыт.\nЗа зеркалами поставьте два чёрных упора: они ловят луч, если он промахнулся.",[add("shutter","sh_stand"),add("shutter_screws","shutter","+z",**K),add("flag","shutter"),add(["beam_stop_a","beam_stop_b"],"base"),add([f"beam_stop_{a}_{b}" for a in "ab" for b in "lr"],"beam_stop_a","+z",**K)]),
 S("Повесьте пульт и датчики крышки","Пульт держат два винта M4 в торец плиты, ключ проходит через отверстия спереди.\nДатчик с магнитом слева приклейте, концевик с ключом справа прикрутите.\nКлюч концевика встанет на крышку позже.",[add(["stop","key","lamp_power","lamp_laser","reset"],"panel"),add("stop_block","stop","-z",by="snap"),add("panel","base","-y"),add(["panel_screw_l","panel_screw_r"],"panel","-y",**K),add("switch_a","base"),add("door","base"),add(["door_screw_l","door_screw_r"],"door","+z",**K)]),
 S("Соедините защиту","Только 24 В. Шнур 230 В не резать и в пульт не заводить.\nСтоп, ключ, датчик и концевик идут подряд на вход реле, мимо программы. Синяя кнопка идёт на вход сброса.\nПервый контакт реле рвёт питание лазера, второй питание затвора.\nПосле любого разрыва всё включается только синей кнопкой.",None,None,["relay","fuses","stop","key","reset","switch_a","door"]),
 S("Выведите кабели вниз","Все провода выходят через три резиновых ввода в плите.\nВ крышке щелей нет, свет наружу не идёт.",[add("cable_ports","base","+z",by="press")]),
 S("Настройте свет слабым лазером","Большой лазер ещё не ставьте. Нужен диодный модуль 520 нм класса 2, не обычная указка: у указок бывает лишняя мощность и невидимый свет.\nСначала измерьте его. Больше 1 мВт, в дело не берём.\nВставьте его в жёлтую колодку, колодку зажмите двумя планками. Светофильтр камеры на время снимите.\nВинтами зеркал ведите пятно по центрам, в глаз не направлять. Куба ещё нет: половина экрана с весами должна быть видна камере, половина со словом должна попасть в место куба.\nЗатяните стойки.",None,{"tool":"hex_key","on":"screws.head"},["cradle","las_stand"]),
 S("Приклейте матовое стекло к кубу","При красном свете: смола боится зелёного и синего.\nПрозрачный оптический клей, без пузырей, на сторону к зеркалу.\nДальше стекло и куб одно целое: сдвинешь стекло, пропадут все записи.",[add("diffuser","cube","-y",glue=True)]),
 S("Поставьте куб и прижмите","Тоже при красном свете.\nСверху тонкая резинка и планка, два винта M4. Прижать, но не давить.\nПосле записи куб больше не трогаем.",[add("cube","cube_stand","+z"),add("cube_clamp","cube","+z"),add(["clamp_screw_l","clamp_screw_r"],"cube_clamp","+z",**K)]),
 S("Прикрутите петли и зад крышки","Вдвоём: один держит, второй крутит.\nПластик зажат между двумя алюминиевыми полосами, семь болтов насквозь. Затягивайте до упора и ещё четверть оборота, не сильнее: акрил трескается.",[add(["hinge_a","hinge_b"],"base","+y"),add(["hinge_screw_al","hinge_screw_ar"],"hinge_a","+y",**K),add(["hinge_screw_bl","hinge_screw_br"],"hinge_b","+y",**K),add("hood_back","base",OUT),add("hood_bar_out","hood_back",OUT),add("hood_bar_in","hood_back",INN),add(["leaf_a","leaf_b"],"hood_bar_out",OUT),add([f"hood_bolt_{k}" for k in range(7)],"hood_bar_out",OUT,**K),add([f"hood_nut_{k}" for k in range(7)],"hood_bar_in",INN,**{"by":"screw","with":"wrench"})]),
 S("Склейте остальную крышку","Уголки закрывают швы от света.\nУголков четыре, по одному на каждый шов.\nПо нижнему краю пустите чёрную мягкую ленту 2 мм, крышка сожмёт её до 1 мм.\nРучку и защёлку держит алюминиевая пластина изнутри, на голый акрил не крепить.\nКлюч концевика наклейте на перед: он должен входить в щель, не задевая краёв.",[add("hood_left","hood_back","-x",glue=True),add("hood_right","hood_back","+x",glue=True),add("hood_front","hood_left","+z",glue=True),add("hood_top","hood_back",[0,0.9962,-0.0872],glue=True),add(["corner_a","corner_b"],"hood_front","+z",glue=True),add(["corner_c","corner_d"],"hood_back",[0,-0.0872,-0.9962],glue=True),add(["magnet_a","door_key"],"hood_front",[0,-0.0872,-0.9962],glue=True),add(["hood_handle","hood_latch"],"hood_front","+z"),add("front_plate","hood_front",[0,-0.0872,-0.9962]),add([f"front_screw_{k}" for k in range(4)],"front_plate",[0,-0.0872,-0.9962],**K),add("keeper","base","-y"),add(["keeper_screw_l","keeper_screw_r"],"keeper","-y",**K),add("latch_loop","keeper","-y",slide=[0,-6,-6])]),
 S("Проверьте защиту лампочкой","Большого лазера ещё нет: на его клеммы подключите лампочку на то же напряжение.\nПо очереди: стоп, ключ, крышка. От каждого лампочка гаснет, затвор закрывается, и сами они не включаются.\nДатчик и концевик проверьте отдельно: второй на время пробы замкните, потом уберите.\nПодложите под край крышки пластинку 3 мм: лампочка гореть не должна. Горит, значит, подвиньте ключ концевика.\nНе гаснет, значит, лазер не ставим.",None,None,["relay","stop","key","switch_a","door"]),
 S("Зажмите большой лазер","Шнур вынут из розетки. Колодку снимите.\nПрижмите лазер двумя планками, четыре винта M4 × 70. Потяните за кабель: лазер не должен сдвинуться.\nПодключите вместо лампочки. Верните светофильтр на камеру.\nНаклейте знак «Лазерное излучение».",[add("laser","las_stand"),add(["laser_bar_a","laser_bar_b"],"laser"),add("laser_screws","laser_bar_a","+z",**K)]),
 S("Доведите луч вслепую","Большой лазер никогда не горит при открытой крышке, даже при настройке. Смотрим на пятно через камеру.\nКлюч выключен и вынут, лампа погасла: откройте, поверните винт зеркала на восьмушку, закройте, защёлкните, включите. Стало ярче, крутим туда же.\nСначала отверстие 100 мкм, потом 25, в конце 10. Это долго, зато глаза целы.\nОчки OD 4+ надеты всё время. Датчик и концевик не обманывать никогда.",None,{"tool":"hex_key","on":"screws.head"},["m1_mount","m2_mount","camera"]),
 S("Первый опыт на маленьком кубике","Кубик 10 мм вместо большого, 20 слов подряд в одно место.\nПрочитайте каждое и запишите яркость.\nПо ней узнаем силу смолы и поймём, сколько ума влезет.",None,None,["cube"]),
]
g=lambda f:"{"+f+".grams as mass}"
dump('build_it.tab.txt',{"title":"Build it","about":"Что купить и как собрать","show":"build","format":"3.154","flexible":["hood_back"],
 "inputs":["base.thick = 10 mm","cube.side = 50 mm"],
 "buy":[
  {"name":"{material} пруток, тёмно-серый матовый","parts":[p+".part" for p in PR],"note":"Около {grams as mass}: {parts}","inputs":["material = PETG or ABS"]},
  {"name":"Алюминиевая плита Д16Т или 6061, 760 × 460 × {base.thick:0} мм","parts":["base.part"],"count":1},
  {"name":"Алюминий под фрезеровку","parts":["laser_stand.part","laser_bar.part","cube_clamp.part"],"note":"Проще заказать готовые детали по файлам отсюда"},
  {"name":"Оранжевый защитный акрил 3 мм, с паспортом OD 4+ на 532 нм","parts":["hood_top.part","hood_front.part","hood_back.part","hood_side.part"],"note":"Простой оранжевый акрил может пропускать зелёный. Нужен именно с паспортом."},
  {"name":"Алюминиевый уголок чёрный","parts":["hood_corner.part"],"count":1},{"name":"Чёрная алюминиевая пластина 2 мм и уголок 25 мм","parts":["beam_stop_a.part","beam_stop_b.part"]},{"name":"Проверьте паспорт лазера","parts":["laser.part"],"note":"Невидимого света 808 и 1064 нм вместе меньше 0,5 мВт. Нет такой строки в паспорте, лазер не брать: крышка и очки держат только 532 нм."},
  {"name":"Лазерный модуль 520 нм, диодный, класс 2, до 1 мВт","note":"Для настройки. Именно диодный 520 нм: у обычных зелёных указок 532 нм бывает лишняя мощность и невидимый инфракрасный свет."},{"name":"Диафрагмы 100, 25 и 10 мкм"},{"name":"Лампочка на напряжение лазера","note":"Для проверки защиты"},
  {"name":"Защитные очки для 532 нм, OD 4+"},
  {"name":"Отливка смолы PQ/PMMA в химлаборатории","parts":["cube.part"],"count":1,"note":"Первый кубик 10 мм, потом 50 мм. Состав по статье PMC11174760: MMA 20 г, PQ 0,2 г, AIBN 0,2 г, PETA 2 г. Для толстого куба PQ, скорее всего, нужно меньше, иначе свет не пройдёт насквозь."},
  {"name":"Чёрная мягкая лента 2 мм, самоклейка, 3 м"},{"name":"Блоки питания 5 В 5 А, 24 В 1 А и блок для лазера","note":"Закрытые, готовые, с сертификатом. Напряжение и ток лазера возьмите из его паспорта; если он ест больше 2 А, спросите продавца о предохранителе."},{"name":"Измеритель мощности лазера от 0,1 мВт, 500–1100 нм"},{"name":"Наклейки «Лазерное излучение»"},{"name":"Алюминиевые полосы 700 × 28 мм: 4 мм и 3 мм","parts":["hinge_bar_out.part","hinge_bar_in.part"],"count":1},{"name":"Винты M3 × 8, 40 шт., и вплавляемые гайки M3"},{"name":"Провода 0,5 мм², клеммы"}],
 "tools":["Шестигранники 2, 2,5 и 4 мм","Метчики M6, M5 и M3","Красный фонарь"],
 "making":[
  {"parts":["base.part"],"steps":[{"title":"Отрежьте и просверлите плиту","note":"Лучше заказать по файлу.\nСами: сверло 5 мм под M6, 4,2 мм под M5, 3,3 мм под M4, коронка 20 мм под кабели. Торец сверлите дрелью.","do":[{"tool":"cutoff_band_saw","on":"outline"},{"tool":"drill_press","on":"holes + feet_holes + small_taps + cable_holes"},{"tool":"drill","on":"hinge_taps","in":"vise","up":"+y"},{"tool":"drill","on":"latch_taps + panel_taps","in":"vise","up":"-y"}]},{"title":"Нарежьте резьбу","note":"M6 и M4 сверху, M5 снизу, по четыре M4 в задний и передний торец. Капля масла на каждое.","do":{"tool":"tap","on":"holes + feet_holes + small_taps + hinge_taps + latch_taps + panel_taps"}},{"title":"Снимите острую кромку","note":"Напильником по верхнему краю.","do":{"tool":"file","on":"rim"}}]},
  {"parts":["laser_stand.part"],"steps":[{"title":"Закажите фрезеровку","note":"Обычная точность 0,1 мм.","do":{"tool":"cnc_mill","from":"+z"}},{"title":"Нарежьте резьбу под прижим","note":"Четыре резьбы M4 сверху в подставке лазера.","do":{"tool":"tap","on":"laser_stand.part.clamp_taps"}}]},
  {"parts":["cube.part"],"steps":[{"title":"Закажите отливку куба в лаборатории","note":"Жидкая смола горюча и летуча, дома не варим.\nТолстый кусок греют медленно, иначе внутри пузыри.","do":{"tool":"jug","does":"cast","on":"all"}},{"title":"Отполируйте все стороны","note":"Четыре стороны должны стать прозрачными, как стекло.\nРаботать при красном свете.","do":{"tool":"lapping_board","on":"all"}}]},
  {"parts":["hinge_bar_out.part","hinge_bar_in.part"],"steps":[{"title":"Отпилите полосы и просверлите вместе","note":"Сложите обе полосы и сверлите насквозь сверлом 4,5 мм, тогда отверстия совпадут.","do":[{"tool":"hacksaw","on":"ends" if False else "outline","in":"vise"},{"tool":"drill_press","on":"holes"}]}]},
  {"parts":["laser_bar.part","cube_clamp.part"],"steps":[{"title":"Сделайте прижимы","note":"Две планки лазера и крышка куба.\nВ каждой два отверстия 4,5 мм.","do":[{"tool":"hacksaw","on":"outline","in":"vise"},{"tool":"drill_press","on":"screw_holes"}]}]},
  {"parts":["front_plate.part"],"steps":[{"title":"Сделайте пластину под ручку","note":"Лист 3 мм, четыре отверстия 4,5 мм.","do":[{"tool":"hacksaw","on":"outline","in":"vise"},{"tool":"drill_press","on":"holes"}]}]},
  {"parts":["din_rail.part"],"steps":[{"title":"Отпилите рейку","note":"Кусок 130 мм, два отверстия 4,5 мм.","do":[{"tool":"hacksaw","on":"ends","in":"vise"},{"tool":"drill","on":"holes","in":"vise"}]}]},
  {"parts":["hood_corner.part"],"steps":[{"title":"Отпилите уголок","note":"Четыре куска по {hood_corner.zsize as length}.","do":{"tool":"hacksaw","on":"outline + ends","in":"vise"}}]}],
 "steps":steps})
