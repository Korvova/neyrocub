import sys,os
P=sys.argv[1]
def rd(n): return open(os.path.join(P,n+'.txt'),encoding='utf8').read()
def w(n,s): open(os.path.join(P,n+'.txt'),'w',encoding='utf8',newline='\n').write(s.strip('\n')+'\n')
def ed(n,*prs):
    s=rd(n)
    for o,x in prs:
        assert s.count(o)==1,(n,s.count(o),o); s=s.replace(o,x)
    w(n,s)
def part(name,title,body): w(name+'.part','partdown 2\npart "%s" {\n  %s\n}'%(title,body.strip().replace('\n    ','\n  ')))
SEAT='frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])'
STEEL='material "304 stainless"\n  color "#d4d7db"\n  bought'
# --- laser clamp
ed('laser_stand.part',('block = extrude(block_plan, 40)','''block = extrude(block_plan, 40)
  // Side ears take the long screws of the two clamp bars.
  sketch ear_plan on xy { ears = rect(14, 76, center: [-45, 0], corner: 2) + rect(14, 76, center: [45, 0], corner: 2) }
  ears = extrude(ear_plan, 40)'''),
 ('  frame base','''  clamp_taps = hole(ears.top, at: [[-45, -31], [-45, 31], [45, -31], [45, 31]], thread: "M4", depth: 20)
  frame base'''),
 ('  frame top_seat','''  frame clamp_a = place(origin: [-45, 0, 90], z: [0, 0, 1])
  frame clamp_b = place(origin: [45, 0, 90], z: [0, 0, 1])
  frame clamp_screws = axis(clamp_taps, at: ears.top)
  frame top_seat'''))
part('laser_bar','Прижим лазера','''material "6061-T6"
    color "#b9bec5"
    made by saw then drill
    or made by machine
    // Two of these hold the laser down, so a tug on its cable can't turn it.
    sketch plan on xy { bar = rect(14, 74, corner: 2) }
    bar = extrude(plan, 5)
    screw_holes = hole(bar.top, at: [[0, -31], [0, 31]], d: 4.5)
    '''+SEAT)
part('pointer_cradle','Колодка для указки','''material "PETG"
    color "#f0b429"
    made by print(walls: 4, infill: 40)
    param d: length = 14 in 8..24 "Диаметр указки"
    // As tall as the laser, so the same two bars clamp it and the beam runs at the same height.
    sketch side on yz(-60) { block = rect(50, 50, center: [0, 25], corner: 2) - circle(d: d + 0.6, center: [0, 25]) }
    block = extrude(side, 120)
    // Reaches the pointer's button.
    sketch window_plan on xy(50) { window = rect(24, 12) }
    window = cut(window_plan, depth: 25)
    // Four screws center the pointer.
    top_screws = hole(block.side(block.top), at: [[-25, 0], [25, 0]], thread: "M3", depth: 24)
    '''+SEAT)
def screw(n,title,des,d,l,hd,hh,hexw):
    part(n,title,f'''{STEEL}
    designation "{des}"
    // rough: thread simplified
    sketch rod_plan on xy {{ rod = circle(d: {d}) }}
    rod = extrude(rod_plan, {l}, down: true)
    sketch head_plan on xy {{ head = circle(d: {hd}) }}
    head = extrude(head_plan, {hh})
    sketch hex_plan on head.top {{ hex = ngon(6, across: {hexw}) }}
    socket = cut(hex_plan, depth: {hh*.6:.2f})
    {SEAT}''')
screw('screw_m4_long','Винт M4 длинный','ISO 7380 M4 × 70',4,70,7.6,2.2,2.5)
screw('screw_m4','Винт M4','ISO 7380 M4 × 16',4,16,7.6,2.2,2.5)
screw('screw_m3','Винт M3','ISO 7380 M3 × 8',3,8,5.5,1.7,2)
part('nut_m4','Гайка M4',STEEL+'''
    designation "Самоконтрящаяся гайка M4 с широкой шайбой"
    sketch plan on xy { washer = circle(d: 12) - circle(d: 4.2) }
    washer = extrude(plan, 1)
    sketch nut_plan on xy(1) { nut = ngon(6, across: 7) - circle(d: 4.2) }
    nut = extrude(nut_plan, 5)
    '''+SEAT)
# --- shutter screwed down
ed('shutter_post.part',('sketch post_plan on xy { post = rect(12, 34, corner: 3) }\n  post = extrude(post_plan, 46)','''sketch post_side on yz(-6) { post = polygon([[-17, 0], [17, 0], [17, 36], [19.5, 40], [19.5, 46], [-19.5, 46], [-19.5, 40], [-17, 36]]) }
  post = extrude(post_side, 12)
  // Heat-set M3 inserts hold the magnet.
  sketch inserts_plan on xy(46) { inserts = circle(d: 4, center: [0, -15.2]) + circle(d: 4, center: [0, 15.2]) }
  inserts = cut(inserts_plan, depth: 9)'''),
 ('  frame coil_seat','''  frame coil_screws = spin(place(origin: [0, 15.2, 48], z: [0, 0, 1], x: [1, 0, 0]), count: 2, about: z)
  frame coil_seat'''))
ed('shutter_coil.part',('пружиной"','пружиной, включение 100% времени, с ушками"'),('rect(12, 26, corner: 2) }\n  body = extrude(plan, 10)','''rect(12, 24, corner: 2) }
  body = extrude(plan, 10)
  sketch ears_plan on xy { ears = rect(12, 39, corner: 2) - circle(d: 3.4, center: [0, -15.2]) - circle(d: 3.4, center: [0, 15.2]) }
  ears = extrude(ears_plan, 2)'''))
# --- hinges and bars
ed('hinge.part',('Фрикционная петля 60 мм, держит крышку в любом положении','Фрикционная петля 60 мм, момент 6 Н·м, нержавейка'),
 ('// rough: only the leaf on the base and the pin','// rough: this half stays on the base, the other half moves with the hood'),
 ('leaf = rect(60, 9, center: [0, -5.5]) }','leaf = rect(60, 9, center: [0, -5.5]) - rect(20.6, 4, center: [0, -2]) - circle(d: 4.4, center: [-20, -6]) - circle(d: 4.4, center: [20, -6]) }'),
 ('pin = extrude(pin_side, 60)','''pin = extrude(pin_side, 60)
  sketch gap_plan on yz(10.3) { gap = circle(d: 7, center: [4, 1]) }
  gap = cut(gap_plan, depth: 20.6)'''),
 ('sketch leaf_side on xz(-0.5)','sketch leaf_side on xz(0)'),
 ('  frame seat','  frame screw_l = place(origin: [-20, 2.5, -6], z: [0, 1, 0], x: [1, 0, 0])\n  frame screw_r = place(origin: [20, 2.5, -6], z: [0, 1, 0], x: [1, 0, 0])\n  frame seat'))
part('hinge_leaf','Петля: половина на крышке','''material "304 stainless"
    color "#8f969f"
    bought
    designation ""
    // rough: comes with the hinge
    sketch leaf_side on xz(-3) { leaf = rect(60, 25, center: [0, 17.5], corner: 2) + rect(19.6, 7, center: [0, 4.5]) - circle(d: 4.4, center: [-22, 17]) - circle(d: 4.4, center: [22, 17]) }
    leaf = extrude(leaf_side, 2)
    sketch knuckle_side on yz(-9.8) { knuckle = circle(d: 6, center: [4, 1]) }
    knuckle = extrude(knuckle_side, 19.6)
    '''+SEAT)
XS=[-330,-222,-178,0,178,222,330]
holes=' '.join('- circle(d: 4.5, center: [%d, 17])'%x for x in XS)
for n,t,off,th in (('hinge_bar_out','Полоса под петли, снаружи',-1,4),('hinge_bar_in','Полоса под петли, внутри',6,3)):
    part(n,t,f'''material "6061-T6"
    color "#b9bec5"
    made by saw then drill
    or made by machine
    // Spreads the pull of the hinges over the whole edge of the plastic.
    sketch side on xz({off}) {{ bar = rect(700, 28, center: [0, 17], corner: 3) {holes} }}
    bar = extrude(side, {th})
    {SEAT}''')
ed('hood_back.part',('- repeat(slot(from: [-40, 20], to: [40, 20], width: 10), at: [[-200, 0], [200, 0]])',holes),
 ('  frame seat','  '+'\n  '.join(['frame bolt_%d = place(origin: [%d, %d, 17], z: [0, 1, 0], x: [1, 0, 0])\n  frame nut_%d = place(origin: [%d, -9, 17], z: [0, -1, 0], x: [1, 0, 0])'%(k,x,3 if abs(x) in(178,222) else 1,k,x) for k,x in enumerate(XS)])+'\n  frame seat'))
# --- base: hinge taps, small taps, cable ports
ed('base.part',('  rim = chamfer','''  // Tapped holes in the back edge for the hinges.
  frame back_edge = place(origin: [25, 262.5, -6], z: [0, 1, 0], x: [1, 0, 0])
  hinge_taps = hole(back_edge, at: [[-220, 0], [-180, 0], [180, 0], [220, 0]], thread: "M4", depth: 15)
  small_taps = hole(plate.top, at: [[-287, -105], [-173, -105], [361, -142], [379, -142]], thread: "M4")
  // Cables leave downward, so the hood needs no openings.
  cable_holes = hole(plate.top, at: [[-60, 235], [110, 235], [215, -160]], d: 20)
  rim = chamfer'''),('  frame feet','  frame cables = axis(cable_holes, at: plate.top)\n  frame feet'))
part('cable_port','Кабельный ввод','''material "Rubber" (density: 1150 kg/m3)
    color "#1d1f22"
    bought
    designation "Мембранный кабельный ввод на отверстие 20 мм, чёрный"
    // Closes tight around the cables and lets no light out.
    sketch lip_plan on xy { lip = circle(d: 26) }
    lip = extrude(lip_plan, 2)
    sketch neck_plan on xy { neck = circle(d: 19.6) }
    neck = extrude(neck_plan, 13, down: true)
    '''+SEAT)
# --- relay, fuses, forced switch, reset
part('din_rail','Рейка для реле','''material "1018 steel"
    color "#c9ccd1"
    made by saw
    or made by cut
    // Standard 35 mm rail, cut to length.
    sketch side on yz(-65) { hat = polygon([[-17.5, 7.5], [-17.5, 6.5], [-13.5, 6.5], [-13.5, 0], [13.5, 0], [13.5, 6.5], [17.5, 6.5], [17.5, 7.5], [12.5, 7.5], [12.5, 1], [-12.5, 1], [-12.5, 7.5]]) }
    hat = extrude(side, 130)
    sketch slot_plan on xy(1) { holes = circle(d: 4.5, center: [-57, 0]) + circle(d: 4.5, center: [57, 0]) }
    holes = cut(slot_plan, depth: 1)
    frame screws = spin(place(origin: [57, 0, 1], z: [0, 0, 1], x: [1, 0, 0]), count: 2, about: z)
    frame relay_seat = place(origin: [-18, 0, 7.5], z: [0, 0, 1])
    frame fuse_seat = place(origin: [18, 0, 7.5], z: [0, 0, 1])
    '''+SEAT)
part('safety_relay','Реле безопасности','''material "ABS"
    mass 210 g
    color "#e3c11d"
    bought
    designation "Реле безопасности 24 В, 2 контакта, ручной сброс, ток выше тока лазера"
    // rough: usual 22.5 mm module. One contact cuts the laser, the other the motors.
    sketch plan on xy { body = rect(22.5, 100, corner: 1.5) }
    body = extrude(plan, 114)
    sketch lamps_plan on body.top { lamps = repeat(circle(d: 4), at: [[0, -12], [0, 0], [0, 12]]) }
    lamps = extrude(lamps_plan, 1)
    color lamps "#3c9a5b"
    '''+SEAT)
part('fuse_block','Предохранители','''material "ABS"
    mass 60 g
    color "#33373d"
    bought
    designation "Три клеммы с предохранителем на рейку: лазер, моторы, платы"
    // rough: three fused terminals side by side
    sketch plan on xy { body = rect(26, 46, corner: 1) }
    body = extrude(plan, 48)
    sketch gaps_plan on body.top { gaps = rect(1, 46.2, center: [-4.4, 0]) + rect(1, 46.2, center: [4.4, 0]) }
    gaps = cut(gaps_plan, depth: 14)
    '''+SEAT)
part('door_switch','Концевик крышки с ключом','''material "ABS"
    mass 120 g
    color "#d8b21f"
    bought
    designation "Концевик безопасности с ключом-язычком, принудительное размыкание"
    // rough: pulling the key out forces the contacts apart, even if they stuck
    sketch foot_plan on xy { foot = rect(30, 40, center: [0, 7], corner: 2) - circle(d: 4.5, center: [-9, 20]) - circle(d: 4.5, center: [9, 20]) }
    foot = extrude(foot_plan, 6)
    sketch plan on xy { body = rect(30, 26, corner: 2) }
    body = extrude(plan, 50)
    sketch slot_plan on xy(50) { slit = rect(16, 7) }
    slit = cut(slot_plan, depth: 14)
    frame screw_l = place(origin: [-9, 20, 6], z: [0, 0, 1])
    frame screw_r = place(origin: [9, 20, 6], z: [0, 0, 1])
    '''+SEAT)
part('door_key','Ключ концевика','''material "304 stainless"
    color "#c8452f"
    bought
    designation ""
    // Fixed to the hood front, comes with the switch.
    sketch side on yz(-6) { key = polygon([[-444, 40], [-441.5, 40], [-441.5, 72.5], [-425.5, 72.5], [-425.5, 39], [-423.5, 39], [-423.5, 75], [-444, 75]]) }
    key = extrude(side, 12)
    '''+SEAT)
part('reset_button','Кнопка сброса','''material "ABS"
    mass 6 g
    color "#2a6fd6"
    bought
    designation "Кнопка 10 мм без фиксации, синяя"
    sketch half on xz { half = polygon([[0, 0], [5.5, 0], [5.5, 2], [4, 2], [4, 4], [0, 4]]) }
    body = revolve(half, axis: y)
    '''+SEAT)
ed('panel_box.part',('  frame back','''  frame reset_seat = place(origin: [62, -31, -2], z: [0, -0.1322, 0.9912], x: [1, 0, 0])
  // Wires pass through the back wall, under the plate.
  sketch wires_side on xz(4) { wires = circle(d: 12, center: [-55, -20]) }
  wires = cut(wires_side, depth: 5)
  frame back'''),('"Пульт"','"Пульт"'))
# --- assembly
a=rd('main.asm')
def cut_line(s,key):
    ls=s.split('\n'); n=[l for l in ls if key not in l]; assert len(ls)-len(n)>0,key; return '\n'.join(n)
for k in ('use magnet_b','joint magnet_b_j','use switch_b','at_switch_b'): 
    if k in a: a=cut_line(a,k)
L=[]
def use(n,f,a_,b='seat',c=0,extra=''):
    L.append('  use %s = part("%s.part"%s)'%(n,f,', copies: %d'%c if c else '')); L.append('  joint %s_j = fixed(%s, %s.%s, same_way: true%s)'%(n,a_,n,b,extra))
def wf(n,o,z='[0, 0, 1]'): L.append('  frame %s = place(origin: %s, z: %s, x: [1, 0, 0])'%(n,o,z))
L.append('  // Two bars hold the laser down.')
use('laser_bar_a','laser_bar','las_stand.clamp_a');use('laser_bar_b','laser_bar','las_stand.clamp_b')
use('laser_screws','screw_m4_long','las_stand.clamp_screws',c=4,extra=', offset_a: place(origin: [0, 0, 55], z: [0, 0, 1])');L.append('  fit laser_threads = threaded(laser_screws, las_stand)')
use('shutter_screws','screw_m3','sh_stand.coil_screws',c=2)
use('cable_ports','cable_port','base.cables',c=3)
L.append('  // The relay cuts the laser and the motors together, and only a hand can reset it.')
wf('at_din','[-230, -105, 0]');use('din','din_rail','at_din');use('relay','safety_relay','din.relay_seat');use('fuses','fuse_block','din.fuse_seat')
use('din_screws','screw_m4','din.screws',c=2);L.append('  fit din_threads = threaded(din_screws, base)')
wf('at_door','[370, -162, 0]');use('door','door_switch','at_door');
for s in 'lr': use('door_screw_'+s,'screw_m4','door.screw_'+s);L.append('  fit door_threads_%s = threaded(door_screw_%s, base)'%(s,s))
use('reset','reset_button','panel.reset_seat')
for h in 'ab':
    for s in 'lr': n='hinge_screw_'+h+s;use(n,'screw_m4','hinge_%s.screw_%s'%(h,s));L.append('  fit %s_t = threaded(%s, base)'%(n,n))
L.append('  // Used only while tuning, so it waits on the table in front.')
wf('at_cradle','[155, -255, -30]');use('cradle','pointer_cradle','at_cradle')
M=[];L,M=[],L
use('hood_bar_out','hinge_bar_out','hood_back.seat');use('hood_bar_in','hinge_bar_in','hood_back.seat')
use('leaf_a','hinge_leaf','hood_back.seat',extra=', offset_a: place(origin: [-200, 0, 0], z: [0, 0, 1])')
use('leaf_b','hinge_leaf','hood_back.seat',extra=', offset_a: place(origin: [200, 0, 0], z: [0, 0, 1])')

for k in range(7): use('hood_bolt_%d'%k,'screw_m4','hood_back.bolt_%d'%k);use('hood_nut_%d'%k,'nut_m4','hood_back.nut_%d'%k)
use('door_key','door_key','hood_back.seat',extra=', offset_a: place(origin: [345, 0, 0], z: [0, 0, 1])')
k='  // The hood swings back on two friction hinges.'; assert k in a
a=a.replace(k,'\n'.join(M)+'\n'+k)
k='  pose working'; a=a.replace(k,'\n'.join(L)+'\n'+k)
w('main.asm',a)
