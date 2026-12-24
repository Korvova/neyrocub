import math,sys,os
P=sys.argv[1]
def w(n,s): open(os.path.join(P,n+'.txt'),'w',encoding='utf8',newline='\n').write(s.strip('\n')+'\n')
DARK='#4b535e'; ALU='#b9bec5'
PRN='material "PETG"\n  color "%s"\n  made by print(walls: 4, infill: 40)\n  or made by print(process: "SLS"), material "PA12"\n  or made by machine, material "6061-T6"'%DARK
MIL='material "6061-T6"\n  color "%s"\n  made by machine\n  or made by cast, material "6061-T6"'%ALU
FOOT='frame foot = place(origin: [0, 0, 0], z: [0, 0, 1])'
def part(name,title,body): w(name+'.part','partdown 2\npart "%s" {\n  %s\n}'%(title,body.strip().replace('\n    ','\n  ')))

# ---------- where everything stands: name -> (part, x, y, turn deg, slots in the part's own axes)
S45=math.sqrt(.5)
lens_slots=[[-0,-34],[0,34]]
ms=[[-19,-17],[-19,17]]
stands=[
 ('m1','mirror_post',-296,130,-45),('m2','mirror_post',-296,0,45),
 ('b1','splitter_stand',-232,130,45),('m3','mirror_post',-232,185,-45),('m4','mirror_post',269,185,225),
 ('obj1','objective_stand',-262,0,0),('obj2','objective_stand',269,62,-90),
 ('col','lens_stand',-101,0,0),('l1','lens_stand',74,0,0),
 ('screen','screen_frame',-76,0,0),('portal','portal',169,0,0),('mask','mask',211.5,0,0),
 ('comb','combiner_stand',269,0,45),('cam','camera_stand',294,-5.84,-4.77),
 ('las','laser_stand',-79,130,0),('sh','shutter_post',-192,130,0),('dump','beam_dump',269,-72,0),
 ('tray','tray',30,-146,0)]
slots={'splitter_stand':[[-3,-28],[-3,28]],'mirror_post':[[-34,0],[4,-19],[4,19]],'objective_stand':[[6,-24],[6,24]],'lens_stand':[[0,-50],[0,50]],
 'screen_frame':[[-15,-80],[-15,80],[15,-80],[15,80]],
 'portal':[[-14,-78],[-14,78],[39,-78],[39,78]],'mask':[[-11,-38],[-11,2]],
 'combiner_stand':[[-2,-38],[-2,38]],'camera_stand':[[30,-34],[30,34],[72,-34],[72,34]],
 'laser_stand':[[-88,0],[88,-17],[88,17]],'shutter_post':[[0,-26],[0,26]],'beam_dump':[[-35,0],[35,0]],
 'tray':[[-142,0],[142,0]]}
pts=[]
for n,p,x,y,t in stands:
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t))
    for a,b in slots[p]: pts.append([round(x+a*c-b*s,2),round(y+a*s+b*c,2)])
def lst(l): return '['+', '.join('[%g, %g]'%tuple(q) for q in l)+']'

part('base','Основание',f'''
    material "6061-T6"
    color "#a9afb7"
    made by saw then drill then thread
    or made by machine
    or made by waterjet then thread
    param thick: length = 10 in 8..15 "Толщина плиты"
    // A stiff plate keeps every mount where it was tuned.
    sketch plan on xy {{ outline = rect(750, 450, center: [25, 37.5], corner: 12) }}
    plate = extrude(plan, thick, down: true)
    // One tapped hole for each mount screw.
    let spots = {lst(pts)}
    holes = hole(plate.top, at: spots, thread: "M6")
    // Rubber feet screw in from below.
    feet_holes = hole(plate.bottom, at: [[-320, 157.5], [25, 157.5], [370, 157.5], [-320, -232.5], [25, -232.5], [370, -232.5]], thread: "M5", depth: 8)
    rim = chamfer(edges(plate.top, plate.sides), 1)
    frame taps = axis(holes, at: plate.top)
    frame feet = axis(feet_holes, at: plate.bottom)
''')
part('foot','Резиновая ножка','''
    material "Rubber" (density: 1150 kg/m3)
    color "#2b2c2e"
    bought
    designation "Виброножка 30×20 мм, M5"
    // Soft feet take up shakes from the table.
    sketch side on xz { half = polygon([[0, 0], [15, 0], [13, -20], [0, -20]]) }
    body = revolve(side, axis: y)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, -1])
''')
part('screw_m6','Винт M6','''
    material "304 stainless"
    color "#d4d7db"
    bought
    designation "ISO 7380 M6 × 16 с шайбой"
    // rough: thread and hex socket simplified
    sketch rod_plan on xy(8) { rod = circle(d: 6) }
    rod = extrude(rod_plan, 16, down: true)
    sketch washer_plan on xy(8) { washer = circle(d: 12) }
    washer = extrude(washer_plan, 1.2)
    sketch head_plan on xy(9.2) { head = circle(d: 10.5) }
    head = extrude(head_plan, 3.3)
    soft = fillet(edges(head.top, head.sides), 2)
    sketch hex_plan on head.top { hex = ngon(6, across: 4) }
    socket = cut(hex_plan, depth: 2)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
def slot(l,ax='x',L=8):
    r=[]
    for i,(a,b) in enumerate(l):
        d=(L/2,0) if ax=='x' else (0,L/2)
        r.append(f's{i} = slot(from: [{a-d[0]:g}, {b-d[1]:g}], to: [{a+d[0]:g}, {b+d[1]:g}], width: 6.6)')
    return '\n      '.join(r)

# laser
part('laser','Зелёный лазер','''
    material "6061-T6"
    mass 700 g
    color "#23272d"
    bought
    designation "Лазер 532 нм, одночастотный, 100 мВт"
    // rough: outer size of a typical module, check yours
    sketch side on yz(-80) { outline = rect(50, 50, corner: 3) }
    body = extrude(side, 160)
    // Fins shed the heat.
    sketch fin_plan on yz(60) { gaps = repeat(rect(3, 14, center: [0, 22]), at: row(from: [-18, 0], to: [18, 0], count: 7)) }
    fins = cut(fin_plan, depth: -0) 
    sketch nose_plan on yz(-80) { nose = circle(d: 22) }
    nose = extrude(nose_plan, 6, down: true)
    sketch bore_plan on yz(-86) { bore = circle(d: 5) }
    sticker = chamfer(edges(nose.end, nose.sides), 1.5)
    frame seat = place(origin: [0, 0, -25], z: [0, 0, 1])
'''.replace('    fins = cut(fin_plan, depth: -0) \n','    fins = cut(fin_plan, depth: 120)\n').replace('    sketch bore_plan on yz(-86) { bore = circle(d: 5) }\n','    beam_hole = hole(nose.end, at: [0, 0], d: 5, depth: 12)\n'))
part('laser_stand','Подставка лазера',f'''
    {MIL}
    // Lifts the laser to the common beam height and cools it.
    sketch foot_plan on xy {{
      foot = rect(200, 50, corner: 6)
      {slot(slots['laser_stand'],'y',8)}
      outline = foot - s0 - s1 - s2
    }}
    foot = extrude(foot_plan, 8)
    sketch block_plan on xy {{ block = rect(150, 50) }}
    block = extrude(block_plan, 40)
    sketch tunnel_plan on xz(25) {{ tunnels = repeat(rect(18, 20, center: [0, 22], corner: 3), at: row(from: [-54, 0], to: [54, 0], count: 5)) }}
    tunnels = cut(tunnel_plan)
    {FOOT.replace('foot =','base =')}
    frame top_seat = place(origin: [0, 0, 40], z: [0, 0, 1])
''')
part('shutter_post','Стойка затвора',f'''
    {PRN}
    // Holds the shutter magnet beside the beam.
    sketch foot_plan on xy {{
      foot = rect(22, 70, corner: 6)
      {slot(slots['shutter_post'],'y',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    sketch post_plan on xy {{ post = rect(12, 34, corner: 3) }}
    post = extrude(post_plan, 46)
    // The beam passes above, the motor sits in this pocket.
    sketch pocket on xz(20) {{ pocket = circle(d: 0.1, center: [0, 200]) }}
    {FOOT.replace('foot =','base =')}
    frame coil_seat = place(origin: [0, 0, 46], z: [0, 0, 1])
'''.replace('    // The beam passes above, the motor sits in this pocket.\n    sketch pocket on xz(20) { pocket = circle(d: 0.1, center: [0, 200]) }\n',''))
part('shutter_coil','Магнит затвора','''
    material "1018 steel"
    mass 45 g
    color "#8d6a2f"
    bought
    designation "Поворотный соленоид 5 В с возвратной пружиной"
    // rough: simple body, the spring that shuts it is inside
    sketch plan on xy { body = rect(12, 26, corner: 2) }
    body = extrude(plan, 10)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
    frame shaft = place(origin: [-6, 11, 5], z: [-1, 0, 0], x: [0, 0, 1])
''')
part('shutter_flag','Флажок затвора','''
    material "6061-T6"
    color "#c8452f"
    made by laser
    or made by cut
    // Covers the beam when the power is off.
    sketch plan on xy { arm = slot(from: [0, 0], to: [14, -11], width: 7, end_width: 18) }
    flag = extrude(plan, 1.5)
    frame hub = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
''')
# mirror post
part('mirror_post','Стойка зеркала',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    // Slots let the mirror be slid while tuning.
    sketch foot_plan on xy {{
      foot = polygon([[-43, -11], [-22, -26], [11, -26], [11, 26], [-22, 26], [-43, 11]], corner: 3)
      {slot(slots['mirror_post'],'x',4)}
      outline = foot - s0 - s1 - s2
    }}
    foot = extrude(foot_plan, 8)
    sketch post_plan on xy {{ post = rect(12, 34, center: [-20, 0], corner: 2) }}
    post = extrude(post_plan, beam - 20)
    sketch brace_side on xz {{ brace = polygon([[-15, 7], [-2, 7], [-15, 34]]) }}
    brace = extrude(brace_side, 8, both: true)
    {FOOT.replace('foot =','base =')}
    frame head = place(origin: [0, 0, beam], z: [0, 0, 1])
''')
part('splitter_stand','Стойка делителя 90 на 10',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(18, 72, center: [-3, 0], corner: 6)
      {slot(slots['splitter_stand'],'y',4)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // Thin and open behind, so most of the light goes straight on.
    sketch wall_side on yz(-6) {{ wall = rect(34, 84, center: [0, 42], corner: 3) - circle(d: 22, center: [0, beam]) }}
    wall = extrude(wall_side, 6)
    sketch seat_side on yz {{ seat_cut = circle(d: 25.6, center: [0, beam]) }}
    seat_cut = cut(seat_side, depth: 3)
    {FOOT.replace('foot =','base =')}
    frame head = place(origin: [0, 0, beam], z: [0, 0, 1])
''')
part('mirror_mount','Держатель зеркала с винтами','''
    material "6061-T6"
    color "#23272d"
    bought
    designation "Кинематический держатель для оптики 25,4 мм"
    // Two plates on springs: knobs tilt the front one.
    sketch front_plan on yz(-11) { front = rect(40, 40, corner: 3) - circle(d: 25.6) }
    front = extrude(front_plan, 10)
    sketch back_plan on yz(-26) { back = rect(40, 40, corner: 3) - circle(d: 20) }
    back = extrude(back_plan, 10)
    let corners = [[-15, 15], [15, 15], [15, -15]]
    sketch pin_plan on yz(-17) { pins = repeat(circle(d: 5), at: corners) }
    pins = extrude(pin_plan, 7)
    sketch knob_plan on yz(-38) { knobs = repeat(circle(d: 9), at: corners) }
    knobs = extrude(knob_plan, 13)
    color knobs.sides "#c9a24a"
    color knobs.start "#c9a24a"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('mirror','Зеркало 25 мм','''
    material "Glass" (density: 2510 kg/m3)
    color "#cfe3ee"
    bought
    designation "Зеркало плоское 25,4 × 6 мм, для 532 нм"
    // The front face is the mirror.
    sketch plan on yz(-6) { disc = circle(d: 25.4) }
    disc = extrude(plan, 6)
    rim = chamfer(edges(disc.end, disc.sides), 0.4)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('splitter','Делитель луча 90 на 10','''
    material "Glass" (density: 2510 kg/m3)
    color "#9fd8c0"
    bought
    designation "Светоделитель 25,4 мм, 90:10, 45°, 532 нм"
    // Sends a tenth of the light around the cube.
    sketch plan on yz(-3) { disc = circle(d: 25.4) }
    disc = extrude(plan, 3)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('objective_stand','Стойка микрообъектива',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(26, 66, center: [6, 0], corner: 8)
      {slot(slots['objective_stand'],'x',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // The ring grips the objective.
    sketch body_side on yz(-7) {{ body = circle(d: 38, center: [0, beam]) + polygon([[-15, 0], [15, 0], [10, beam], [-10, beam]]) - circle(d: 24.2, center: [0, beam]) }}
    body = extrude(body_side, 14)
    {FOOT.replace('foot =','base =')}
    frame bore = place(origin: [0, 0, beam], z: [0, 0, 1])
''')
part('objective','Микрообъектив 40×','''
    material "360 brass"
    mass 95 g
    color "#d9dbde"
    bought
    designation "Микрообъектив 40×, 0,65, резьба RMS"
    // Squeezes the thin beam to a point, after which it spreads.
    sketch half on xz { half = polygon([[-16, 4], [-16, 12], [6, 12], [7.5, 9], [10, 4], [10, 2], [-10, 2]]) }
    body = revolve(half, axis: x)
    color body.sides "#d9dbde"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('pinhole','Точечное отверстие','''
    material "304 stainless"
    color "#50565e"
    bought
    designation "Диафрагма 10 мкм в оправе 25 мм"
    // Cleans the beam. The real hole is 0.01 mm, drawn larger.
    // rough: hole drawn as 1 mm to be seen
    sketch plan on yz { disc = circle(d: 25) - circle(d: 1) }
    disc = extrude(plan, 2)
    sketch rim_plan on yz(-4) { ring = circle(d: 34) - circle(d: 24.6) }
    ring = extrude(rim_plan, 6)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('lens_stand','Стойка линзы',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(34, 122, corner: 10)
      {slot(slots['lens_stand'],'x',12)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // The ring holds the lens against an inner lip.
    sketch ring_side on yz(-10) {{ body = circle(d: 90, center: [0, beam]) + polygon([[-38, 0], [38, 0], [30, beam - 34], [-30, beam - 34]]) - circle(d: 73, center: [0, beam]) }}
    ring = extrude(ring_side, 20)
    sketch seat_side on yz(10) {{ pocket = circle(d: 75.4, center: [0, beam]) }}
    pocket = cut(seat_side, depth: 17)
    soft = fillet(edges(ring.start + ring.end, ring.side(body.rim)), 1.5)
    {FOOT.replace('foot =','base =')}
    frame bore = place(origin: [0, 0, beam], z: [0, 0, 1])
'''.replace('    soft = fillet(edges(ring.start + ring.end, ring.side(body.rim)), 1.5)\n',''))
part('lens','Линза 75 мм','''
    material "Glass" (density: 2510 kg/m3)
    color "#bfe0ea"
    bought
    designation "Линза-ахромат 75 мм, фокус 150 мм, покрытие для 532 нм"
    // Turns each lit dot into its own angle.
    sketch half on xz { half = path([-7, 0], arc([-3, 37.5], center: [170.78125, 0], way: cw), line([3, 37.5]), arc([7, 0], center: [-170.78125, 0], way: cw)) }
    lens = revolve(half, axis: x)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('lens_ring','Прижимное кольцо линзы',f'''
    {PRN}
    // Keeps the lens on its lip.
    sketch plan on yz(4) {{ ring = circle(d: 75) - circle(d: 69) }}
    ring = extrude(plan, 6)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('screen_frame','Рамка экрана',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(48, 34, center: [0, 80], corner: 6) + rect(48, 34, center: [0, -80], corner: 6)
      {slot(slots['screen_frame'],'x',6)}
      outline = foot - s0 - s1 - s2 - s3
    }}
    foot = extrude(foot_plan, 8)
    sketch wall_side on yz(-7) {{ wall = rect(156, 200, center: [0, 100], corner: [0.01, 0.01, 10, 10]) }}
    wall = extrude(wall_side, 14)
    // The bare panel slides in from above.
    sketch slit_plan on xy(212) {{ slit = rect(3, 144) }}
    slit = extrude(slit_plan, 1)
    // Only this window is lit: words on one half, weights on the other.
    sketch window_side on yz {{ window = rect(56, 42, center: [0, beam], corner: 2) }}
    window = cut(window_side)
    sketch relief_side on yz {{ relief = rect(112, 74, center: [0, 146], corner: 8) }}
    relief = cut(relief_side)
    {FOOT.replace('foot =','base =')}
    frame slot_floor = place(origin: [0, 0, 12], z: [0, 0, 1])
'''.replace('slit = extrude(slit_plan, 1)','slit = cut(slit_plan, depth: 200)').replace(', corner: [0.01, 0.01, 10, 10]',''))
part('screen','Экран от фотопринтера','''
    material "Glass" (density: 2510 kg/m3)
    color "#1c2230"
    bought
    designation "Монохромный ЖК 10,1 дюйма 16K от фотополимерного принтера"
    param width: length = 143 in 100..150 "Ширина"
    param height: length = 240 in 150..260 "Высота"
    // rough: size of a common 10.1 inch panel, check yours
    sketch side on yz(-1.2) { panel = rect(width, height, center: [0, height / 2]) }
    panel = extrude(side, 2.4)
    // Shows the area that works here: words left, weights right.
    sketch words_side on yz(1.2) { words = rect(25, 36, center: [-12.5, 53]) }
    words = extrude(words_side, 0.05)
    sketch weights_side on yz(1.2) { weights = rect(25, 36, center: [12.5, 53]) }
    weights = extrude(weights_side, 0.08)
    color words "#3fd07a"
    color weights "#8a97a8"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
# portal: local x0 = world 165
part('portal','Портал подъёма',f'''
    {PRN}
    // Two legs let the light through between them.
    sketch foot_plan on xy {{
      feet = rect(72, 40, center: [12.5, 78], corner: 6) + rect(72, 40, center: [12.5, -78], corner: 6)
      {slot(slots['portal'],'y',6)}
      outline = feet - s0 - s1 - s2 - s3
    }}
    feet = extrude(foot_plan, 8)
    sketch gate_side on yz {{ gate = rect(168, 212, center: [0, 106], corner: 4) - rect(116, 197, center: [0, 96.5]) }}
    gate = extrude(gate_side, 25)
    // The lift motor hangs under this shelf, below the light.
    sketch shelf_plan on xy(40) {{ shelf = rect(42, 118, center: [11, 0]) - circle(d: 23, center: [11, 36]) - repeat(circle(d: 3.4, center: [11, 36]), at: grid(center: [0, 0], count: [2, 2], step: [31, 31])) }}
    shelf = extrude(shelf_plan, 5)
    // Upper support of the lead screw.
    top_bearing = hole(gate.top, at: [11, 36], d: 8.3)
    {FOOT.replace('foot =','base =')}
    frame rails = place(origin: [25, 0, 146], z: [1, 0, 0], x: [0, 0, 1])
    frame lift_motor = place(origin: [11, 36, 40], z: [0, 0, 1])
    frame lift_axis = place(origin: [38, 0, 140], z: [0, 0, 1], x: [1, 0, 0])
''')
part('rail','Рельс MGN12','''
    material "Bearing steel" (density: 7800 kg/m3)
    color "#cdd1d6"
    bought
    designation "Рельс MGN12 × {length} мм с кареткой MGN12H"
    param length: length = 105 in 80..150 "Длина рельса"
    // Guides the lift without play.
    sketch plan on xy { rail = rect(length, 12) }
    rail = extrude(plan, 8)
    screws = hole(rail.top, at: row(from: [-40, 0], to: [40, 0], count: 4), d: 3.5, counterbore_d: 6, counterbore_depth: 4.5)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('block','Каретка MGN12H','''
    material "Bearing steel" (density: 7800 kg/m3)
    color "#8f969f"
    bought
    designation ""
    // rough: ball tracks left out
    sketch side on yz(-22.7) { body = rect(27, 10, center: [0, 8], corner: 1) - rect(12.4, 6, center: [0, 5.3]) }
    body = extrude(side, 45.4)
    taps = hole(body.top, at: grid(center: [0, 0], count: [2, 2], step: [20, 20]), d: 2.5, depth: 3.5)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('lift_motor','Мотор подъёма','''
    material "Steel" (density: 7000 kg/m3)
    mass 280 g
    color "#2a2d32"
    bought
    designation "Шаговый мотор NEMA17, 38 мм, с винтом T8×2, 160 мм"
    // rough: the usual NEMA17 outline
    sketch plan on xy { body = rect(42, 42, corner: 4) }
    body = extrude(plan, 38, down: true)
    sketch collar_plan on xy { collar = circle(d: 22) }
    collar = extrude(collar_plan, 2)
    // The screw is one piece with the motor.
    sketch screw_plan on xy { screw = circle(d: 8) }
    screw = extrude(screw_plan, 167)
    color screw.sides "#c7a24b"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
# carriage: local origin = wheel axis at x of block tops (world 203), axes = world
part('carriage','Подъёмная плита',f'''
    {MIL}
    // Carries the wheel up and down on the two rails.
    sketch side on yz {{
      plate = rect(168, 58, center: [0, 7], corner: 8)
      bore = circle(d: 30)
      lift_bolts = repeat(circle(d: 3.4), at: grid(center: [-70, 6], count: [2, 2], step: [20, 20])) + repeat(circle(d: 3.4), at: grid(center: [70, 6], count: [2, 2], step: [20, 20]))
      motor_bolts = repeat(circle(d: 3.4), at: grid(center: [0, 0], count: [2, 2], step: [31, 31]))
      outline = plate - bore - lift_bolts - motor_bolts
    }}
    plate = extrude(side, 7)
    // This arm reaches the lead screw.
    sketch arm_plan on xy(24) {{ arm = rect(42, 24, center: [-21, 36], corner: 2) - circle(d: 10.4, center: [-27, 36]) }}
    arm = extrude(arm_plan, 8)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
    frame drive = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
    frame nut_seat = place(origin: [-27, 36, 24], z: [0, 0, -1])
''')
part('nut','Гайка T8 без люфта','''
    material "360 brass"
    color "#c7a24b"
    bought
    designation "Гайка T8×2 безлюфтовая"
    sketch plan on xy { flange = circle(d: 22) - circle(d: 8.3) }
    flange = extrude(plan, 3.5)
    sketch neck_plan on xy { neck = circle(d: 10.2) - circle(d: 8.3) }
    neck = extrude(neck_plan, 10, down: true)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('wheel_motor','Мотор колеса с редуктором','''
    material "Steel" (density: 7000 kg/m3)
    mass 650 g
    color "#2a2d32"
    bought
    designation "NEMA17 с волновым редуктором 50:1 или 100:1"
    // rough: outline of a small harmonic gearmotor, check yours
    sketch gear_plan on xy { box = rect(42, 42, corner: 5) }
    gear = extrude(gear_plan, 33, down: true)
    sketch motor_plan on xy(-34) { motor = rect(42, 42, corner: 4) }
    motor = extrude(motor_plan, 34, down: true)
    sketch neck_plan on xy(-35) { neck = circle(d: 36) }
    neck = extrude(neck_plan, 3)
    color gear "#9aa1aa"
    // The slow output that turns the wheel.
    sketch out_plan on xy { out = circle(d: 28) }
    out = extrude(out_plan, 11)
    taps = hole(out.end, at: ring(center: [0, 0], d: 20, count: 6), thread: "M3", depth: 6)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
    frame out_face = place(origin: [0, 0, 11], z: [0, 0, 1], x: [1, 0, 0])
''')
# wheel: local z = +x world, plates in pockets from top
part('wheel','Колесо с пластинами',f'''
    material "6061-T6"
    color "#d6dade"
    made by machine
    or made by print(walls: 5, infill: 60), material "PETG", warning "Напечатанное колесо может вести от тепла"
    param d: length = 226 in 220..240 "Диаметр колеса"
    param reach: length = 75 in 72..80 "Центр пластины от оси"
    param plate_side: length = 50 in 40..50 "Сторона пластины"
    param thick: length = 10 in 10..14 "Толщина колеса"
    // Turning this disc chooses the plate, lifting it chooses the row.
    sketch plan on xy {{ disc = circle(d: d) }}
    disc = extrude(plan, thick)
    // Pockets from the camera side, with a thin lip below.
    sketch pocket_plan on disc.top {{ pockets = spin(rect(plate_side + 0.4, plate_side + 0.4, center: [reach, 0], corner: 2), count: 6) }}
    pockets = cut(pocket_plan, depth: thick - 1.7)
    sketch light_plan on disc.top {{ lights = spin(rect(plate_side - 6, plate_side - 6, center: [reach, 0], corner: 3), count: 6) }}
    lights = cut(light_plan)
    // Seat of the small word cube, and an empty window for tuning.
    let word_at = [88 * cos(30 deg), 88 * sin(30 deg)]
    sketch word_plan on disc.top {{ word = rect(10.3, 10.3, center: word_at, corner: 1, turn: 30 deg) }}
    word = cut(word_plan, depth: thick - 1.5)
    sketch word_light_plan on disc.top {{ word_light = rect(8, 8, center: word_at, corner: 1, turn: 30 deg) + circle(d: 10, center: [88 * cos(90 deg), 88 * sin(90 deg)]) }}
    word_light = cut(word_light_plan)
    // Bolts onto the slow gearbox.
    hub_bolts = hole(disc.top, at: ring(center: [0, 0], d: 20, count: 6), d: 3.4, counterbore_d: 6, counterbore_depth: 4)
    // Washers under these screws hold the plates in.
    clip_taps = hole(disc.top, at: ring(center: [0, 0], d: 212, count: 6), thread: "M3", depth: 7)
    inner_taps = hole(disc.top, at: ring(center: [0, 0], d: 92, count: 6), thread: "M3", depth: 7)
    rim = fillet(edges(disc.top + disc.bottom, disc.sides), 1.5)
    frame hub = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
    frame plate_seats = spin(place(origin: [reach, 0, 2], z: [0, 0, 1], x: [1, 0, 0]), count: 6, about: z)
    frame mask_seats = spin(place(origin: [reach, 0, 1.7], z: [0, 0, 1], x: [1, 0, 0]), count: 6, about: z)
    frame word_seat = place(origin: [word_at[0], word_at[1], 1.5], z: [0, 0, 1], x: [cos(30 deg), sin(30 deg), 0])
    frame clips = axis(clip_taps, at: disc.top)
    frame inner_clips = axis(inner_taps, at: disc.top)
''')
part('plate','Пластина-память 50×50×8','''
    material "PMMA" (density: 1190 kg/m3)
    color "#f2a51e"
    made by cast then grind
    or made by saw then grind
    param side: length = 50 in 40..50 "Сторона"
    param thick: length = 8 in 1.5..8 "Толщина"
    // Weights are written through its whole thickness.
    sketch plan on xy { slab = rect(side, side) }
    slab = extrude(plan, thick)
    edge_break = fillet(edges(slab, vertical), 2.5)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('plate_mask','Чёрная накладка с окошками','''
    material "PET film" (density: 1380 kg/m3)
    color "#202226"
    made by laser
    or made by cut
    param side: length = 50 in 40..50 "Сторона"
    // One window for each place, turned to face the wheel's axle.
    sketch plan on xy {
      sheet = rect(side, side, corner: 2.5)
      w00 = rect(5.7, 4.2, center: [-16.5, -16.5], turn: -15.75 deg)
      w01 = rect(5.7, 4.2, center: [-16.5, -5.5], turn: -5.37 deg)
      w02 = rect(5.7, 4.2, center: [-16.5, 5.5], turn: 5.37 deg)
      w03 = rect(5.7, 4.2, center: [-16.5, 16.5], turn: 15.75 deg)
      w10 = rect(5.7, 4.2, center: [-5.5, -16.5], turn: -13.36 deg)
      w11 = rect(5.7, 4.2, center: [-5.5, -5.5], turn: -4.52 deg)
      w12 = rect(5.7, 4.2, center: [-5.5, 5.5], turn: 4.52 deg)
      w13 = rect(5.7, 4.2, center: [-5.5, 16.5], turn: 13.36 deg)
      w20 = rect(5.7, 4.2, center: [5.5, -16.5], turn: -11.58 deg)
      w21 = rect(5.7, 4.2, center: [5.5, -5.5], turn: -3.91 deg)
      w22 = rect(5.7, 4.2, center: [5.5, 5.5], turn: 3.91 deg)
      w23 = rect(5.7, 4.2, center: [5.5, 16.5], turn: 11.58 deg)
      w30 = rect(5.7, 4.2, center: [16.5, -16.5], turn: -10.22 deg)
      w31 = rect(5.7, 4.2, center: [16.5, -5.5], turn: -3.44 deg)
      w32 = rect(5.7, 4.2, center: [16.5, 5.5], turn: 3.44 deg)
      w33 = rect(5.7, 4.2, center: [16.5, 16.5], turn: 10.22 deg)
      outline = sheet - w00 - w01 - w02 - w03 - w10 - w11 - w12 - w13 - w20 - w21 - w22 - w23 - w30 - w31 - w32 - w33
    }
    sheet = extrude(plan, 0.3)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('word_cube','Кубик слов 10 мм','''
    material "PMMA" (density: 1190 kg/m3)
    color "#e2641c"
    made by cast then grind
    // Turns meaning back into words.
    sketch plan on xy { cube = rect(10, 10) }
    cube = extrude(plan, 10)
    edge_break = chamfer(edges(cube, vertical), 1)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('clip','Винт M3 с шайбой','''
    material "304 stainless"
    color "#c7a24b"
    bought
    designation "M3 × 6 с широкой шайбой 9 мм"
    sketch washer_plan on xy { washer = circle(d: 9) }
    washer = extrude(washer_plan, 0.8)
    sketch rod_plan on xy { rod = circle(d: 2.4) }
    rod = extrude(rod_plan, 5, down: true)
    sketch head_plan on xy(0.8) { head = circle(d: 5.5) }
    head = extrude(head_plan, 2)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('mask','Общая заслонка места',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    param wide: length = 9.4 in 4..14 "Ширина окошка"
    param tall: length = 9.6 in 4..14 "Высота окошка"
    sketch foot_plan on xy {{
      foot = rect(22, 62, center: [-10, -17], corner: 6)
      {slot(slots['mask'],'y',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // Stops the light that would spill onto far places.
    sketch wall_side on yz(-1.5) {{ wall = rect(36, 74, center: [0, 37]) - rect(wide, tall, center: [0, beam]) }}
    wall = extrude(wall_side, 3)
    {FOOT.replace('foot =','base =')}
''')
part('combiner_stand','Стойка светоделителя',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(18, 94, center: [-2, 0], corner: 6)
      {slot(slots['combiner_stand'],'y',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // An open frame, so light crosses it both ways.
    sketch wall_side on yz(-6) {{ wall = rect(60, 92, center: [0, 46], corner: 2) - rect(44, 44, center: [0, beam]) }}
    wall = extrude(wall_side, 6)
    sketch seat_side on yz {{ seat_cut = rect(50.4, 60, center: [0, beam + 4.8]) }}
    seat_cut = cut(seat_side, depth: 3)
    {FOOT.replace('foot =','base =')}
    frame glass_seat = place(origin: [0, 0, beam], z: [0, 0, 1])
''')
part('combiner','Светоделитель 50 мм','''
    material "Glass" (density: 2510 kg/m3)
    color "#9fd8c0"
    bought
    designation "Светоделитель 50 × 50 × 3 мм, 50:50, 45°, 532 нм"
    // Brings the side beam and the answer together.
    sketch side on yz(-3) { glass = rect(50, 50) }
    glass = extrude(side, 3)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('camera_stand','Стойка камеры',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(74, 86, center: [50, 0], corner: 8)
      {slot(slots['camera_stand'],'x',10)}
      outline = foot - s0 - s1 - s2 - s3
    }}
    foot = extrude(foot_plan, 8)
    // The front ring holds the lens, the rear block carries the camera.
    sketch ring_side on yz(24) {{ ring = circle(d: 58, center: [0, beam]) + polygon([[-24, 0], [24, 0], [18, beam - 20], [-18, beam - 20]]) - circle(d: 46.3, center: [0, beam]) }}
    ring = extrude(ring_side, 12)
    sketch block_side on yz(58) {{ block = rect(40, beam - 22.2, center: [0, (beam - 22.2) / 2]) }}
    block = extrude(block_side, 26)
    {FOOT.replace('foot =','base =')}
    frame axis_point = place(origin: [0, 0, beam], z: [0, 0, 1])
''')
part('camera','Камера с объективом 50 мм','''
    material "6061-T6"
    mass 330 g
    color "#23272d"
    bought
    designation "Камера 1 дюйм (IMX283) и объектив C-mount 50 мм f/1,4, светофильтр 532 нм"
    // rough: usual outline of such a camera and lens
    sketch half on xz { half = polygon([[0, 21], [4, 21], [4, 23], [46, 23], [46, 16], [56, 16], [56, 0], [3, 0], [3, 18.5], [0, 18.5]]) }
    barrel = revolve(half, axis: x)
    sketch body_side on yz(55) { body = rect(44, 44, corner: 3) }
    body = extrude(body_side, 30)
    sketch glass_side on yz(3) { glass = circle(d: 38) }
    glass = extrude(glass_side, 1.5, down: true)
    color glass "#4fae6d"
    sketch fins_side on yz(85) { fins = repeat(rect(2.5, 40), at: row(from: [-15, 0], to: [15, 0], count: 5)) }
    fins = extrude(fins_side, 8)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('beam_dump','Ловушка света',f'''
    {PRN}
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {{
      foot = rect(88, 22, corner: 6)
      {slot(slots['beam_dump'],'x',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    sketch body_plan on xy {{ body = rect(54, 22, corner: 3) }}
    body = extrude(body_plan, beam + 26)
    // A deep pocket swallows the leftover light.
    sketch mouth_side on body.back {{ mouth = rect(48, 46, center: [0, beam]) }}
    mouth = cut(mouth_side, depth: 19)
    {FOOT.replace('foot =','base =')}
''')
part('tray','Полка электроники',f'''
    {PRN}
    sketch foot_plan on xy {{
      foot = rect(300, 64, corner: 6)
      {slot(slots['tray'],'y',6)}
      outline = foot - s0 - s1
    }}
    foot = extrude(foot_plan, 8)
    // Posts lift the boards for air.
    sketch posts_plan on foot.top {{ posts = repeat(circle(d: 6), at: [[-126, -23], [-126, 23], [-54, -23], [-54, 23], [-34, -24.5], [-34, 24.5], [24, -24.5], [24, 24.5], [58, -23], [58, 23], [126, -23], [126, 23]]) }}
    posts = extrude(posts_plan, 6)
    {FOOT.replace('foot =','base =')}
    frame brain_seat = place(origin: [4, 0, 14], z: [0, 0, 1])
    frame screen_seat = place(origin: [-90, 0, 14], z: [0, 0, 1])
    frame drive_seat = place(origin: [92, 0, 14], z: [0, 0, 1])
''')
part('brain','Raspberry Pi 5 с кулером','''
    material "FR4" (density: 1850 kg/m3)
    mass 90 g
    color "#1f7a45"
    bought
    designation "Raspberry Pi 5, 16 ГБ, с кулером и картой"
    sketch plan on xy { board = rect(85, 56, corner: 3) }
    board = extrude(plan, 1.5)
    sketch ports_plan on board.top { ports = rect(18, 15, center: [34.5, -19]) + rect(18, 15, center: [34.5, 0]) + rect(21, 16, center: [33, 19]) }
    ports = extrude(ports_plan, 14)
    color ports "#c9ccd1"
    sketch cooler_plan on board.top { cooler = rect(52, 40, center: [-8, -4], corner: 2) }
    cooler = extrude(cooler_plan, 5)
    sketch fins_plan on cooler.top { fins = repeat(rect(2, 38, center: [-8, -4]), at: row(from: [-24, 0], to: [24, 0], count: 13)) }
    fins = extrude(fins_plan, 6)
    color cooler "#aeb4bb"
    color fins "#aeb4bb"
    sketch pins_plan on board.top { pins = rect(51, 5, center: [-10, 24.5]) }
    pins = extrude(pins_plan, 8.5)
    color pins "#1b1c1e"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
def board(n,title,des,chips,col):
    ch=' + '.join('rect(%g, %g, center: [%g, %g])'%tuple(c[:4]) for c in chips)
    part(n,title,f'''
    material "FR4" (density: 1850 kg/m3)
    mass 60 g
    color "{col}"
    bought
    designation "{des}"
    // rough: a typical board of this kind
    sketch plan on xy {{ board = rect(76, 54, corner: 2) }}
    board = extrude(plan, 1.6)
    sketch chips_plan on board.top {{ chips = {ch} }}
    chips = extrude(chips_plan, 9)
    color chips "#24272b"
    sketch plugs_plan on board.top {{ plugs = rect(60, 8, center: [0, -21]) }}
    plugs = extrude(plugs_plan, 11)
    color plugs "#3c9a5b"
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
board('screen_board','Плата экрана','Плата HDMI для ЖК-панели 10,1 дюйма',[(22,22,-10,6),(12,16,22,8)],'#234a8c')
board('drive_board','Плата моторов и затвора','Плата ESP32 с двумя драйверами TMC2209',[(18,16,-24,8),(18,16,0,8),(18,24,25,6)],'#6b2f7a')
part('panel_box','Пульт',f'''
    material "PETG"
    color "#e8e4da"
    made by print
    or made by print(process: "SLS"), material "PA12"
    // Key, stop button and lamps stay outside the hood.
    sketch side on yz(-70) {{ body = polygon([[0, -10], [0, 0], [-16, 0], [-46, -4], [-46, -30], [0, -30]], corner: 1.5) }}
    body = extrude(side, 140)
    sketch hollow_side on yz(67) {{ hollow = polygon([[-3, -31], [-3, -3], [-15, -3], [-43, -7], [-43, -31]]) }}
    hollow = cut(hollow_side, depth: 134)
    frame deck = place(body.side(body.edge[2]), at: [0, -31, 0])
    frame back = place(origin: [0, 0, 0], z: [0, 0, 1])
'''.replace(', corner: 1.5) }',') }'))
part('stop_button','Кнопка «стоп»','''
    material "ABS"
    mass 40 g
    color "#d1392b"
    bought
    designation "Грибок «стоп» 22 мм, размыкающий"
    sketch half on xz { half = polygon([[0, 0], [14, 0], [14, 4], [9, 5], [9, 10], [16, 11], [16, 16], [12, 20], [0, 21]]) }
    body = revolve(half, axis: y)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('key_switch','Ключ лазера','''
    material "1018 steel"
    mass 30 g
    color "#c4c8cd"
    bought
    designation "Замок-выключатель 16 мм с ключом"
    sketch plan on xy { ring = circle(d: 20) }
    ring = extrude(plan, 4)
    sketch key_plan on ring.top { key = rect(3, 12) }
    key = extrude(key_plan, 14)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('lamp','Лампочка','''
    material "ABS"
    mass 5 g
    color "#f0b429"
    bought
    designation "Светодиод 8 мм в оправе, 5 В"
    sketch half on xz { half = polygon([[0, 0], [6, 0], [6, 2], [4, 2], [4, 5], [2.5, 7], [0, 7.5]]) }
    body = revolve(half, axis: y)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
# hood, local origin = hinge line middle at base top: world (25, 262.5, 0); y local 0..-450
OR='material "PMMA" (density: 1190 kg/m3)\n    color "#f0702a"\n    made by laser\n    or made by saw'
H=288
def flat(n,title,sk,plane,t,extra=''):
    part(n,title,f'''
    {OR}
    // Orange plastic stops green light but lets you look in.
    sketch plan on {plane} {{ outline = {sk} }}
    sheet = extrude(plan, {t})
    {extra}
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
'''.replace('\n    \n','\n'))
flat('hood_top','Крышка: верх','rect(744, 444, center: [0, -225])',f'xy({H-3})',3)
flat('hood_front','Крышка: перед',f'rect(744, {H-4}, center: [0, {(H-4)/2+1}])','xz(444)',3)
flat('hood_back','Крышка: зад',f'rect(744, {H-4}, center: [0, {(H-4)/2+1}]) - repeat(slot(from: [-40, 20], to: [40, 20], width: 10), at: [[-200, 0], [200, 0]])','xz(3)',3)
flat('hood_side','Крышка: бок',f'rect(438, {H-4}, center: [-225, {(H-4)/2+1}])','yz(369)',3)
part('hood_corner','Уголок крышки',f'''
    material "6061-T6"
    color "#2b2f35"
    made by saw
    // Closes the seams against light.
    sketch plan on xy(1) {{ angle = polygon([[373.5, -448.5], [373.5, -430], [372, -430], [372, -447], [355, -447], [355, -448.5]]) }}
    angle = extrude(plan, {H-1})
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
    frame seat_back = place(origin: [0, -450, 0], z: [0, 0, 1])
''')
part('hood_handle','Ручка крышки','''
    material "304 stainless"
    color "#d4d7db"
    bought
    designation "Ручка-скоба 120 мм"
    grip = tube(along: [[-60, -447, 60], [-60, -475, 60], [60, -475, 60], [60, -447, 60]], d: 10, bend: 10)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('hinge','Петля с торможением','''
    material "304 stainless"
    color "#8f969f"
    bought
    designation "Фрикционная петля 60 мм, держит крышку в любом положении"
    // rough: only the leaf on the base and the pin
    sketch leaf_side on xz(-0.5) { leaf = rect(60, 9, center: [0, -5.5]) }
    leaf = extrude(leaf_side, 2.5, down: true)
    sketch pin_side on yz(-30) { pin = circle(d: 6, center: [4, 1]) }
    pin = extrude(pin_side, 60)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
part('lid_switch','Выключатель крышки','''
    material "ABS"
    mass 8 g
    color "#e8e4da"
    bought
    designation "Магнитный датчик крышки (геркон с ответной частью)"
    // Cuts laser power as soon as the hood lifts.
    sketch plan on xy { body = rect(28, 11, corner: 1) }
    body = extrude(plan, 17)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')

part('lid_magnet','Магнит крышки','''
    material "ABS"
    mass 8 g
    color "#c8452f"
    bought
    designation ""
    // Tells the switch that the hood is down.
    sketch plan on xy(19) { body = rect(28, 11, center: [0, -437.5], corner: 1) }
    body = extrude(plan, 15)
    frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
''')
# ------------ assembly
a=[]; A=a.append
A('partdown 2\nassembly "Сигорий: станок для умного куба" {')
A('  // why: every beam runs 65 mm above the plate, so all heights follow that number')
A('  use base = part("base.part")')
A('  use feet = part("foot.part", copies: 6)\n  joint feet_j = fixed(base.feet, feet.seat, same_way: true)')
A(f'  use screws = part("screw_m6.part", copies: {len(pts)})\n  joint screws_j = fixed(base.taps, screws.seat, same_way: true)\n  fit threads = threaded(screws, base)')
def put(name,part_,fr,x,y,z,t=0,jn=None):
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t))
    if name: A(f'  use {name} = part("{part_}.part")')
    A(f'  frame at_{name} = place(origin: [{x:g}, {y:g}, {z:g}], z: [0, 0, 1], x: [{c:.6g}, {s:.6g}, 0])')
    A(f'  joint {name}_j = fixed(at_{name}, {name}.{fr}, same_way: true)')
def on(name,part_,fr,parent): 
    A(f'  use {name} = part("{part_}.part")\n  joint {name}_j = fixed({parent}, {name}.{fr}, same_way: true)')
for n,p,x,y,t in stands: put(n+'_stand',p,'base',x,y,0,t)
on('laser','laser','seat','las_stand.top_seat')
on('shutter','shutter_coil','seat','sh_stand.coil_seat')
A('  use flag = part("shutter_flag.part")\n  // Shut at rest. The coil lifts the flag for each flash.\n  joint shutter_turn = revolute(shutter.shaft, flag.hub, same_way: true, limit: 0..70 deg, at: 0 deg)')
for n in ('m1','m2','b1','m3','m4'):
    if n!='b1': on(n+'_mount','mirror_mount','seat',n+'_stand.head')
    on(n+('_split' if n=='b1' else '_mirror'),'splitter' if n=='b1' else 'mirror','seat',n+'_stand.head')
for n in ('obj1','obj2'): on(n+'_glass','objective','seat',n+'_stand.bore')
A('  frame pin_place = place(origin: [-251, 0, 65], z: [0, 0, 1])\n  use pinhole = part("pinhole.part")\n  joint pinhole_j = fixed(pin_place, pinhole.seat, same_way: true)')
for n in ('col','l1'):
    on(n+'_lens','lens','seat',n+'_stand.bore'); on(n+'_ring','lens_ring','seat',n+'_stand.bore')
on('screen','screen','seat','screen_stand.slot_floor')
A('''  use rail_a = part("rail.part")
  frame rail_a_at = place(origin: [194, -70, 146], z: [1, 0, 0], x: [0, 0, 1])
  joint rail_a_j = fixed(rail_a_at, rail_a.seat, same_way: true)
  use rail_b = part("rail.part")
  frame rail_b_at = place(origin: [194, 70, 146], z: [1, 0, 0], x: [0, 0, 1])
  joint rail_b_j = fixed(rail_b_at, rail_b.seat, same_way: true)
  use lift_motor = part("lift_motor.part")
  joint lift_motor_j = fixed(portal_stand.lift_motor, lift_motor.seat, same_way: true)
  // Lifting the wheel picks the row of places on a plate.
  use carriage = part("carriage.part")
  joint lift = prismatic(portal_stand.lift_axis, carriage.seat, same_way: true, limit: -17..18, at: 0)
  frame ba = place(origin: [0, 0, 0], z: [1, 0, 0])
  use nut = part("nut.part")
  joint nut_j = fixed(carriage.nut_seat, nut.seat, same_way: true)
  use block_a = part("block.part")
  joint block_a_j = fixed(carriage.block_a, block_a.seat, same_way: true)
  use block_b = part("block.part")
  joint block_b_j = fixed(carriage.block_b, block_b.seat, same_way: true)
  use wheel_motor = part("wheel_motor.part")
  joint wheel_motor_j = fixed(carriage.drive, wheel_motor.seat, same_way: true)
  // Turning the wheel picks the plate.
  use wheel = part("wheel.part")
  joint turn = revolute(wheel_motor.out_face, wheel.hub, same_way: true, limit: -180..180 deg, at: 0 deg)
  use plates = part("plate.part", copies: 6)
  joint plates_j = fixed(wheel.plate_seats, plates.seat, same_way: true)
  use plate_masks = part("plate_mask.part", copies: 6)
  joint plate_masks_j = fixed(wheel.mask_seats, plate_masks.seat, same_way: true)
  use word_cube = part("word_cube.part")
  joint word_cube_j = fixed(wheel.word_seat, word_cube.seat, same_way: true)
  use outer_clips = part("clip.part", copies: 6)
  joint outer_clips_j = fixed(wheel.clips, outer_clips.seat, same_way: true)
  use inner_clips = part("clip.part", copies: 6)
  joint inner_clips_j = fixed(wheel.inner_clips, inner_clips.seat, same_way: true)'''.replace('  frame ba = place(origin: [0, 0, 0], z: [1, 0, 0])\n',''))
on('combiner','combiner','seat','comb_stand.glass_seat')
on('camera','camera','seat','cam_stand.axis_point')
on('brain','brain','seat','tray_stand.brain_seat'); on('screen_board','screen_board','seat','tray_stand.screen_seat'); on('drive_board','drive_board','seat','tray_stand.drive_seat')
put('panel','panel_box','back',310,-187.5,0)
on('stop','stop_button','seat','panel.stop_seat'); on('key','key_switch','seat','panel.key_seat'); on('lamp_power','lamp','seat','panel.lamp_a'); on('lamp_laser','lamp','seat','panel.lamp_b')
put('switch_a','lid_switch','seat',-320,-175,0); put('switch_b','lid_switch','seat',370,-175,0)
put('hinge_a','hinge','seat',-175,262.5,0); put('hinge_b','hinge','seat',225,262.5,0)
A('''  // The hood swings back on two friction hinges.
  use hood_back = part("hood_back.part")
  frame hood_line = place(origin: [25, 266.5, 1], z: [-1, 0, 0], x: [0, 0, 1])
  joint hood = revolute(hood_line, hood_back.pivot, same_way: true, limit: 0..95 deg, at: 95 deg)
  use hood_top = part("hood_top.part")
  joint hood_top_j = fixed(hood_back.seat, hood_top.seat, same_way: true)
  use hood_front = part("hood_front.part")
  joint hood_front_j = fixed(hood_back.seat, hood_front.seat, same_way: true)
  use hood_right = part("hood_side.part")
  joint hood_right_j = fixed(hood_back.seat, hood_right.seat, same_way: true)
  use hood_left = part("hood_side.part")
  joint hood_left_j = fixed(hood_back.seat, hood_left.seat_left, same_way: true)
  use corner_a = part("hood_corner.part")
  joint corner_a_j = fixed(hood_back.seat, corner_a.seat, same_way: true)
  use corner_b = part("hood_corner.part", mirror: yz)
  joint corner_b_j = fixed(hood_back.seat, corner_b.seat, same_way: true)
  use hood_handle = part("hood_handle.part")
  joint hood_handle_j = fixed(hood_back.seat, hood_handle.seat, same_way: true)
  use magnet_a = part("lid_magnet.part")
  joint magnet_a_j = fixed(hood_back.seat, magnet_a.seat, same_way: true, offset_a: place(origin: [-345, 0, 0], z: [0, 0, 1]))
  use magnet_b = part("lid_magnet.part")
  joint magnet_b_j = fixed(hood_back.seat, magnet_b.seat, same_way: true, offset_a: place(origin: [345, 0, 0], z: [0, 0, 1]))
  pose working = [hood: 0 deg, shutter_turn: 70 deg]
}''')
w('main.asm','\n'.join(a))
# patches
def sub(n,o,s):
    f=os.path.join(P,n+'.part.txt'); t=open(f,encoding='utf8').read(); assert o in t,(n,o); open(f,'w',encoding='utf8',newline='\n').write(t.replace(o,s))
sub('carriage','frame nut_seat','frame block_a = place(origin: [-13, -70, 6], z: [1, 0, 0], x: [0, 0, 1])\n  frame block_b = place(origin: [-13, 70, 6], z: [1, 0, 0], x: [0, 0, 1])\n  frame nut_seat')
sub('hood_back','frame seat =','frame pivot = place(origin: [0, 4, 1], z: [-1, 0, 0], x: [0, 0, 1])\n  frame seat =')
sub('hood_side','frame seat =','frame seat_left = place(origin: [741, 0, 0], z: [0, 0, 1])\n  frame seat =')
deck='\n  '.join(f'frame {n} = place(origin: [{x}, -31, -2], z: [0, -0.1322, 0.9912], x: [1, 0, 0])' for n,x in (('stop_seat',-45),('key_seat',0),('lamp_a',30),('lamp_b',50)))
f=os.path.join(P,'panel_box.part.txt'); t=open(f,encoding='utf8').read(); i=t.index('frame deck'); j=t.index('\n',i); open(f,'w',encoding='utf8',newline='\n').write(t[:i]+deck+t[j:])
import json
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-24T09:30:00Z"},"title":"Сигорий: станок для умного куба","units":"engineering","couldInjure":True,"risks":["injury"],"suggest":[
 {"title":"Try it","about":"Луч, запись и ответ вживую"},
 {"title":"Build it","about":"Что купить и как собрать по шагам"},
 {"title":"Trace rays","about":"Где идёт свет и какой запас"},
 {"title":"Test portal","about":"Не гнётся ли подъёмник под колесом"}]},open(os.path.join(P,'design.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(pts),'screws')
