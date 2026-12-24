import json,sys,os,math
P=sys.argv[1]
def dump(n,o): json.dump(o,open(os.path.join(P,n),'w',encoding='utf8'),ensure_ascii=False,indent=1)
G="#25c463";B="#2a8cff";O="#ff9a1f"
HOOD=["hood_back","hood_top","hood_front","hood_left","hood_right","corner_a","corner_b","hood_handle","magnet_a","door_key","leaf_a","leaf_b","hood_bar_out","hood_bar_in"]+[f"hood_bolt_{k}" for k in range(7)]+[f"hood_nut_{k}" for k in range(7)]
fl=[]
z=65
def poly(pts,c,n,r):
    k=len(pts)-1
    def pw(i):
        e=f"{pts[k-1][i]} + (t * {k} - {k-1}) * ({pts[k][i]-pts[k-1][i]})"
        for s in range(k-2,-1,-1): e=f"if(t < {(s+1)/k:.4f}, {pts[s][i]} + (t * {k} - {s}) * ({pts[s+1][i]-pts[s][i]}), {e})"
        return e
    fl.append({"path":[pw(0),pw(1),f"65 + {r} * (u - 0.5)"],"lines":n,"speed":150,"color":c})
poly([(-166,130),(-232,130),(-296,130),(-296,0),(-278,0)],G,4,3)
poly([(-232,130),(-232,185),(269,185),(269,78)],B,3,2)
py="(mod(floor(u * 23.99), 6) - 2.5) * 9.6";pz="(floor(floor(u * 23.99) / 6) - 1.5) * 11"
fl.append({"path":["-251 + 175 * t",f"min(1, t * 175 / 150) * {py}",f"65 + min(1, t * 175 / 150) * {pz}"],"lines":24,"speed":150,"color":G})
cy="cos(360 * u) * 2 * min(1, 7 * u)";cz="sin(360 * u) * 2.7 * min(1, 7 * u)"
fl.append({"path":["-76 + 300 * t",f"word * min(1, 2 - 2 * t) + min(1, 2 * t) * {cy}",f"65 + 5 * min(1, 2 - 2 * t) + min(1, 2 * t) * {cz}"],"lines":8,"speed":150,"color":G})
fl.append({"path":["224 + 68 * t",f"-word * t * 68 / 150 + {cy}",f"65 - 5 * t * 68 / 150 + {cz}"],"lines":4,"speed":150,"color":G})
wy="(1 + mod(floor(u * 14.99), 5)) * 4.4";wz="(floor(floor(u * 14.99) / 5) - 1) * 13"
fl.append({"path":["if(mode < 0.5, -76 + 300 * t)",f"{wy} * min(1, 2 - 2 * t)",f"65 + {wz} * min(1, 2 - 2 * t)"],"lines":15,"speed":150,"color":O})
fl.append({"path":["if(mode > 0.5, 224 + 68 * t)",f"-{wy} * t * 68 / 150",f"65 - {wz} * t * 68 / 150"],"lines":15,"speed":150,"color":O})
fl.append({"path":["269 + t * 9.6 * cos(360 * u)","51 - 48 * t","65 + t * 9.6 * sin(360 * u)"],"lines":10,"speed":150,"color":B})
fl.append({"path":["271 + 21 * t","(9.6 + 4.2 * t) * cos(360 * u)","65 + (9.6 + 4.2 * t) * sin(360 * u)"],"lines":10,"speed":150,"color":B})
dump('luchi.tab.txt',{"title":"Ход лучей","about":"Куда идёт свет при записи и при ответе","show":"model","format":"3.154",
 "headline":"{plates.count * 16:0} мест: {plates.count:0} пластин по 16",
 "note":"Весь свет зелёный. Цвета здесь только для понятности: зелёный несёт слово, оранжевый веса или ответ, синий боковой.",
 "look":[0.55,-1,0.75],"hide":HOOD,"faint":["screen_stand","portal_stand","col_stand","l1_stand","screen","comb_stand"],
 "let":{"shutter_turn":"70","place_w":"0.000532 / 0.019 * 150","place_h":"0.000532 / 0.014 * 150","words":"floor(25 / (0.000532 / (plates.thick * 25 / 150) * 150)) * floor(36 / (sqrt(2 * 0.000532 / (1.49 * plates.thick)) * 150))"},
 "rows":[{"name":"Запись 0, ответ 1","slider":"mode","range":[0,1],"start":1,"step":1,"value":"{mode:0}"},
  {"name":"Какое слово горит","slider":"word","range":[-25,-1],"start":-25,"step":1,"value":"{word + 26:0} из 25","play":True},
  {"name":"Какая пластина","slider":"turn","range":[-180,180],"start":0,"step":60,"value":"{turn:0}°"},
  {"name":"Высота колеса","slider":"lift","range":[-17,18],"start":0,"step":1,"value":"{lift:0} мм"},
  {"name":"Одно место","value":"{place_w:1} × {place_h:1} мм","parts":["mask_stand"]},
  {"name":"Слов на место, предел","value":"{words:0}","parts":["plates"],"note":"Сколько слов толщина пластины различит по углу. Смола может насытиться раньше."},
  {"name":"Боковой луч","value":"второй этап","parts":["m3_mirror","m4_mirror","combiner"],"note":"Нужен для чтения сдвига волны. По краю кадра полосы мельче двух пикселей, поэтому снимать 4 кадра со сдвигом зеркала."}],
 "flows":fl})

# ---------------- Try it
def tube(pts,d,**k): return dict({"tube":[list(p) for p in pts],"d":d,"finish":"glow","ghost":True},**k)
g="#39ff7a"
main=[tube([(-166,130,65),(-296,130,65)],6,color=g),tube([(-296,130,65),(-296,0,65)],6,color=g),tube([(-296,0,65),(-278,0,65)],6,color=g),
 tube([(-232,130,65),(-232,185,65)],4,color=g),tube([(-232,185,65),(269,185,65)],4,color=g),tube([(269,185,65),(269,78,65)],4,color=g)]
halo=[tube([(-250,0,65),(-104,0,65)],[2,60],color=g),tube([(-96,0,65),(-84,0,65)],60,color=g)]
def read(y,h,ans):
    s=[tube([(-74,y,65+h),(68,y,65+h)],[3,7],color=g),tube([(80,y*.96,65+h*.96),(214,y*.067,65+h*.067)],7,color=g)]
    for a,b in ans: s.append(tube([(226,-a*.02,65-b*.02),(291,-a*68/150,65-b*68/150)],4,color=g))
    return s
D={"base":None}
props={"beam":{"on":"base","at":[0,0,0],"opacity":0,"shapes":main},"halo":{"on":"base","at":[0,0,0],"opacity":0,"shapes":halo}}
words=[(-20,8),(-9,-10),(-15,2)]
answers=[[(5,10),(14,-4),(20,12)],[(8,-12),(17,6)],[(4,2),(11,14),(22,-8)]]
for i,(w,a) in enumerate(zip(words,answers)): props[f"flash{i}"]={"on":"base","at":[0,0,0],"opacity":0,"shapes":read(w[0],w[1],a)}
props["monitor"]={"at":[-215,-320,0],"turn":[0,0,18],"grams":"2 kg","material":"ABS","shapes":[
 {"box":[230,150,8],"at":[0,30,118],"turn":[78,0,0],"round":4,"color":"#20242a"},
 {"box":[214,134,1],"at":[0,25.9,118.9],"turn":[78,0,0],"color":"#eef4ee"},
 {"box":[120,90,8],"at":[0,30,4],"round":3,"color":"#20242a"},{"box":[30,8,60],"at":[0,40,34],"color":"#20242a"}]}
def label(txt,dz,ink,op): return {"on":"monitor","at":[0,0,0],"opacity":op,"shapes":[{"box":[200,30,0.6],"at":[0,24.6+dz*0.2126,119.2+dz],"turn":[78,0,0],"color":"#eef4ee","ink":ink,"text":txt,"ghost":True}]}
props["ask"]=label("Привет! Как дела?",38,"#20242a",1)
for i,s in enumerate(["Хорошо,","Хорошо, а у","Хорошо, а у тебя?"]): props[f"say{i}"]=label(s,-6,"#12803c",0)
st=[]
t0=0.4
for n in HOOD[:5]: st.append({"t":0,"for":0.05,"change":n,"opacity":0.15,"color":"#ffe2c0"})
st.append({"t":t0,"for":0.4,"drive":"shutter_turn","to":70,"button":"Спросить куб"})
for i in range(3): st.append({"t":t0,"for":0.05,"change":f"say{i}","opacity":0})
st.append({"t":t0+0.4,"for":0.3,"change":"beam","opacity":1});st.append({"t":t0+0.4,"for":0.3,"change":"halo","opacity":0.4})
t=t0+0.8
for i in range(3):
    st.append({"t":t,"for":0.8,"drive":"turn","to":60*i,"most":"4 N·m","steady":True})
    st.append({"t":t,"for":0.8,"drive":"lift","to":[0,12,-10][i],"most":200,"steady":True})
    st.append({"t":t+0.9,"for":0.25,"change":f"flash{i}","opacity":1})
    st.append({"t":t+1.5,"for":0.2,"change":f"say{i}","opacity":1})
    if i: st.append({"t":t+1.5,"for":0.05,"change":f"say{i-1}","opacity":0})
    st.append({"t":t+2.0,"for":0.25,"change":f"flash{i}","opacity":0})
    t+=2.4
st.append({"t":t,"for":0.3,"change":"beam","opacity":0});st.append({"t":t,"for":0.3,"change":"halo","opacity":0})
st.append({"t":t,"for":0.4,"drive":"shutter_turn","to":0})
st.append({"t":t+0.2,"for":0.8,"drive":"turn","to":0,"most":"4 N·m","steady":True});st.append({"t":t+0.2,"for":0.8,"drive":"lift","to":0,"most":200,"steady":True})
t+=1.4
hood=[{"t":t,"for":1.8,"drive":"hood","to":95,"most":"40 N·m","steady":True,"button":"Открыть крышку"}]+[{"t":t,"for":0.1,"change":n,"opacity":0} for n in ("beam","halo","flash0","flash1","flash2")]+[{"t":t,"for":0.2,"drive":"shutter_turn","to":0},
 {"t":t+2.4,"for":1.8,"drive":"hood","to":0,"most":"40 N·m","steady":True,"button":"Закрыть крышку"}]
dump('try_it.tab.txt',{"title":"Try it","about":"Как станок отвечает на вопрос","show":"world","format":"3.154","physics":8,"result":"illustrated",
 "place":"workbench","scaleProp":False,
 "design":{"fixed":True},
 "joints":{"hood":{"start":0,"friction":"12 N·m"},"shutter_turn":{"start":0,"sound":"plain"},"turn":{"friction":"1 N·m","sound":"motor"},"lift":{"friction":"60 N","sound":"motor"}},
 "props":props,
 "camera":{"from":[34,24],"at":[30,-30,100],"span":980},
 "scenes":[{"title":"Спросить куб","seconds":round(t+4.6,1),"expect":[],"inputs":["55 mm <= mirror_post.beam <= 75 mm"],"steps":st+hood}]})

# ---------------- Build it
PR=["mirror_post","splitter_stand","objective_stand","lens_stand","lens_ring","screen_frame","portal","mask","combiner_stand","camera_stand","beam_dump","shutter_post","tray","panel_box","pointer_cradle"]
def S(title,note,moves=None,do=None,show=None):
    s={"title":title,"note":note}
    if moves: s["moves"]=moves
    if do: s["do"]=do
    if show: s["show"]=show
    return s
def add(n,on,fr="+z",**k): return dict({"add":n,"on":on,"from":fr},**k)
K={"by":"screw","with":"hex_key"}
n47=[f"screws[{i}]" for i in range(47)]
under_x=["screws[28]","screws[29]"];under_y=["screws[30]","screws[31]"]
low=["screws[4]","screws[32]"]
rest=[s for s in n47 if s not in under_x+under_y+low]
q=10
OUT=[0,0.0872,0.9962] if False else [0,0.0872,-0.9962];INN=[0,-0.0872,0.9962]
steps=[
 S("Вставьте зеркала в держатели","Берите стекло только за край, в перчатках.\nЗеркало ложится с лицевой стороны, сбоку его держит винтик.",[add("m1_mount","m1_stand"),add("m1_mirror","m1_mount",slide=[q,-q,0]),add("m2_mount","m2_stand"),add("m2_mirror","m2_mount",slide=[q,q,0]),add("m3_mount","m3_stand"),add("m3_mirror","m3_mount",slide=[q,-q,0]),add("m4_mount","m4_stand"),add("m4_mirror","m4_mount",slide=[-q,-q,0])]),
 S("Вставьте делители света","Делитель 90:10 идёт на тонкую открытую стойку.\nБольшой 50:50 идёт в рамку, она встанет перед камерой.",[add("b1_split","b1_stand",[1,1,0]),add("combiner","comb_stand")]),
 S("Вставьте линзы и микрообъективы","Линза ложится на буртик, кольцо её прижимает.\nНе затягивайте: стекло должно лежать, а не скрипеть.",[add("col_lens","col_stand","+x"),add("col_ring","col_stand","+x"),add("l1_lens","l1_stand","+x"),add("l1_ring","l1_stand","+x"),add("obj1_glass","obj1_stand","-x"),add("obj2_glass","obj2_stand","+y"),add("pinhole","obj1_stand","+x")]),
 S("Вставьте камеру в стойку","Она входит сзади, объективом вперёд.\nНа объективе зелёный светофильтр 532 нм.",[add("camera","cam_stand",[0.9965,-0.0832,0])]),
 S("Прикрутите рельсы к порталу","Восемь винтов M3.\nПроверьте уголком, что рельсы параллельны.",[add(["rail_a","rail_b"],"portal_stand","+x",**K),add("block_a","rail_a","+x"),add("block_b","rail_b","+x")]),
 S("Прикрутите гайку и подъёмную плиту","Сначала гайка снизу к плечу плиты.\nПотом плита на каретки. Она должна ездить без усилия.",[add("nut","carriage","-z",**K),add("carriage","block_a","+x",**K)]),
 S("Вверните винт мотора снизу","Портал ещё не на плите, снизу свободно.\nВведите винт в гайку и крутите рукой, пока мотор не дойдёт до полки. Потом четыре винта M3.",[add("lift_motor","portal_stand","-z",**{"by":"screw","with":"hand"})]),
 S("Прикрутите мотор колеса","Четыре винта M3. Выход редуктора смотрит на камеру.",[add("wheel_motor","carriage","-x",**K)]),
 S("Вверните ножки в плиту","Переверните плиту, вверните ножки рукой, поставьте обратно.\nЖёлтую колодку для указки положите рядом: она нужна только при настройке.",[{"on":"base","up":"-z"},add("feet","base","-z",**{"by":"screw","with":"hand"}),{"on":"base","up":"+z"},add("cradle","base")]),
 S("Поставьте портал и заслонку","Два винта портала лежат под рельсами, два винта заслонки под полкой.\nНужен короткий Г-образный ключ 4 мм.",[add("portal_stand","base"),add("mask_stand","base","+x"),add(under_x,"portal_stand","+x",slide=[0,0,18],**K),add(under_y,"mask_stand","-y",slide=[0,0,18],**K)]),
 S("Расставьте стойки по ходу луча","Винты пока только наживите: стойки ещё сдвинете.",[add(["las_stand","sh_stand","b1_stand","m1_stand","m2_stand","m3_stand","obj1_stand","col_stand","screen_stand","l1_stand"],"base"),add(["comb_stand","obj2_stand","m4_stand","cam_stand","tray_stand"],"base"),add(low,"base","-y",slide=[0,0,18],**K),add("dump_stand","base"),add(rest,"base","+z",**K)]),
 S("Опустите экран в рамку","Снимите с панели подсветку, оставьте голое стекло.\nШлейф сверху. Держите за края.",[add("screen","screen_stand")]),
 S("Прикрутите платы, реле и предохранители","Провода уложите вдоль переднего края, подальше от лучей.\nРейку прикрутите, реле и клеммы на неё защёлкиваются.",[add(["screen_board","brain","drive_board"],"tray_stand","+z",**{"by":"screw","with":"screwdriver"}),add("din","base"),add("din_screws","din","+z",**K),add(["relay","fuses"],"din","+z",by="snap")]),
 S("Прикрутите затвор","Магнит держат два винта M3. Без питания пружина держит флажок в луче.\nПроверьте рукой: отпустили, и луч закрыт.",[add("shutter","sh_stand"),add("shutter_screws","shutter","+z",**K),add("flag","shutter")]),
 S("Повесьте пульт и датчики крышки","Датчик с магнитом слева приклейте, концевик с ключом справа прикрутите.\nКлюч концевика встанет на крышку позже.",[add("panel","base","-y",**K),add(["stop","key","lamp_power","lamp_laser","reset"],"panel"),add("switch_a","base"),add("door","base"),add(["door_screw_l","door_screw_r"],"door","+z",**K)]),
 S("Соедините защиту","Только 24 В. Шнур 230 В не резать и в пульт не заводить.\nСтоп, ключ, датчик и концевик идут подряд на вход реле, мимо программы. Синяя кнопка идёт на вход сброса.\nПервый контакт реле рвёт питание лазера, второй питание моторов.\nПосле любого разрыва всё включается только синей кнопкой.",None,None,["relay","fuses","stop","key","reset","switch_a","door"]),
 S("Выведите кабели вниз","Все провода выходят через три резиновых ввода в плите.\nВ крышке щелей нет, свет наружу не идёт.",[add("cable_ports","base","+z",by="press")]),
 S("Прикрутите колесо","Опустите сверху и прижмите к редуктору. Шесть винтов M3.\nПоверните рукой и проверьте край индикатором: качание больше 0,01 мм убирайте прокладками.",[add("wheel","wheel_motor","+z",slide=[2,0,0],**K)]),
 S("Настройте свет указкой 1 мВт","Большой лазер ещё не ставьте. Указка зелёная, класса 2, до 1 мВт.\nВставьте её в жёлтую колодку, колодку зажмите на подставке двумя планками. Высота луча сама выйдет как у лазера.\nВинтами зеркал ведите пятно по центрам. Поверните колесо на пустое окошко: камера должна видеть экран.\nЗатяните стойки.",None,{"tool":"hex_key","on":"screws.head"},["cradle","las_stand"]),
 S("Поставьте чёрные накладки и пластины","При красном свете: смола боится зелёного и синего.\nПоворачивайте колесо, чтобы гнездо было сверху.\nСначала накладка, потом пластина, потом винты с шайбами.",[add("plate_masks","wheel","+z",slide=[14,0,0]),add("plates","wheel","+z",slide=[14,0,0]),add("word_cube","wheel","+z",slide=[14,0,0]),add(["outer_clips","inner_clips"],"wheel","+z",slide=[12,0,0],**K)]),
 S("Прикрутите петли и зад крышки","Вдвоём: один держит, второй крутит.\nПластик зажат между двумя алюминиевыми полосами, семь болтов насквозь. Затягивайте до упора и ещё четверть оборота, не сильнее: акрил трескается.",[add(["hinge_a","hinge_b"],"base","+y"),add(["hinge_screw_al","hinge_screw_ar"],"hinge_a","+y",**K),add(["hinge_screw_bl","hinge_screw_br"],"hinge_b","+y",**K),add("hood_back","base",OUT),add("hood_bar_out","hood_back",OUT),add("hood_bar_in","hood_back",INN),add(["leaf_a","leaf_b"],"hood_bar_out",OUT),add([f"hood_bolt_{k}" for k in range(7)],"hood_bar_out",OUT,**K),add([f"hood_nut_{k}" for k in range(7)],"hood_bar_in",INN,**{"by":"screw","with":"wrench"})]),
 S("Склейте остальную крышку","Уголки закрывают швы от света.\nПо нижнему краю пустите чёрный мягкий уплотнитель.\nКлюч концевика наклейте на перед: он должен входить в щель, не задевая краёв.",[add("hood_left","hood_back","-x",glue=True),add("hood_right","hood_back","+x",glue=True),add("hood_front","hood_left","+z",glue=True),add("hood_top","hood_back",[0,0.9962,-0.0872],glue=True),add(["corner_a","corner_b"],"hood_front","+z",glue=True),add(["magnet_a","door_key"],"hood_front",[0,-0.0872,-0.9962],glue=True),add("hood_handle","hood_front","+z",**K)]),
 S("Зажмите большой лазер","Шнур вынут из розетки. Колодку с указкой снимите.\nПрижмите лазер двумя планками, четыре винта M4 × 70. Потяните за кабель: лазер не должен сдвинуться.\nНаклейте знак «Лазерное излучение».",[add("laser","las_stand"),add(["laser_bar_a","laser_bar_b"],"laser"),add("laser_screws","laser_bar_a","+z",**K)]),
 S("Проверьте защиту по одной","Очки для 532 нм надеты, крышка закрыта, лазер включён.\nПроверьте по очереди: стоп, ключ, крышка. От каждого лазер и моторы гаснут и сами не включаются.\nДатчик и концевик проверьте отдельно: второй на время пробы держите замкнутым. Потом всё уберите.\nНе гаснет, значит, дальше не идём."),
 S("Доведите луч с фильтром","После указки большой лазер всё равно надо подправить.\nЛазер выключен: поставьте ему на выход фильтр OD 2 или темнее, рассчитанный на 100 мВт.\nИзмерителем убедитесь, что вышло не больше 1 мВт. В комнате только вы, в очках для настройки.\nПоймайте отверстие 10 мкм винтами зеркал. Выключите лазер, снимите фильтр, закройте крышку.\nДатчик и концевик не обманывать никогда."),
 S("Первый опыт на одной пластинке","Одна пластинка 1,5 мм, одно место, 20 слов подряд.\nПрочитайте каждое и запишите яркость.\nПо ней узнаем силу смолы и поймём, сколько ума влезет.",None,None,["plates"]),
]
g=lambda f:"{"+f+".grams as mass}"
dump('build_it.tab.txt',{"title":"Build it","about":"Что купить и как собрать","show":"build","format":"3.154","flexible":["hood_back"],
 "inputs":["base.thick = 10 mm","wheel.thick = 10 mm","plate.side = 50 mm"],
 "buy":[
  {"name":"{material} пруток, тёмно-серый матовый","parts":[p+".part" for p in PR],"note":"Около {grams as mass}: {parts}","inputs":["material = PETG or ABS"]},
  {"name":"Алюминиевая плита Д16Т или 6061, 760 × 460 × {base.thick:0} мм","parts":["base.part"],"count":1},
  {"name":"Алюминий под фрезеровку","parts":["wheel.part","carriage.part","laser_stand.part","laser_bar.part"],"note":"Проще заказать готовые детали по файлам отсюда"},
  {"name":"Оранжевый защитный акрил 3 мм, с паспортом OD 4+ на 532 нм","parts":["hood_top.part","hood_front.part","hood_back.part","hood_side.part"],"note":"Простой оранжевый акрил может пропускать зелёный. Нужен именно с паспортом."},
  {"name":"Чёрная плёнка ПЭТ 0,3 мм","parts":["plate_mask.part"],"count":1},
  {"name":"Алюминиевый уголок чёрный","parts":["hood_corner.part"],"count":1},
  {"name":"Зелёная указка класса 2, до 1 мВт","note":"Для настройки вместо большого лазера"},
  {"name":"Защитные очки для 532 нм, OD 4+"},
  {"name":"Отливка смолы PQ/PMMA в химлаборатории","note":"Первая: 50 × 50 × 1,5 мм. Состав по статье PMC11174760: MMA 20 г, PQ 0,2 г, AIBN 0,2 г, PETA 2 г. Толщину 8 мм ещё никто здесь не проверял."},
  {"name":"Чёрный мягкий уплотнитель 5 мм, 3 м"},{"name":"Блоки питания 5 В 5 А и 24 В 3 А","note":"Закрытые, готовые, с сертификатом. Предохранители по току каждого потребителя."},{"name":"Фильтр OD 2 или темнее на 532 нм, держит 100 мВт"},{"name":"Измеритель мощности лазера от 0,1 мВт"},{"name":"Очки для настройки 532 нм"},{"name":"Наклейки «Лазерное излучение»"},{"name":"Алюминиевые полосы 700 × 28 мм: 4 мм и 3 мм","parts":["hinge_bar_out.part","hinge_bar_in.part"],"count":1},{"name":"Винты M3 × 8, 40 шт., и вплавляемые гайки M3"},{"name":"Провода 0,5 мм², клеммы"}],
 "tools":["Шестигранники 2, 2,5 и 4 мм","Метчики M6, M5 и M3","Индикатор 0,01 мм","Красный фонарь"],
 "making":[
  {"parts":["base.part"],"steps":[{"title":"Отрежьте и просверлите плиту","note":"Лучше заказать по файлу.\nСами: сверло 5 мм под M6, 4,2 мм под M5, 3,3 мм под M4, коронка 20 мм под кабели. Торец сверлите дрелью.","do":[{"tool":"cutoff_band_saw","on":"outline"},{"tool":"drill_press","on":"holes + feet_holes + small_taps + cable_holes"},{"tool":"drill","on":"hinge_taps","in":"vise","up":"+y"}]},{"title":"Нарежьте резьбу","note":"M6 и четыре M4 сверху, M5 снизу, четыре M4 в задний торец. Капля масла на каждое.","do":{"tool":"tap","on":"holes + feet_holes + small_taps + hinge_taps"}},{"title":"Снимите острую кромку","note":"Напильником по верхнему краю.","do":{"tool":"file","on":"rim"}}]},
  {"parts":["wheel.part"],"steps":[{"title":"Закажите фрезеровку колеса","note":"Важно не красота, а плоскость: качание края до 0,01 мм.","do":{"tool":"cnc_mill","from":"+z"}},{"title":"Нарежьте резьбу M3","note":"Двенадцать глухих отверстий со стороны камеры.","do":{"tool":"tap","on":"clip_taps + inner_taps"}}]},
  {"parts":["carriage.part","laser_stand.part"],"steps":[{"title":"Закажите фрезеровку","note":"Обычная точность 0,1 мм.","do":{"tool":"cnc_mill","from":"+z"}},{"title":"Нарежьте резьбу под прижим","note":"Четыре резьбы M4 сверху в подставке лазера.","do":{"tool":"tap","on":"laser_stand.part.clamp_taps"}}]},
  {"parts":["plate.part","word_cube.part"],"steps":[{"title":"Закажите отливку в лаборатории","note":"Жидкая смола горюча и летуча, дома не варим.\nЛьют между двумя стёклами, греют 2 часа при 60 °C.","do":{"tool":"jug","does":"cast","on":"all"}},{"title":"Отполируйте торцы","note":"Большие стороны не трогайте: их гладкость дало стекло.\nРаботать при красном свете.","do":{"tool":"lapping_board","on":"all"}}]},
  {"parts":["hinge_bar_out.part","hinge_bar_in.part"],"steps":[{"title":"Отпилите полосы и просверлите вместе","note":"Сложите обе полосы и сверлите насквозь сверлом 4,5 мм, тогда отверстия совпадут.","do":[{"tool":"hacksaw","on":"ends" if False else "outline","in":"vise"},{"tool":"drill_press","on":"holes"}]}]},
  {"parts":["laser_bar.part"],"steps":[{"title":"Сделайте две планки","note":"Отпилите и просверлите два отверстия 4,5 мм.","do":[{"tool":"hacksaw","on":"outline","in":"vise"},{"tool":"drill_press","on":"screw_holes"}]}]},
  {"parts":["din_rail.part"],"steps":[{"title":"Отпилите рейку","note":"Кусок 130 мм, два отверстия 4,5 мм.","do":[{"tool":"hacksaw","on":"ends","in":"vise"},{"tool":"drill","on":"holes","in":"vise"}]}]},
  {"parts":["hood_corner.part"],"steps":[{"title":"Отпилите уголок","note":"Два куска по {hood_corner.zsize as length}.","do":{"tool":"hacksaw","on":"outline + ends","in":"vise"}}]}],
 "steps":steps})
