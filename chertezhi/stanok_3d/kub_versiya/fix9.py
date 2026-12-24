# После проверки: пульт с настоящим креплением, защёлка крышки, упоры луча, задние уголки
src=open('fix7.py',encoding='utf8').read().split('# --- laser clamp')[0]; exec(src)
part('panel_box','Пульт','''material "PETG"
    color "#e8e4da"
    made by print(walls: 4, infill: 40)
    or made by print(process: "SLS"), material "PA12"
    // Stands on the table beside the plate: room for the stop button's full depth.
    sketch side on yz(-70) { body = polygon([[0, -30], [0, 0], [-5, 0], [-5, 42], [-60, 34], [-60, -30]]) }
    body = extrude(side, 140)
    sketch hollow_side on yz(67) { hollow = polygon([[-8, -31], [-8, 38.5], [-57, 31.4], [-57, -31]]) }
    hollow = cut(hollow_side, depth: 134)
    frame lid = place(origin: [0, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    stop_hole = hole(lid, at: [[-45, 0]], d: 22.5, depth: 8)
    key_hole = hole(lid, at: [[-8, 0]], d: 16.3, depth: 8)
    lamp_holes = hole(lid, at: [[20, 0], [40, 0]], d: 8.2, depth: 8)
    reset_hole = hole(lid, at: [[58, 0]], d: 10.3, depth: 8)
    // Two screws reach through the front into the edge of the plate.
    sketch back_side on xz(10) { screw_holes = circle(d: 4.5, center: [-24, -6]) + circle(d: 4.5, center: [50, -6]) }
    screw_holes = cut(back_side, depth: 11)
    sketch front_side on xz(61) { key_ports = circle(d: 9, center: [-24, -6]) + circle(d: 9, center: [50, -6]) }
    key_ports = cut(front_side, depth: 6)
    sketch wires_side on xz(10) { wires = circle(d: 12, center: [-55, -20]) }
    wires = cut(wires_side, depth: 11)
    frame stop_seat = place(origin: [-45, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    frame key_seat = place(origin: [-8, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    frame lamp_a = place(origin: [20, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    frame lamp_b = place(origin: [40, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    frame reset_seat = place(origin: [58, -32.5, 38], z: [0, -0.14394, 0.98959], x: [1, 0, 0])
    frame screw_l = place(origin: [-24, -8, -6], z: [0, -1, 0], x: [1, 0, 0])
    frame screw_r = place(origin: [50, -8, -6], z: [0, -1, 0], x: [1, 0, 0])
    frame back = place(origin: [0, 0, 0], z: [0, 0, 1])''')
ed('stop_button.part',('Грибок «стоп» 22 мм, размыкающий','Грибок «стоп» 22 мм с фиксацией, контакт с принудительным размыканием'),('[[0, 0], [14, 0], [14, 4]','[[0, -12], [10.8, -12], [10.8, 0], [14, 0], [14, 4]'))
part('stop_block','Контакты кнопки «стоп»','''material "ABS"
    mass 30 g
    color "#33373d"
    bought
    designation ""
    // Snaps on from below, comes with the button.
    sketch plan on xy(-55) { body = rect(24, 26, corner: 2) }
    body = extrude(plan, 43)
    '''+SEAT)
ed('key_switch.part',('Замок-выключатель 16 мм с ключом','Замок-выключатель 16 мм, ключ вынимается только в положении «выключено»'))
ed('laser.part',('Лазер 532 нм, одночастотный, 100 мВт','Лазер 532 нм, одночастотный, 100 мВт, со встроенным инфракрасным фильтром'))
ed('fuse_block.part',('лазер, затвор, платы','лазер 3 А, затвор 2 А, платы 5 А'))
# hood front: plate behind the handle and latch
ed('hood_front.part',('center: [0, 143.0])','center: [0, 143.0]) - circle(d: 4.5, center: [-60, 60]) - circle(d: 4.5, center: [60, 60]) - circle(d: 4.5, center: [-10, 28]) - circle(d: 4.5, center: [10, 28])'))
part('front_plate','Пластина под ручку и защёлку','''material "6061-T6"
    color "#b9bec5"
    made by saw then drill
    or made by machine
    // Spreads the pull of the handle and the latch, so the plastic doesn't crack.
    sketch side on xz(441) { plate = rect(150, 60, center: [0, 44], corner: 3) - circle(d: 4.5, center: [-60, 60]) - circle(d: 4.5, center: [60, 60]) - circle(d: 4.5, center: [-10, 28]) - circle(d: 4.5, center: [10, 28]) }
    plate = extrude(side, 3)
    frame screw_0 = place(origin: [-60, -441, 60], z: [0, 1, 0], x: [1, 0, 0])
    frame screw_1 = place(origin: [60, -441, 60], z: [0, 1, 0], x: [1, 0, 0])
    frame screw_2 = place(origin: [-10, -441, 28], z: [0, 1, 0], x: [1, 0, 0])
    frame screw_3 = place(origin: [10, -441, 28], z: [0, 1, 0], x: [1, 0, 0])
    '''+SEAT)
ed('hood_handle.part',('bend: 10)','bend: 10)\n  frame ends = place(origin: [0, -447, 60], z: [0, 1, 0], x: [1, 0, 0])\n  end_taps = hole(ends, at: [[-60, 0], [60, 0]], thread: "M4", depth: 14)'),('"Ручка-скоба 120 мм"','"Ручка-скоба 120 мм, под винты M4"'))
part('hood_latch','Защёлка крышки','''material "304 stainless"
    mass 60 g
    color "#d4d7db"
    bought
    designation "Натяжная защёлка с ответным крючком, под винты M4"
    // Pulls the hood down on its seal.
    sketch side on yz(-16) { body = polygon([[-447, 16], [-459, 16], [-459, 40], [-447, 40]]) }
    body = extrude(side, 32)
    frame taps_at = place(origin: [0, -447, 28], z: [0, 1, 0], x: [1, 0, 0])
    taps = hole(taps_at, at: [[-10, 0], [10, 0]], thread: "M4", depth: 11)
    '''+SEAT)
part('latch_loop','Петля защёлки','''material "304 stainless"
    color "#d4d7db"
    bought
    designation ""
    // Drawn latched. A hand swings it off the hook before the hood lifts.
    sketch side on xz(5) { hoop = rect(24, 21.4, center: [0, 4.9]) - rect(18, 15.4, center: [0, 4.9]) }
    hoop = extrude(side, 2)
    '''+SEAT)
part('latch_keeper','Крючок защёлки','''material "304 stainless"
    color "#d4d7db"
    bought
    designation ""
    // Screwed to the front edge of the plate, comes with the latch.
    sketch side on yz(-8) { hook = polygon([[0, -9.5], [0, -0.5], [-10, -0.5], [-10, -5.5], [-8, -5.5], [-8, -2.5], [-2, -2.5], [-2, -9.5]]) }
    hook = extrude(side, 16)
    sketch ear_side on xz { ears = rect(44, 9, center: [0, -5]) - circle(d: 4.5, center: [-16, -5]) - circle(d: 4.5, center: [16, -5]) }
    ears = extrude(ear_side, 2)
    frame screw_l = place(origin: [-16, -2, -5], z: [0, -1, 0], x: [1, 0, 0])
    frame screw_r = place(origin: [16, -2, -5], z: [0, -1, 0], x: [1, 0, 0])
    '''+SEAT)
STOP='''material "6061-T6"
    color "#2b2f35"
    made by saw then drill
    or made by machine
    // Black metal behind the mirror: a stray beam ends here, not on the plastic hood.
    '''
part('beam_stop_a','Упор луча за первым зеркалом',STOP+'''sketch wall_side on yz { wall = rect(116, 98, center: [0, 51]) }
    wall = extrude(wall_side, 2, down: true)
    sketch foot_plan on xy { foot = rect(25, 32, center: [10.5, 42]) - circle(d: 4.5, center: [12, 34]) - circle(d: 4.5, center: [12, 50]) }
    foot = extrude(foot_plan, 2)
    frame screw_l = place(origin: [12, 34, 2], z: [0, 0, 1])
    frame screw_r = place(origin: [12, 50, 2], z: [0, 0, 1])
    '''+SEAT)
part('beam_stop_b','Упор луча за вторым зеркалом',STOP+'''sketch wall_side on xz { wall = rect(70, 100, center: [0, 50]) }
    wall = extrude(wall_side, 2)
    sketch foot_plan on xy { foot = rect(70, 25, center: [0, -12.5]) - circle(d: 4.5, center: [-24, -14]) - circle(d: 4.5, center: [24, -14]) }
    foot = extrude(foot_plan, 2)
    frame screw_l = place(origin: [-24, -14, 2], z: [0, 0, 1])
    frame screw_r = place(origin: [24, -14, 2], z: [0, 0, 1])
    '''+SEAT)
ed('base.part',('[379, -142]]','[379, -142], [-327, 189], [-327, 205], [-320, -61], [-272, -61]]'),
 ('  small_taps','  frame front_edge = place(origin: [25, -187.5, -5], z: [0, -1, 0], x: [1, 0, 0])\n  latch_taps = hole(front_edge, at: [[-16, 0], [16, 0]], thread: "M4", depth: 15)\n  frame panel_edge = place(origin: [310, -187.5, -6], z: [0, -1, 0], x: [1, 0, 0])\n  panel_taps = hole(panel_edge, at: [[-24, 0], [50, 0]], thread: "M4", depth: 13)\n  small_taps'))
L=[]
def use(n,f,at,b='seat',extra=''): L.append('  use %s = part("%s.part")'%(n,f)); L.append('  joint %s_j = fixed(%s, %s.%s, same_way: true%s)'%(n,at,n,b,extra))
def scr(n,at,into): use(n,'screw_m4',at); L.append('  fit %s_t = threaded(%s, %s)'%(n,n,into))
use('stop_block','stop_block','panel.stop_seat')
scr('panel_screw_l','panel.screw_l','base'); scr('panel_screw_r','panel.screw_r','base')
wf=lambda n,o: L.append('  frame %s = place(origin: %s, z: [0, 0, 1], x: [1, 0, 0])'%(n,o))
wf('at_keeper','[25, -187.5, 0]'); use('keeper','latch_keeper','at_keeper'); use('latch_loop','latch_loop','keeper.seat'); scr('keeper_screw_l','keeper.screw_l','base'); scr('keeper_screw_r','keeper.screw_r','base')
wf('at_stop_a','[-339, 155, 0]'); use('beam_stop_a','beam_stop_a','at_stop_a')
wf('at_stop_b','[-296, -47, 0]'); use('beam_stop_b','beam_stop_b','at_stop_b')
for s in 'ab':
    for k in 'lr': scr(f'beam_stop_{s}_{k}',f'beam_stop_{s}.screw_{k}','base')
H=len(L)
B=', offset_a: place(origin: [0, -450, 0], z: [0, 0, 1], x: [-1, 0, 0])'
use('corner_c','hood_corner','hood_back.seat','seat',B)
L.append('  use corner_d = part("hood_corner.part", mirror: yz)'); L.append('  joint corner_d_j = fixed(hood_back.seat, corner_d.seat, same_way: true%s)'%B)
use('front_plate','front_plate','hood_back.seat'); use('hood_latch','hood_latch','hood_back.seat')
for k in range(4): scr(f'front_screw_{k}',f'front_plate.screw_{k}','hood_handle' if k<2 else 'hood_latch')
a=rd('main.asm'); k='  pose working'; assert a.count(k)==1
w('main.asm',a.replace(k,'\n'.join(L)+'\n'+k))
