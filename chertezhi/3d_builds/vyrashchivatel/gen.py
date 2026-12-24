import os
P='project/'
WI={'tower_low':(4,20,'body'),'tower_mid':(4,20,''),'lens_tray':(4,20,''),'base_plate':(4,30,''),'prism_frame':(4,40,''),'bridge':(5,40,''),'socket':(5,50,''),'carrier':(5,50,''),'fork':(5,50,''),'switch_bracket':(4,40,''),'laser_holder':(4,40,''),'shoe':(5,50,'')}
BED={'tower_low':'floor.start','tower_mid':'shell_wall.start','lens_tray':'plate.start','base_plate':'plate.start','prism_frame':'flange.start','bridge':'body.start','socket':'body.top','carrier':'body.bottom','fork':'arms.end','switch_bracket':'arm.start','laser_holder':'flange.start','shoe':'body.start'}
def w(n,s):
    k=n.split('.')[0]
    if '@@' in s:
        a,b,_=WI[k]; s=s.replace('@@',f'(walls: {a}, infill: {b})')
        s=s.rstrip()[:-1]+f'  frame print_bed = place({BED[k]}, at: [0, 0])\n}}'
    open(P+n+'.txt','w',encoding='utf8',newline='\n').write('partdown 2\n'+s.strip('\n')+'\n')
O='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
IV='#ece7db'; TL='#1f9e94'; DK='#3b3f45'
PR='  made by print@@\n  or made by print(process: "SLS"), material "PA12"\n'
FOOT='''  // The tower follows the outline of the printer it carries.
  let w = 230
  let d = 235
  let my = 29.5
  let wall = 3.4
  let rods = [[-103, -76], [103, -76], [-103, 135], [103, 135]]
  let ribs_l = row(from: [-115.7, -51], to: [-115.7, 110], count: 24)
  let ribs_r = row(from: [115.7, -51], to: [115.7, 110], count: 24)
'''
SK='''    edge = rect(w, d, center: [0, my], corner: 14)
    inside = rect(w - 2 * wall, d - 2 * wall, center: [0, my], corner: 14 - wall)
    posts = repeat(circle(d: 16), at: rods)
    flutes_l = repeat(circle(r: 1.7), at: ribs_l)
    flutes_r = repeat(circle(r: 1.7), at: ribs_r)
    outline = edge - inside - flutes_l - flutes_r + (posts & edge)
'''
def notch(z): return f'''  // The groove takes the lip of the section below, so no light gets out at the seam.
  sketch notch_plan on xy({z}) {{
    big = rect(w - 3.4, d - 3.4, center: [0, my], corner: 12.3)
    small = rect(w - 2 * wall - 1, d - 2 * wall - 1, center: [0, my], corner: 10)
    outline = big - small
  }}
  seam_groove = cut(notch_plan, depth: -0 + 3.4, from: 0)
'''
def notch(z): return f'''  // The groove takes the lip of the section below, so no light gets out at the seam.
  sketch notch_plan on xy({z+3.4:g}) {{
    big = rect(w - 3.4, d - 3.4, center: [0, my], corner: 12.3)
    small = rect(w - 2 * wall - 1, d - 2 * wall - 1, center: [0, my], corner: 10)
    outline = big - small
  }}
  seam_groove = cut(notch_plan, depth: 3.4)
'''
def lip(z): return f'''  // The lip locks into the section above and blocks stray light.
  sketch lip_plan on xy({z}) {{
    big = rect(w - 3.8, d - 3.8, center: [0, my], corner: 12.1)
    small = rect(w - 2 * wall, d - 2 * wall, center: [0, my], corner: 14 - wall)
    outline = big - small
  }}
  seam_lip = extrude(lip_plan, 3)
'''
w('tower_low.part',f'''
part "Башня: низ с лазером" {{
  material "PETG"
  color "{IV}"
{PR}  param tall: length = 162 in 120..200 "Высота секции"
{FOOT}
  sketch plan on xy(-406) {{
{SK}  }}
  shell_wall = extrude(plan, tall)
  // The floor carries the laser from below.
  sketch floor_plan on xy(-406) {{ outline = rect(w - 4, d - 4, center: [0, my], corner: 12) }}
  floor = extrude(floor_plan, 4)
  sketch pad_plan on xy(-406) {{ outline = rect(72, 72, corner: 8) }}
  laser_pad = extrude(pad_plan, 10)
  // This hole lets the peg of the laser holder reach its switch.
  peg_hole = hole(laser_pad.top, at: [0, 28], d: 11)
  // The laser's switch is screwed to this rib, above the peg.
  sketch rib_plan on xy(-404) {{ outline = rect(30, 5, center: [0, 34.8], corner: 1) }}
  switch_rib = extrude(rib_plan, 26)
  switch_pilots = hole(switch_rib.front, at: [[-4.75, -385], [4.75, -385]], d: 1.8, depth: 4.5)
  laser_window = hole(laser_pad.top, at: [0, 0], d: 26)
  // The laser holder shifts 2 mm any way, so the inserts sit in the pad and the play is in the holder.
  laser_inserts = hole(laser_pad.top, at: grid(center: [0, 0], count: [2, 2], step: [50, 50]), d: 4.6, counterbore_d: 5.6, counterbore_depth: 7)
{lip(-244)}  rod_holes = hole(xy(-244 + 3), at: rods, d: 5.6)
  // Air slots face the table, so light from the beam does not get out.
  sketch slot_plan on xy(-402) {{
    one = slot(from: [-60, 0], to: [60, 0], width: 4)
    outline = repeat(one, at: [[0, -65], [0, -55], [0, 89], [0, 99], [0, 109]])
  }}
  air_slots = cut(slot_plan, depth: 4)
  // Main switch, lamp and key switch in front, power socket behind.
  main_switch_hole = hole(shell_wall.front, at: [[5, -364]], d: 20.2, depth: 6)
  front_holes = hole(shell_wall.front, at: [[70, -364]], d: 12.3, depth: 6)
  lamp_hole = hole(shell_wall.front, at: [[45, -364]], d: 8.2, depth: 6)
  power_hole = hole(shell_wall.back, at: [[70, -379]], d: 12.3, depth: 6)
  sketch word_plan on shell_wall.front {{ words = text("405 nm", height: 12, font: bold, at: [-92, -370]) }}
  words = cut(word_plan, depth: 0.8)
  sketch name_plan on shell_wall.front {{ outline = text("СЕТЬ", height: 5, font: serif, at: [-3.5, -383]) + text("ЛАЗЕР", height: 5, font: serif, at: [59, -383]) }}
  switch_names = cut(name_plan, depth: 0.8)
  soft_edge = chamfer(edges(shell_wall.start, shell_wall.side(edge)), 0.8)
  frame seat_foot = place(origin: [0, 0, -406], z: [0, 0, -1], x: [1, 0, 0])
{O}}}
''')
w('tower_mid.part',f'''
part "Башня: середина с платой" {{
  material "PETG"
  color "{IV}"
{PR}  param tall: length = 162 in 120..200 "Высота секции"
  // rough: the window fits a 3.5 inch touch screen; measure the donor's own
  param screen_w: length = 74 in 50..90 "Окно экрана, ширина"
  param screen_h: length = 46 in 30..60 "Окно экрана, высота"
{FOOT}
  sketch plan on xy(-244) {{
{SK}  }}
  shell_wall = extrude(plan, tall)
  // Pegs hold the printer's own board on the right wall and its touch screen in front.
  sketch board_peg_plan on yz(103.6) {{ outline = repeat(circle(d: 9), at: [[-50, -133], [65, -132], [-43, -186], [109, -194]]) }}
  board_pegs = extrude(board_peg_plan, 9)
  // Slopes under the pegs let them print without supports.
  sketch board_slope_plan_1 on xz(45.5) {{ outline = polygon([[113, -146.9], [103.6, -137.5], [103.6, -133], [113, -133]]) }}
  board_slope_1 = extrude(board_slope_plan_1, 9)
  sketch board_slope_plan_2 on xz(-69.5) {{ outline = polygon([[113, -145.9], [103.6, -136.5], [103.6, -132], [113, -132]]) }}
  board_slope_2 = extrude(board_slope_plan_2, 9)
  sketch board_slope_plan_3 on xz(38.5) {{ outline = polygon([[113, -199.9], [103.6, -190.5], [103.6, -186], [113, -186]]) }}
  board_slope_3 = extrude(board_slope_plan_3, 9)
  sketch board_slope_plan_4 on xz(-113.5) {{ outline = polygon([[113, -207.9], [103.6, -198.5], [103.6, -194], [113, -194]]) }}
  board_slope_4 = extrude(board_slope_plan_4, 9)
  sketch touch_peg_plan on xz(78.6) {{ outline = repeat(circle(d: 9), at: grid(center: [0, -162], count: [2, 2], step: [84, 52])) }}
  touch_pegs = extrude(touch_peg_plan, 7)
  sketch touch_slope_plan_left on yz(-46.5) {{ outline = polygon([[-85.6, -147.5], [-78.6, -140.5], [-78.6, -136], [-85.6, -136]]) + polygon([[-85.6, -199.5], [-78.6, -192.5], [-78.6, -188], [-85.6, -188]]) }}
  touch_slope_left = extrude(touch_slope_plan_left, 9)
  sketch touch_slope_plan_right on yz(37.5) {{ outline = polygon([[-85.6, -147.5], [-78.6, -140.5], [-78.6, -136], [-85.6, -136]]) + polygon([[-85.6, -199.5], [-78.6, -192.5], [-78.6, -188], [-85.6, -188]]) }}
  touch_slope_right = extrude(touch_slope_plan_right, 9)
  // The board's holes are read off the maker's photos to about 3 mm; the touch screen's are
  // rough: a guess. Lay both on a paper print first
  board_pilots = hole(board_pegs.start, at: [[50, -133], [-65, -132], [43, -186], [-109, -194]], d: 2.5, depth: 8)
  touch_pilots = hole(touch_pegs.start, at: grid(center: [0, -162], count: [2, 2], step: [84, 52]), d: 2.5, depth: 7.2)
  sketch window_plan on shell_wall.front {{ outline = rect(screen_w, screen_h, center: [0, -162], corner: 3) }}
  window = cut(window_plan, depth: 6)
  // The USB socket for the stick comes out beside the screen.
  sketch usb_plan on shell_wall.front {{ outline = rect(8, 15, center: [82, -162], corner: 1) }}
  usb_window = cut(usb_plan, depth: 6)
  usb_screws = hole(shell_wall.front, at: [[82, -176], [82, -148]], d: 3.4, depth: 6)
{notch(-244)}{lip(-82)}  rod_holes = hole(xy(-79), at: rods, d: 5.6)
  frame touch_seat = place(origin: [0, -78.6, -162], z: [0, 1, 0], x: [1, 0, 0])
  frame board_seat = place(origin: [103.6, 29.5, -163], z: [-1, 0, 0], x: [0, 1, 0])
  frame usb_seat = place(origin: [82, -88, -162], z: [0, -1, 0], x: [1, 0, 0])
{O}}}
''')
w('lens_tray.part',f'''
part "Поднос большой линзы" {{
  material "PETG"
  color "{IV}"
{PR}  param lens_d: length = 160 in 150..165 "Диаметр линзы"
  param lens_edge: length = 3 in 2..8 "Край линзы"
{FOOT}
  // The printer's own six screws, read off the maker's photos to about 3 mm. Each hole is a window
  // 10 mm long, so a screw may sit 3 mm off along the edge, or 3 mm inward.
  let end_screws = [[-74, -78], [74, -78], [-76, 136], [76, 136]]
  let side_screws = [[-105.2, 54], [105.2, 54]]
  let clips = ring(center: [0, 0], d: 170, count: 4, start: 45 deg)
  sketch plan on xy(-82) {{
{SK}  }}
  rim = extrude(plan, 68)
  sketch plate_plan on xy(-82) {{ outline = rect(w - 4, d - 4, center: [0, my], corner: 12) }}
  plate = extrude(plate_plan, 4)
  // The ring keeps the lens in the centre.
  sketch ring_plan on xy(-82) {{
    ring_body = circle(d: lens_d + 9)
    ears = repeat(circle(d: 12), at: clips)
    outline = ring_body + ears
  }}
  lens_ring = extrude(ring_plan, 2 + lens_edge + 0.7)
  sketch boss_plan on xy(-82) {{
    round_ones = repeat(rect(23, 21, corner: 3), at: end_screws) + repeat(rect(20.6, 23, corner: 3), at: side_screws)
    limit = rect(w - 3, d - 3, center: [0, my], corner: 12)
    outline = round_ones & limit
  }}
  bosses = extrude(boss_plan, 68)
  light_window = hole(xy(-80), at: [0, 0], d: lens_d - 6)
  sketch seat_plan on xy(-80) {{ outline = circle(d: lens_d + 0.8) }}
  lens_seat = cut(seat_plan, depth: -10 + 20, from: -10)
  // The cables of the screen and the motor go down through here.
  sketch cable_plan on xy(-78) {{ outline = rect(50, 22, center: [0, 111], corner: 2) }}
  cable_window = cut(cable_plan, depth: 4)
  sketch case_hole_plan on xy(-14) {{ outline = repeat(rect(10, 8.2, corner: 2), at: end_screws) + repeat(rect(7.8, 10, corner: 2), at: side_screws) }}
  case_holes = cut(case_hole_plan)
  sketch head_plan on xy(-41) {{ outline = repeat(rect(18.4, 16.4, corner: 2), at: end_screws) + repeat(rect(16, 18.4, corner: 2), at: side_screws) }}
  head_pockets = cut(head_plan, depth: 41)
  // why: this narrow slot lets the pocket roof print as a bridge without supports
  sketch bridge_plan on xy(-40.6) {{ outline = repeat(rect(10, 16), at: end_screws) + repeat(rect(7.8, 18), at: side_screws) }}
  bridge_help = cut(bridge_plan, depth: 0.4)
  clip_holes = hole(xy(-76.3), at: clips, d: 3.4)
{notch(-82)}  rod_holes = hole(xy(-14), at: rods, d: 5.6)
  sketch nut_plan on xy(-14) {{ outline = repeat(circle(d: 12.4), at: rods) }}
  nut_pockets = cut(nut_plan, depth: 64)
  frame lens_seat_frame = place(origin: [0, 0, -80], z: [0, 0, 1], x: [1, 0, 0])
  frame clip_seats = place(origin: [0, 0, -77], z: [0, 0, 1], x: [1, 0, 0])
{O}}}
'''.replace("lens_seat = cut(seat_plan, depth: -10 + 20, from: -10)","lens_seat = extrude(seat_plan, 1)"))
# fix lens seat as downward cut from above
s=open(P+'lens_tray.part.txt',encoding='utf8').read()
s=s.replace('sketch seat_plan on xy(-80) {','sketch seat_plan on xy(-79.3 + lens_edge) {').replace('lens_seat = extrude(seat_plan, 1)','lens_seat = cut(seat_plan, depth: lens_edge + 0.7)')
s=s.replace('  frame clip_seats = place(origin: [0, 0, -77], z: [0, 0, 1], x: [1, 0, 0])\n','  frame clip_seats = spin(place(origin: [60.104, 60.104, -76.3], z: [0, 0, 1], x: [1, 0, 0]), count: 4, about: z)\n  frame case_seat_1 = place(origin: [-74, -79, -41], z: [0, 0, -1], x: [1, 0, 0])\n')
open(P+'lens_tray.part.txt','w',encoding='utf8',newline='\n').write(s)
w('lens.part',f'''
part "Большая линза" {{
  material "Glass" (density: 0.0025 g/mm3)
  color "#bfe3ea"
  bought
  designation "Плоско-выпуклая линза Ø160 мм, фокус 300 мм, стекло"
  param d: length = 160 in 150..165 "Диаметр"
  param edge: length = 3 in 2..8 "Край"
  // rough: radius for ordinary glass and a focus of 300 mm
  param r: length = 155 in 100..400 "Радиус выпуклой стороны"
  let sag = r - sqrt(r * r - d * d / 4)
  // The flat side looks down at the laser, which keeps the beam cleaner.
  sketch half on xz {{ outline = path([0, 0], line([d / 2, 0]), line([d / 2, edge]), arc([0, edge + sag], radius: r, way: ccw)) }}
  body = revolve(half, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
w('donor_top.part',r'''
part "Верх принтера Photon Mono 4" {
  // The outline is the maker's. Screws, screen, column and motor are read off the maker's photos: 3 mm, the motor and column 8 mm.
  // rough: the plate's thickness and the motor's length
  material "6061-T6"
  color "#3b3f45"
  bought
  designation "Anycubic Photon Mono 4 (верх: плита, экран, колонна, мотор)"
  let my = 29.5
  // The axis of the lead screw and motor, and the column's front face.
  param screw_y: length = 75 in 68..84 "Винт подъёма, назад от середины экрана"
  let col_y = screw_y + 33
  sketch plan on xy { outline = rect(230, 235, center: [0, my], corner: 14) }
  plate = extrude(plan, 14, down: true)
  rim = chamfer(edges(plate.top, plate.sides), 1.5)
  sketch under_plan on plate.bottom { outline = rect(168, 103, corner: 4) }
  under = cut(under_plan, depth: 9)
  sketch seat on plate.top { outline = rect(175.4, 126.4, corner: 3) }
  screen_seat = cut(seat, depth: 3)
  sketch light_plan on xy { outline = rect(156, 90) }
  light = cut(light_plan)
  sketch column_plan on xy(-1) { outline = rect(43, 22, center: [0, col_y + 11], corner: 3) - rect(14, 6, center: [0, col_y + 2]) }
  column = extrude(column_plan, 257)
  column_rim = chamfer(edges(column.top, column.sides), 1.5)
  // The lead screw stands free in front of the column.
  sketch screw_plan on xy(-13) { outline = circle(d: 8, center: [0, screw_y]) }
  lead_screw = extrude(screw_plan, 260)
  sketch motor_plan on xy(-13) { outline = rect(42.3, 42.3, center: [0, screw_y], corner: 4) }
  motor = extrude(motor_plan, 41, down: true)
  case_threads = hole(plate.bottom, at: [[-74, 79], [74, 79], [-107, -54], [107, -54], [-76, -137], [76, -137]], thread: "M4", depth: 10)
  // The threads of the vat's own two thumb screws.
  vat_threads = hole(plate.top, at: [[-90, 0], [90, 0]], thread: "M5", depth: 10)
  // Four new holes hold the printed base.
  base_threads = hole(plate.top, at: [[-50, -68], [50, -68], [-50, 68], [50, 68]], thread: "M5", depth: 12)
  color lead_screw.sides "#c3c8cd"
  color lead_screw.end "#c3c8cd"
  frame slide = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('lcd.part',f'''
part "Экран принтера 10K" {{
  material "Glass" (density: 0.0025 g/mm3)
  color "#15171c"
  bought
  designation "Родной экран принтера, 9024 × 5120 точек, поле 153 × 87 мм"
  sketch plan on xy(-3) {{ outline = rect(165, 104, corner: 1.5) }}
  glass = extrude(plan, 2.5)
  sketch active_plan on glass.top {{ outline = rect(153.4, 87) }}
  active = cut(active_plan, depth: 0.2)
  color active.floor "#4b3f8f"
  // The screen is glued into this aluminium frame.
  sketch frame_plan on xy(-3) {{ outline = rect(175, 126, corner: 3) - rect(165, 104, corner: 1.5) }}
  metal_frame = extrude(frame_plan, 3)
  color metal_frame.end "#8d939a"
{O}}}
''')
w('cover.part',f'''
part "Оранжевый колпак принтера" {{
  // rough: height is the maker's 391 mm less a guessed case; the inside must be at least 256 mm tall
  material "Acrylic" (density: 0.00119 g/mm3)
  color "#e8862a"
  bought
  designation "Родной колпак принтера"
  param tall: length = 262 in 240..320 "Высота колпака"
  sketch plan on xy {{ outline = rect(226, 231, center: [0, 29.5], corner: 13) }}
  body = extrude(plan, tall)
  soft = fillet(edges(body.top, body.sides), 8)
  hollow = shell(open: body.bottom, wall: 2.5)
  frame slide = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
{O}}}
''')
w('base_plate.part',r'''
part "Основание на экран" {
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  param stop_h: length = 46 in 40..60 "Высота упоров"
  // Two aluminium posts stand behind the vat. In front there is only 18 mm up to the cover, so slim tubes stand there.
  let back_posts = [[-80, 80], [80, 80]]
  let front_posts = [[-80, -75.5], [80, -75.5]]
  sketch plan on xy {
    // The notch behind lets the lead screw through.
    outline = rect(192, 176.5, center: [0, 5.75], corner: 8) - rect(156, 72, corner: 3) - rect(64, 50, center: [0, 80], corner: 3)
  }
  plate = extrude(plan, 8)
  // Sleeves hold the four posts. They are also stops:
  // why: the fork lands on them before the vat's film can touch the prism
  sketch sleeve_plan on xy {
    r1 = rect(28.5, 27.2, center: [80.75, 80.4], corner: 3)
    r2 = rect(17, 24, center: [83.5, 60], corner: 2)
    r3 = rect(28.5, 28, center: [80.75, -68.5], corner: 3)
    half = r1 + r2 + r3
    outline = half + mirror(half, across: y)
  }
  sleeves = extrude(sleeve_plan, stop_h)
  sketch bore_plan on xy(stop_h) { outline = repeat(rect(20.3, 20.3), at: back_posts) }
  post_bores = cut(bore_plan, depth: stop_h - 5)
  rod_bores = hole(sleeves.top, at: front_posts, d: 6.4, depth: stop_h - 8)
  // M6 nuts slide into these slots from the front.
  sketch nut_plan on xy(17) { outline = repeat(rect(10.3, 14.6, center: [0, -1.2]), at: front_posts) }
  nut_slots = cut(nut_plan, depth: 5.6)
  // The prism stands in this pocket.
  sketch pocket_plan on plate.top { outline = rect(168.6, 92.6, corner: 3) }
  prism_pocket = cut(pocket_plan, depth: 5)
  prism_threads = hole(plate.top, at: [[-56, -50.5], [56, -50.5], [-56, 50.5], [56, 50.5]], d: 3.5, depth: 7)
  // why: spare points for a shrinking lens later, chosen by the user as step two
  spare_threads = hole(plate.top, at: [[-61, -57.5], [61, -57.5], [-61, 57.5], [61, 57.5]], d: 5.6, depth: 7)
  plate_screws = hole(plate.top, at: [[-50, -68], [50, -68], [-50, 68], [50, 68]], d: 5.6)
  // Two more screws go into the threads of the vat's own thumb screws.
  vat_thread_screws = hole(plate.top, at: [[-90, 0], [90, 0]], d: 6)
  // One screw into the groove of each aluminium post.
  clamp_right = hole(sleeves.right, at: [[80, 26]], d: 5.5, depth: 8)
  clamp_left = hole(sleeves.left, at: [[-80, 26]], d: 5.5, depth: 8)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
from math import *
th=radians(15.3); al=atan(sin(th)/(1.487-cos(th)))
PRS='''  // why: this slope bends both halves of the beam by 15.3 degrees in oil with an index of 1.487, so they cross on the film
  param slope: angle = %.1f in 20..34 "Наклон крыши"
  let foot = 9.5
  let apex = foot + 78 * tan(slope)
'''%degrees(al)
w('prism_frame.part',f'''
part "Рамка призмы" {{
  material "PETG"
  color "{TL}"
{PR}{PRS}
  sketch flange_plan on xy(3) {{ outline = rect(168, 92, corner: 3) - rect(152, 64) }}
  flange = extrude(flange_plan, 5)
  // Two gable walls carry the glass roof.
  sketch gable_plan on xz(39.3) {{ outline = polygon([[-84, 3], [84, 3], [84, 13], [80.3, 13], [78, foot], [0, apex], [-78, foot], [-80.3, 13], [-84, 13]]) }}
  gable = extrude(gable_plan, 4, down: true)
  gable_back = mirror(gable, across: xz)
  sketch rail_plan on xy(3) {{ outline = rect(168, 78.6) - rect(160.6, 78.7) }}
  side_rails = extrude(rail_plan, 10)
  // The bottom glass is glued in this recess.
  sketch glass_plan on xy(30) {{ outline = rect(160.6, 70.6) }}
  glass_recess = cut(glass_plan, depth: 25.5)
  // This little tank in front, outside the light, is higher than the ridge, so the air bubble moves here and oil can swell.
  let tank_top = apex + 12
  sketch tank_plan on yz(-36) {{ outline = polygon([[-39.2, apex - 22], [-51, apex - 10.2], [-51, tank_top], [-39.2, tank_top]]) }}
  tank = extrude(tank_plan, 72)
  sketch room_plan on xz(48.9) {{ outline = rect(67.6, 16, center: [0, apex + 2], corner: 1) }}
  tank_room = cut(room_plan, depth: 7.4)
  sketch channel_plan on xz(42) {{ outline = circle(d: 3, center: [0, apex - 2.2]) }}
  channel = cut(channel_plan, depth: 8)
  // Oil goes in here, and a nylon screw closes it. The small hole lets the tank breathe.
  fill_hole = hole(xy(tank_top), at: [24, -45.2], d: 5, depth: 6)
  breather = hole(xy(tank_top), at: [-24, -45.2], d: 1, depth: 6)
  frame oy = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, 1, 0])
  frame plug_seat = place(origin: [24, -45.2, apex + 12], z: [0, 0, 1], x: [1, 0, 0])
{O}}}
''')
w('base_glass.part','''
part "Нижнее стекло призмы" {
  material "Glass" (density: 0.0025 g/mm3)
  color "#cfeaf0"
  bought
  designation "Стекло 160 × 70 × 3 мм"
  sketch plan on xy(4.5) { outline = rect(160, 70) }
  glass = extrude(plan, 3)
'''+O+'}')
w('roof_glass.part',f'''
part "Стекло крыши призмы" {{
  material "Glass" (density: 0.0025 g/mm3)
  color "#cfeaf0"
  bought
{PRS}  designation "Стекло 87 × 78 × 3 мм"
  // The two panes meet at the ridge, and clear epoxy fills the gap, since vaseline oil can swell silicone.
  sketch side on xz(39) {{ outline = polygon([[0.05, apex + 0.02], [78, foot + 0.05], [78 + 3 * sin(slope), foot + 0.05 + 3 * cos(slope)], [0.05 + 3 * sin(slope), apex + 0.02 + 3 * cos(slope)]]) }}
  pane = extrude(side, 78, down: true)
  frame oy = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, 1, 0])
}}
''')
w('oil.part',f'''
part "Масло внутри призмы" {{
  material "Vaseline oil" (density: 0.00086 g/mm3)
  color "#f3e9b0"
  bought
{PRS}  designation "Вазелиновое масло, прозрачное, 0,4 л"
  sketch side on xz(35) {{ outline = polygon([[-77.5, 7.55], [77.5, 7.55], [77.5, foot + 0.1], [0, apex - 0.2], [-77.5, foot + 0.1]]) }}
  oil = extrude(side, 70, down: true)
{O}}}
''')
w('post.part','''
part "Стойка 2020" {
  material "6061-T6"
  color "#c9ced3"
  bought
  param length: length = 230 in 200..500 "Длина стойки"
  designation "Алюминиевый профиль 20 × 20 с пазом 6 мм, длина {length} мм"
  sketch plan on xy {
    full = rect(20, 20, corner: 1.5)
    groove = polygon([[-3.1, -10.1], [3.1, -10.1], [3.1, -8.2], [5.2, -8.2], [2.6, -4.2], [-2.6, -4.2], [-5.2, -8.2], [-3.1, -8.2]])
    outline = full - spin(groove, count: 4) - circle(d: 4.2)
  }
  bar = extrude(plan, length)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('bridge.part',r'''
part "Мост над ванной" {
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  param thick: length = 18 in 14..26 "Толщина моста"
  let back_posts = [[-80, 80], [80, 80]]
  let front_posts = [[-80, -75.5], [80, -75.5]]
  let level_at = [[57, 0], [-57, 24], [-57, -24]]
  let hold_at = [[-39, 0], [39, 13], [39, -13]]
  sketch plan on xy(235) {
    hub = rect(136, 80, corner: 12)
    back = slot(from: [30, 28.5], to: [80, 80], width: 38, end_width: 24)
    front = slot(from: [30, -28.5], to: [80, -75.5], width: 38, end_width: 24)
    half = back + front
    shape = round(hub + half + mirror(half, across: y), 8)
    // why: the shift table of step two will reach down through this opening
    outline = (shape & rect(200, 180, center: [0, 8])) - circle(d: 46)
  }
  body = extrude(plan, thick)
  soft = chamfer(edges(body.top, body.sides), 2)
  back_screws = hole(body.top, at: back_posts, d: 5.5, counterbore_d: 11, counterbore_depth: thick - 10)
  front_holes = hole(body.top, at: front_posts, d: 6.6)
  // The front nuts sit in steps open to the front, since the cover is close.
  sketch step_plan on xy(235 + thick) { outline = repeat(rect(12.6, 18, center: [0, -3]), at: front_posts) }
  front_steps = cut(step_plan, depth: thick - 10)
  // Sunk heads leave room under the cover.
  level_holes = hole(body.top, at: level_at, d: 5.5, counterbore_d: 10, counterbore_depth: 5)
  // A hex key reaches the three screws of the cube's frame through these.
  key_holes = hole(body.top, at: hold_at, d: 10)
  // why: spare points for the sideways-shift table, chosen by the user as step two
  shift_points = hole(body.top, at: [[-50, -46], [50, -46], [-50, 46], [50, 46]], d: 6.4, depth: 10)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('socket.part',r'''
part "Гнездо куба" {
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  let level_at = [[57, 0], [-57, 24], [-57, -24]]
  let hold_at = [[-39, 0], [39, 13], [39, -13]]
  sketch plan on xy(213) { outline = rect(134, 74, corner: 8) }
  body = extrude(plan, 12)
  soft = chamfer(edges(body.top, body.sides), 1.5)
  // Three pairs of steel pins catch three balls, so the cube always returns to the same place, here and in the reading box.
  // why: the pairs are uneven, so the frame goes in only one way
  sketch groove_plan on xy(218.4) {
    one = rect(12.6, 12.7)
    outline = move(turn(one, 136 deg), by: [-39, 23]) + move(turn(one, 224 deg), by: [-39, -23]) + move(turn(one, 0 deg), by: [39, 0])
  }
  grooves = cut(groove_plan, depth: 5.4)
  hold_holes = hole(body.top, at: hold_at, d: 6)
  level_holes = hole(body.top, at: level_at, d: 5.5)
  sketch nut_plan on xy(217.7) { outline = repeat(ngon(6, across: 8.2), at: level_at) }
  nut_pockets = cut(nut_plan, depth: 4.7)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame pins_a = place(origin: [-39, 23, 216.3], z: [0, 0, 1], x: [cos(136 deg), sin(136 deg), 0])
  frame pins_b = place(origin: [-39, -23, 216.3], z: [0, 0, 1], x: [cos(224 deg), sin(224 deg), 0])
  frame pins_c = place(origin: [39, 0, 216.3], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('pin.part','''
part "Штифт 4 × 12" {
  material "304 stainless"
  color "#b9bec4"
  bought
  designation "Штифт стальной 4 × 12 мм, ISO 2338"
  sketch a on yz { outline = circle(d: 4) }
  pins = extrude(a, 12, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('steel_ball.part','''
part "Стальной шарик 8 мм" {
  material "304 stainless"
  color "#c7ccd1"
  bought
  designation "Шарик стальной Ø8 мм"
  sketch half on xz { outline = path([0, -4], arc([0, 4], through: [4, 0])) }
  ball = revolve(half, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('carrier.part',r'''
part "Съёмная рамка куба" {
  // The same frame goes into the reading box, so its sizes match the frame there.
  material "PETG"
  color "#f2b134"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  let hold_at = [[-39, 0], [39, 13], [39, -13]]
  sketch plan on xy(199) { outline = rect(95, 72, corner: 4) }
  body = extrude(plan, 12)
  // why: in the reading box light leaves through the holder, so it is a frame and not a solid disc
  sketch window_plan on xy(211) { outline = rect(53.4, 52, center: [-0.3, 0], corner: 1) }
  window = cut(window_plan)
  sketch glass_plan on xy(203) { outline = rect(56.4, 56.4) }
  glass_pocket = cut(glass_plan, depth: 4)
  // The balls are glued into these cups.
  sketch cup_plan on body.top { outline = repeat(circle(d: 8.1), at: [[-39, 23], [-39, -23], [39, 0]]) }
  ball_cups = cut(cup_plan, depth: 3)
  // Magnets hold the frame in the reading box.
  sketch magnet_plan on body.top { outline = repeat(circle(d: 6.2), at: [[-12, 31.5], [-12, -31.5], [12, 31.5], [12, -31.5]]) }
  magnet_pockets = cut(magnet_plan, depth: 3.1)
  // Here three screws hold it, since peeling pulls much harder than magnets can.
  hold_holes = hole(body.top, at: hold_at, d: 5.6)
  sketch nut_plan on xy(204) { outline = repeat(ngon(6, across: 8.2), at: hold_at) }
  nut_pockets = cut(nut_plan, depth: 5)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame ball_a = place(origin: [-39, 23, 212], z: [0, 0, 1])
  frame ball_b = place(origin: [-39, -23, 212], z: [0, 0, 1])
  frame ball_c = place(origin: [39, 0, 212], z: [0, 0, 1])
}
''')
w('seed_glass.part','''
part "Стекло под куб" {
  material "Glass" (density: 0.0025 g/mm3)
  color "#cfeaf0"
  bought
  designation "Стекло 56 × 56 × 4 мм"
  sketch plan on xy(199) { outline = rect(56, 56, corner: 1) }
  glass = extrude(plan, 4)
'''+O+'}')
w('cube.part','''
part "Нейрокуб" {
  material "Cured clear resin" (density: 0.00118 g/mm3)
  color "#b9a7f5"
  made by print(process: "Resin")
  param size: length = 50 in 10..50 "Сторона куба"
  sketch plan on xy(199) { outline = rect(size, size) }
  body = extrude(plan, size, down: true)
'''+O+'}')
w('vat.part',r'''
part "Ванна принтера" {
  // Film frame, window and screws are read off the maker's photos to about 3 mm.
  // rough: the height
  material "6061-T6"
  color "#5a6068"
  bought
  designation "Родная ванна принтера"
  param tall: length = 32 in 20..34 "Высота ванны"
  sketch plan on xy { outline = rect(197, 131, corner: 12) }
  body = extrude(plan, tall)
  sketch opening_plan on body.top { outline = rect(164, 100, corner: 6) }
  opening = cut(opening_plan)
  soft = fillet(edges(body.top, body.sides), 2)
  // The vat's own two thumb screws go through here.
  thumb_holes = hole(body.top, at: [[-90, 0], [90, 0]], d: 5.6)
  film_screws = hole(body.bottom, at: [[-52.7, -57], [-17.6, -57], [17.6, -57], [52.7, -57], [-52.7, 57], [-17.6, 57], [17.6, 57], [52.7, 57], [-90, -17.5], [-90, 17.5], [90, -17.5], [90, 17.5], [-86.5, -54], [86.5, -54], [-86.5, 54], [86.5, 54]], d: 3, depth: 3)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('film.part','''
part "Плёнка ванны" {
  material "FEP" (density: 0.00215 g/mm3)
  color "#dfe9ee"
  bought
  designation "Плёнка FEP 0,15 мм под ванну Photon Mono 4, около 197 × 131 мм с дырками"
  sketch plan on xy { outline = rect(163.8, 99.8, corner: 6) }
  film = extrude(plan, 0.15, down: true)
'''+O+'}')
w('fork.part',r'''
part "Вилка под ванну" {
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  param thick: length = 40 in 30..44 "Толщина лап"
  // Both are measured on the printer's own arm once it is cut; the photos give 56 and 60, to about 3 and 6 mm.
  param grip_w: length = 56 in 48..62 "Ширина каретки"
  param saw_y: length = 60 in 54..68 "Место распила, назад от середины экрана"
  let cheek = 14
  let inner = grip_w / 2 + 0.3
  sketch plan on xy {
    frame_out = rect(205, 131, corner: 6)
    // why: the light is only about 110 mm wide this high up
    gap = rect(136, 112, center: [0, -18], corner: 5)
    cheeks = rect(2 * inner + 2 * cheek, 66, center: [0, 73], corner: 2)
    // What is left of the printer's arm sits between the cheeks, with its nut and lead screw.
    stub_room = rect(2 * inner, 80, center: [0, saw_y + 39])
    outline = round(frame_out - gap + cheeks, 3) - stub_room
  }
  arms = extrude(plan, thick, down: true)
  // The film's edge lies in this shallow step, so the vat's frame sits flat on the rim.
  sketch step_plan on arms.start { outline = rect(168, 104, corner: 7) }
  film_step = cut(step_plan, depth: 0.6)
  // Room for the heads of the film's screws.
  film_screw_room = hole(arms.top, at: [[-52.7, 57], [-17.6, 57], [17.6, 57], [52.7, 57], [-90, -17.5], [-90, 17.5], [90, -17.5], [90, 17.5], [-86.5, -54], [86.5, -54], [-86.5, 54], [86.5, 54]], d: 8, depth: 2)
  // The vat's own two screw holes hold it, and these lips keep it from turning.
  sketch lip_plan on xy { outline = repeat(rect(3.4, 60, corner: 1), at: [[-100.8, 0], [100.8, 0]]) }
  lips = extrude(lip_plan, 4)
  vat_bolts = hole(arms.top, at: [[-90, 0], [90, 0]], d: 5.6)
  sketch nut_plan on arms.bottom { outline = repeat(ngon(6, across: 8.2), at: [[-90, 0], [90, 0]]) }
  nut_wells = cut(nut_plan, depth: thick - 12)
  // This ear presses the end switch at the top of the travel.
  sketch ear_plan on xy(10) { outline = rect(20, 6.4, center: [51, 102.8], corner: 1) }
  ear = extrude(ear_plan, 10 + thick, down: true)
  // Three screws a side go into the carriage. These holes also guide the drill.
  sketch grip_plan on yz(60) { outline = repeat(circle(d: 5.4), at: [[87, -9], [87, -31], [95, -20]]) }
  grip_holes = cut(grip_plan, depth: 120)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('carriage.part',r'''
part "Каретка принтера с обрезком рычага" {
  // Read off the maker's side photo to about 3 mm.
  material "A356-T6"
  color "#6b727b"
  bought
  designation "Родная каретка принтера, рычаг отпилен перед гайкой"
  sketch plan on xy(-62) { outline = rect(56, 24.4, center: [0, 95.4], corner: 2) }
  body = extrude(plan, 64)
  sketch stub_plan on xy(-26) { outline = rect(50, 24, center: [0, 72]) }
  stub = extrude(stub_plan, 20)
  screw_hole = hole(stub.top, at: [0, 75], d: 10.4)
  sketch nut_room_plan on body.top { outline = circle(d: 24, center: [0, 75]) }
  nut_room = cut(nut_room_plan, depth: 8)
  threads_r = hole(body.right, at: [[87, -9], [87, -31], [95, -20]], thread: "M5", depth: 12)
  threads_l = hole(body.left, at: [[-87, -9], [-87, -31], [-95, -20]], thread: "M5", depth: 12)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('switch_bracket.part',r'''
part "Держатель концевика" {
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  sketch block_plan on xy(209) { outline = rect(8, 27.4, center: [65.9, 85.8], corner: 1) }
  block = extrude(block_plan, 24)
  sketch arm_plan on xy(209) { outline = rect(28, 6, center: [55.9, 96.5], corner: 1) }
  arm = extrude(arm_plan, 10)
  // The screw goes into the post's groove, so the switch slides up and down for the first layer.
  post_screw = hole(block.left, at: [-80, 227], d: 5.5)
  switch_screws = hole(arm.back, at: [[-46, 214], [-55.5, 214]], d: 2.2, depth: 5)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('end_switch.part','''
part "Концевик принтера" {
  material "ABS"
  color "#24272c"
  bought
  designation "Родной концевой выключатель принтера"
  sketch plan on xy(211) { outline = rect(19.8, 6.4, center: [50.75, 102.75]) }
  body = extrude(plan, 10)
  sketch lever_plan on xy(209.6) { outline = rect(17, 4, center: [50, 102.7]) }
  lever = extrude(lever_plan, 0.5)
  sketch hinge_plan on xy(209.6) { outline = rect(1, 4, center: [58, 102.7]) }
  hinge = extrude(hinge_plan, 2)
  color lever.sides "#c7ccd1"
  color lever.start "#c7ccd1"
'''+O+'}')
w('laser_holder.part',f'''
part "Держатель лазера" {{
  material "PETG"
  color "{TL}"
{PR}  param laser_d: length = 12 in 8..18 "Диаметр лазера"
  sketch flange_plan on xy(-418) {{ outline = rect(72, 72, corner: 8) }}
  flange = extrude(flange_plan, 12)
  sketch tube_plan on xy(-407) {{ outline = circle(d: 21) }}
  tube = extrude(tube_plan, 27)
  bore = hole(tube.top, at: [0, 0], d: laser_d + 0.2)
  // The slit lets the side screw squeeze the laser.
  sketch slit_plan on xy {{ outline = rect(1.6, 40, center: [0, -20]) }}
  slit = cut(slit_plan)
  // This peg presses a switch inside the tower. Without the holder the switch opens, and the laser should lose its power.
  sketch peg_plan on xy(-407) {{ outline = circle(d: 6, center: [0, 28]) }}
  peg = extrude(peg_plan, 12.4)
  // Wide holes let the laser shift 2 mm until the light spot is in the middle.
  floor_screws = hole(flange.bottom, at: grid(center: [0, 0], count: [2, 2], step: [50, 50]), d: 8)
  clamp_hole = hole(flange.right, at: [-12, -412], d: 3.4)
  clamp_head = hole(flange.right, at: [-12, -412], d: 6.6, depth: 26)
  clamp_nut = hole(flange.left, at: [12, -412], d: 6.6, depth: 28)
{O}}}
''')
w('laser.part','''
part "Лазер 405 нм" {
  // rough: a common 12 mm module; its own small lens is turned until the light focuses just in front and then fans out
  material "360 brass"
  color "#c9a24a"
  bought
  designation "Лазерный модуль 405 нм, около 100 мВт, Ø12 × 45 мм, с драйвером и настраиваемой линзой"
  param d: length = 12 in 8..18 "Диаметр"
  param length: length = 45 in 30..60 "Длина"
  sketch plan on xy(-368) { outline = circle(d: d) }
  body = extrude(plan, length, down: true)
  sketch nose_plan on body.top { outline = circle(d: 8) }
  nose = extrude(nose_plan, 3)
  sketch eye_plan on nose.end { outline = circle(d: 5) }
  eye = cut(eye_plan, depth: 1)
  color eye.floor "#9f86ff"
  tip = chamfer(edges(body.top, body.sides), 0.6)
'''+O+'}')
w('foot.part','''
part "Резиновая ножка" {
  material "Rubber" (density: 0.0012 g/mm3)
  color "#2a2c30"
  bought
  designation "Резиновая ножка Ø28 × 10 мм с клеем"
  sketch half on xz { outline = polygon([[0, 0], [14, 0], [13, -10], [0, -10]]) }
  body = revolve(half, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('rod.part','''
part "Шпилька M5" {
  material "304 stainless"
  color "#b9bec4"
  bought
  param length: length = 345 in 200..700 "Длина шпильки"
  designation "Шпилька M5, отрезать {length} мм"
  sketch plan on xy { outline = circle(d: 5) }
  rod = extrude(plan, length)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('nut.part','''
part "Гайка M5" {
  material "304 stainless"
  color "#b9bec4"
  bought
  designation "Гайка M5, ISO 4032"
  sketch plan on xy { outline = ngon(6, across: 8) - circle(d: 5) }
  nut = extrude(plan, 4.4)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('cap_screw.part','''
part "Винт с внутренним шестигранником" {
  material "304 stainless"
  color "#a9afb6"
  bought
  param d: length = 5 in 2..6 "Резьба"
  param length: length = 40 in 4..60 "Длина"
  designation "Винт ISO 4762 M{d} × {length}"
  let head = d * 1.7
  sketch head_plan on xy { outline = circle(d: head) - ngon(6, across: d * 0.8) }
  head_ring = extrude(head_plan, d)
  sketch core_plan on xy { outline = circle(d: head) }
  core = extrude(core_plan, d * 0.5)
  sketch rod_plan on xy { outline = circle(d: d) }
  rod = extrude(rod_plan, length, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('washer_screw.part','''
part "Винт M4 с шайбой" {
  material "304 stainless"
  color "#a9afb6"
  bought
  param length: length = 8 in 4..50 "Длина"
  designation "Винт M4 × {length} с широкой шайбой Ø12"
  sketch washer_plan on xy { outline = circle(d: 12) }
  washer = extrude(washer_plan, 1)
  sketch head_plan on xy(1) { outline = circle(d: 7) }
  head = extrude(head_plan, 3)
  sketch key_plan on head.end { outline = ngon(6, across: 3) }
  key = cut(key_plan, depth: 1.8)
  sketch rod_plan on xy { outline = circle(d: 4) }
  rod = extrude(rod_plan, length, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('nylon_plug.part','''
part "Пробка M6 из нейлона" {
  material "Nylon" (density: 0.00115 g/mm3)
  color "#f4f1e8"
  bought
  designation "Винт M6 × 8 нейлоновый"
  sketch head_plan on xy { outline = circle(d: 10) }
  head = extrude(head_plan, 3)
  sketch slot_plan on head.end { outline = rect(12, 1.4) }
  slot_cut = cut(slot_plan, depth: 1.5)
  sketch rod_plan on xy { outline = circle(d: 6) }
  rod = extrude(rod_plan, 3.9, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('board.part','''
part "Плата принтера" {
  // rough: size and screw places are read off the maker's photos
  material "FR4" (density: 0.00185 g/mm3)
  color "#1f2a33"
  bought
  designation "Родная плата принтера"
  sketch plan on xy { outline = rect(150, 62, corner: 2) }
  pcb = extrude(plan, 1.6)
  screws = hole(pcb.top, at: grid(center: [0, 0], count: [2, 2], step: [140, 52]), d: 3.4)
  sketch chip_plan on pcb.top { outline = rect(16, 16, center: [-22, 8]) + rect(13, 13, center: [22, -4]) + rect(10, 10, center: [-6, -10]) }
  chips = extrude(chip_plan, 2)
  sketch socket_plan on pcb.top { outline = rect(24, 6, center: [40, -24]) + rect(14, 14, center: [-62, 10]) + rect(12, 8, center: [-50, -22]) + circle(d: 9, center: [-44, 16]) }
  sockets = extrude(socket_plan, 7)
  color sockets.end "#d9d6cb"
  color sockets.sides "#d9d6cb"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('touch.part','''
part "Сенсорный экранчик" {
  // rough: measure the donor's own
  material "FR4" (density: 0.00185 g/mm3)
  color "#1f2a33"
  bought
  designation "Родной сенсорный экран принтера"
  sketch plan on xy { outline = rect(92, 60, corner: 2) }
  pcb = extrude(plan, 1.6)
  screws = hole(pcb.top, at: grid(center: [0, 0], count: [2, 2], step: [84, 52]), d: 3.4)
  sketch glass_plan on pcb.bottom { outline = rect(73, 45, corner: 1.5) }
  glass = extrude(glass_plan, 8.6)
  color glass.end "#101418"
  color glass.sides "#101418"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('usb_socket.part','''
part "Гнездо USB на панель" {
  material "ABS"
  color "#24272c"
  bought
  designation "Удлинитель USB A на панель, винты через 28 мм"
  sketch plan on xy { outline = slot(from: [0, -14], to: [0, 14], width: 10) }
  face = extrude(plan, 2)
  sketch body_plan on xy { outline = rect(7.4, 14.4) }
  body = extrude(body_plan, 18, down: true)
  sketch mouth_plan on face.end { outline = rect(5, 12) }
  mouth = cut(mouth_plan, depth: 9)
  screws = hole(face.end, at: [[0, -14], [0, 14]], d: 3.2)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
_pb='''
part "Деталь на панель" {
  material "ABS"
  color "#24272c"
  bought
  param d: length = 12 in 6..20 "Диаметр"
  designation "@D"
  sketch plan on xy { outline = circle(d: d + 5) }
  face = extrude(plan, @[2, 3, 2]@)
  sketch body_plan on xy { outline = circle(d: d) }
  body = extrude(body_plan, 20, down: true)
  sketch top_plan on face.end { outline = rect(@[6, 3, 3]@, @[6, 9, 3]@, corner: @[2.9, 0.2, 1.4]@) }
  top = cut(top_plan, depth: 1)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}'''
import re as _re
for _i,(_n,_t,_d,_g) in enumerate([('power_socket','Гнездо питания',12,'Гнездо питания 5,5 × 2,1 мм на панель, дырка Ø12 мм'),('key_switch','Выключатель с ключом',12,'Выключатель с ключом на панель, дырка Ø12 мм'),('lamp','Лампочка',8,'Лампочка светодиодная на панель, дырка Ø8 мм')]):
    _p=_re.sub(r'@\[([^\]]*)\]@',lambda m:m[1].split(',')[_i].strip(),_pb).replace('Деталь на панель',_t).replace('@D',_g).replace('= 12 in',f'= {_d} in')
    w(_n+'.part',_p)

w('reed.part','''
part "Датчик колпака" {
  material "ABS"
  color "#f4f4f1"
  bought
  designation "Геркон с магнитом, как на дверь (MC-38)"
  sketch plan on xy { outline = rect(9, 28, corner: 1) }
  body = extrude(plan, 15)
  soft = chamfer(edges(body.top, body.sides), 1)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')

w('shoe.part','''
part "Башмак" {
  // why: with the feet right under the corners the tall tower tipped at about 13 degrees
  material "PETG"
  color "#1f9e94"
  made by print@@
  or made by print(process: "SLS"), material "PA12"
  param reach: length = 18 in 10..30 "Вылет ножки"
  // The corner of the tower is at 0, 0 and the same shoe fits all four corners.
  sketch plan on xy(-12) {
    toe = slot(from: [-17, -17], to: [reach, reach], width: 34)
    heel = rect(39.3, 39.3, center: [-15.35, -15.35], corner: 4)
    outline = round(toe + heel, 6)
  }
  body = extrude(plan, 12)
  // Two lips hold the tower's corner, so the shoe can't turn.
  sketch lip_plan on xy {
    side = rect(4, 20, center: [2.3, -25], corner: 1)
    outline = side + turn(mirror(side, across: y), -90 deg)
  }
  lips = extrude(lip_plan, 10)
  rod_hole = hole(body.top, at: [-12, -12], d: 5.6)
  sketch nut_plan on xy(-6.2) { outline = circle(d: 12.4, center: [-12, -12]) }
  nut_pocket = cut(nut_plan, depth: 6)
  // why: this narrow slot lets the pocket roof print as a bridge without supports
  sketch bridge_plan on xy(-5.8) { outline = rect(5.6, 11, center: [-12, -12]) }
  bridge_help = cut(bridge_plan, depth: 0.4)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('tube.part','''
part "Трубка стойки" {
  material "6061-T6"
  color "#c9ced3"
  bought
  param length: length = 189 in 100..400 "Длина трубки"
  designation "Алюминиевая трубка Ø12 × 2 мм, отрезать ровно {length} мм"
  sketch plan on xy { outline = circle(d: 12) - circle(d: 8) }
  tube = extrude(plan, length)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('stud.part','''
part "Шпилька M6" {
  material "304 stainless"
  color "#b9bec4"
  bought
  param length: length = 243 in 100..400 "Длина шпильки"
  designation "Шпилька M6, отрезать {length} мм"
  sketch plan on xy { outline = circle(d: 6) }
  rod = extrude(plan, length)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('nut6.part','''
part "Гайка M6" {
  material "304 stainless"
  color "#b9bec4"
  bought
  designation "Гайка M6, ISO 4032"
  sketch plan on xy { outline = turn(ngon(6, across: 10), 30 deg) - circle(d: 6) }
  nut = extrude(plan, 5)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('lead_nut.part','''
part "Гайка винта подъёма" {
  material "360 brass"
  color "#c9a24a"
  bought
  designation "Родная гайка T8: фланец Ø22, четыре винта по кругу Ø16"
  sketch flange_plan on xy { outline = circle(d: 22) - circle(d: 8.4) - repeat(circle(d: 3.4), at: ring(center: [0, 0], d: 16, count: 4, start: 45 deg)) }
  flange = extrude(flange_plan, 3.5)
  sketch neck_plan on xy { outline = circle(d: 10.2) - circle(d: 8.4) }
  neck = extrude(neck_plan, 10, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('magnet.part','''
part "Магнит 6 × 3" {
  material "Neodymium" (density: 0.0075 g/mm3)
  color "#c3c8cd"
  bought
  designation "Неодимовый магнит Ø6 × 3 мм"
  sketch plan on xy { outline = circle(d: 6) }
  disc = extrude(plan, 3)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('main_switch.part','''
part "Главный выключатель" {
  material "ABS"
  color "#24272c"
  bought
  designation "Круглый клавишный выключатель на панель, дырка Ø20 мм, от 3 А"
  sketch plan on xy { outline = circle(d: 23) }
  face = extrude(plan, 2)
  sketch body_plan on xy { outline = circle(d: 20) }
  body = extrude(body_plan, 18, down: true)
  sketch key_plan on face.end { outline = rect(10, 15, corner: 1) }
  key = extrude(key_plan, 2.5)
  color key.end "#c23b2e"
  color key.sides "#c23b2e"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('laser_switch.part','''
part "Выключатель лазера под держателем" {
  material "ABS"
  color "#c23b2e"
  bought
  designation "Микровыключатель с рычажком, 20 × 6 × 10 мм, контакт замкнут при нажатии"
  // Drawn pressed, as when the laser holder is in place.
  sketch plan on xy(1.4) { outline = rect(19.8, 6.4) }
  body = extrude(plan, 10)
  sketch hole_plan on xz(4) { outline = repeat(circle(d: 2.2), at: [[-4.75, 9.6], [4.75, 9.6]]) }
  screw_holes = cut(hole_plan, depth: 8)
  sketch lever_plan on xy { outline = rect(17, 4, center: [-1, 0]) }
  lever = extrude(lever_plan, 0.5)
  sketch hinge_plan on xy { outline = rect(1, 4, center: [7, 0]) }
  hinge = extrude(hinge_plan, 2)
  color lever.sides "#c7ccd1"
  color lever.start "#c7ccd1"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
def label(n,W,Ht,lines):
    tx=' + '.join(f'text("{a}", height: {h}, font: serif, at: [{-W/2+2.2:g}, {y:g}])' for a,h,y in lines)
    w(n+'.part',f'''
part "Наклейка «Лазер»" {{
  material "Vinyl" (density: 0.0013 g/mm3)
  color "#f6c915"
  bought
  designation "Жёлтая наклейка «Осторожно, лазер», {W} × {Ht} мм"
  sketch plan on xy {{ outline = rect({W}, {Ht}, corner: 1.5) }}
  sheet = extrude(plan, 0.3)
  sketch word_plan on sheet.end {{ outline = {tx} }}
  words = cut(word_plan, depth: 0.1)
  color words.floor "#111111"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
label('label_holder',34,18,[('ЛАЗЕР 405 нм',2.6,4.2),('ВЫНЬ ВИЛКУ',2.6,-1.2),('НЕ СМОТРИ',2.6,-6.6)])
label('label_cover',84,40,[('ОСТОРОЖНО, ЛАЗЕР',5,10),('405 нм, около 100 мВт',4,1),('Не снимай колпак,',4,-7),('пока горит лампочка',4,-14)])
# assembly
fx=[];us=[];fr=[]
def use(n,file,args='',copies=None):
    us.append(f'  use {n} = part("{file}.part"{", "+args if args else ""}{", copies: "+str(copies) if copies else ""})')
def at_o(n,file,parent='low',args=''):
    use(n,file,args); fx.append(f'  joint {n}_j = fixed({parent}.o, {n}.o, same_way: true)')
def put(n,file,pts,parent,z='[0, 0, 1]',x='[1, 0, 0]',args=''):
    # frames in assembly: use offset frames on parent.o
    use(n,file,args,len(pts) if len(pts)>1 else None)
    if len(pts)==1:
        fx.append(f'  joint {n}_j = fixed({parent}.o, {n}.seat, same_way: true, offset_a: place(origin: {list(pts[0])}, z: {z}, x: {x}))')
    else:
        for i,p in enumerate(pts):
            fx.append(f'  joint {n}_{i} = fixed({parent}.o, {n}[{i}].seat, same_way: true, offset_a: place(origin: {list(p)}, z: {z}, x: {x}))')
us.append('  use low = part("tower_low.part")')
at_o('mid','tower_mid');at_o('tray','lens_tray')
use('lens','lens');fx.append('  joint lens_j = fixed(tray.lens_seat_frame, lens.seat, same_way: true)')
at_o('donor','donor_top');at_o('lcd','lcd')
at_o('base','base_plate','donor');at_o('prism','prism_frame','base')
at_o('glass_low','base_glass','prism');use('pane_r','roof_glass');fx.append('  joint pane_r_j = fixed(prism.oy, pane_r.oy, same_way: true)')
use('pane_l','roof_glass','mirror: yz');fx.append('  joint pane_l_j = fixed(prism.oy, pane_l.oy, same_way: true)')
at_o('oil','oil','prism')
put('posts','post',[(-80,80,5),(80,80,5)],'base')
put('tubes','tube',[(-80,-75.5,46),(80,-75.5,46)],'base')
put('studs','stud',[(-80,-75.5,9),(80,-75.5,9)],'base')
put('stud_nuts_low','nut6',[(-80,-75.5,11.7),(80,-75.5,11.7)],'base')
put('stud_nuts_top','nut6',[(-80,-75.5,245),(80,-75.5,245)],'bridge')
put('nut_sr','lead_nut',[(0,75,-6)],'carriage')
at_o('bridge','bridge','base');at_o('socket','socket','bridge')
at_o('carrier','carrier','socket');at_o('seed','seed_glass','carrier');at_o('cube','cube','carrier')
use('pins','pin','',6)
for i,c in enumerate('abc'):
    for k in (0,1): fx.append(f'  joint pins_{2*i+k} = fixed(socket.pins_{c}, pins[{2*i+k}].seat, same_way: true, offset_a: place(origin: [0, {[-4.25,4.25][k]}, 0], z: [0, 0, 1], x: [1, 0, 0]))')
use('balls','steel_ball','',3)
for i,c in enumerate('abc'): fx.append(f'  joint balls_{i} = fixed(carrier.ball_{c}, balls[{i}].seat, same_way: true)')
use('carriage','carriage')
fx.append('  // The film goes down as the cube grows: 50 is the first layer, 0 the finished cube.\n  joint film_lift = prismatic(donor.slide, carriage.o, limit: 0..50, at: 0, same_way: true, offset_a: place(origin: [0, 0, 149], z: [0, 0, 1], x: [1, 0, 0]))')
at_o('fork','fork','carriage');at_o('vat','vat','fork');at_o('film','film','vat')
use('cover','cover');fx.append('  // The cover stands beside the machine here, so that the inside can be seen. For work it goes back on top.\n  joint cover_place = parallel(donor.slide, cover.slide, at_x: 270, at_y: 0, at_z: -428, limit_x: 0..270, limit_y: 0..10, limit_z: -428..300, same_way: true)')
at_o('bracket','switch_bracket','base');at_o('end_switch','end_switch','bracket')
at_o('laser_holder','laser_holder');at_o('laser','laser','laser_holder')
put('feet','foot',[(-133,-106,-418),(133,-106,-418),(-133,165,-418),(133,165,-418)],'low')
R=[(-103,-76),(103,-76),(-103,135),(103,135)]
for _i,(_x,_y,_d) in enumerate([(115,147,'[1, 0, 0]'),(-115,147,'[0, 1, 0]'),(-115,-88,'[-1, 0, 0]'),(115,-88,'[0, -1, 0]')]):
    if not _i: use('shoes','shoe','',4)
    fx.append(f'  joint shoes_{_i} = fixed(low.o, shoes[{_i}].seat, same_way: true, offset_a: place(origin: [{_x}, {_y}, -406], z: [0, 0, 1], x: {_d}))')
put('rods','rod',[(x,y,-417) for x,y in R],'low')
put('rod_nuts_low','nut',[(x,y,-416.6) for x,y in R],'low')
put('rod_nuts_top','nut',[(x,y,-78) for x,y in R],'tray')
from math import cos,sin,radians
put('lens_clips','washer_screw',[(round(85*cos(radians(a)),3),round(85*sin(radians(a)),3),-76.3) for a in (45,135,225,315)],'tray',args='length: 5')
CS=[(-74,-79),(74,-79),(-107,54),(107,54),(-76,137),(76,137)]
put('case_screws','washer_screw',[(x,y,-41) for x,y in CS],'tray',z='[0, 0, -1]',args='length: 35')
put('laser_screws','washer_screw',[(x,y,-418) for x in(-25,25) for y in(-25,25)],'laser_holder',z='[0, 0, -1]',args='length: 20')
put('laser_clamp','cap_screw',[(10,-12,-412)],'laser_holder',z='[1, 0, 0]',x='[0, 1, 0]',args='d: 3, length: 20')
put('prism_clips','washer_screw',[(x,y,8) for x in(-56,56) for y in(-50.5,50.5)],'base',args='length: 6')
put('base_screws','cap_screw',[(x,y,8) for x in(-50,50) for y in(-68,68)],'base',args='length: 16')
put('thumb_thread_screws','cap_screw',[(-90,0,8),(90,0,8)],'base',args='length: 16')
put('clamp_r','cap_screw',[(95,80,26)],'base',z='[1, 0, 0]',x='[0, 1, 0]',args='length: 10')
put('clamp_l','cap_screw',[(-95,80,26)],'base',z='[-1, 0, 0]',x='[0, 1, 0]',args='length: 10')
put('post_screws','cap_screw',[(-80,80,245),(80,80,245)],'bridge',args='length: 25')
LV=[(57,0),(-57,24),(-57,-24)]
HD=[(-39,0),(39,13),(39,-13)]
put('level_screws','cap_screw',[(x,y,248) for x,y in LV],'bridge',args='length: 40')
put('level_nuts','nut',[(x,y,230.6) for x,y in LV],'bridge')
put('socket_nuts','nut',[(x,y,213.2) for x,y in LV],'socket')
put('hold_screws','cap_screw',[(x,y,225) for x,y in HD],'socket',args='length: 25')
put('hold_nuts','nut',[(x,y,199.4) for x,y in HD],'carrier')
put('frame_magnets','magnet',[(x,y,208) for x in(-12,12) for y in(-31.5,31.5)],'carrier')
put('vat_bolts','cap_screw',[(-90,0,32),(90,0,32)],'vat',args='length: 50')
put('vat_nuts','nut',[(-90,0,-16.6),(90,0,-16.6)],'fork')
GR=[(87,-9),(87,-31),(95,-20)]
put('grip_screws_r','cap_screw',[(42.3,y,z) for y,z in GR],'fork',z='[1, 0, 0]',x='[0, 1, 0]',args='length: 20')
put('grip_screws_l','cap_screw',[(-42.3,y,z) for y,z in GR],'fork',z='[-1, 0, 0]',x='[0, 1, 0]',args='length: 20')
put('switch_screw','cap_screw',[(61.9,80,227)],'bracket',z='[-1, 0, 0]',x='[0, 1, 0]',args='length: 12')
use('plug','nylon_plug');fx.append('  joint plug_j = fixed(prism.plug_seat, plug.seat, same_way: true)')
use('board','board');fx.append('  joint board_j = fixed(mid.board_seat, board.seat, same_way: true)')
use('touch','touch');fx.append('  joint touch_j = fixed(mid.touch_seat, touch.seat, same_way: true)')
use('usb','usb_socket');fx.append('  joint usb_j = fixed(mid.usb_seat, usb.seat, same_way: true)')
put('key_switch','key_switch',[(70,-88,-364)],'low',z='[0, -1, 0]')
put('lamp','lamp',[(45,-88,-364)],'low',z='[0, -1, 0]')
put('power','power_socket',[(-70,147,-379)],'low',z='[0, 1, 0]',x='[-1, 0, 0]')
put('reed','reed',[(70,122,0)],'donor',x='[0, 1, 0]');put('magnet_reed','reed',[(70,138,0)],'cover',x='[0, 1, 0]')
put('main_switch','main_switch',[(5,-88,-364)],'low',z='[0, -1, 0]')
put('laser_switch','laser_switch',[(0,29.1,-394.6)],'low')
put('laser_switch_screws','cap_screw',[(-4.75,25.9,-385),(4.75,25.9,-385)],'low',z='[0, -1, 0]',args='d: 2, length: 10')
put('label_holder','label_holder',[(0,-20,-418)],'laser_holder',z='[0, 0, -1]',x='[1, 0, 0]')
put('label_cover','label_cover',[(-40,-86,60)],'cover',z='[0, -1, 0]')
fits='''  fit laser_threads = threaded(laser_screws, low)
  fit prism_threads = threaded(prism_clips, base)
  fit base_threads = threaded(base_screws, donor)
  fit case_threads = threaded(case_screws, donor)
  fit post_threads = threaded(post_screws, posts)
  fit lens_threads = threaded(lens_clips, tray)
  fit switch_threads = threaded(laser_switch_screws, low)
  fit grip_r = threaded(grip_screws_r, carriage)
  fit grip_l = threaded(grip_screws_l, carriage)
  fit thumb_threads = threaded(thumb_thread_screws, donor)
  fit plug_threads = threaded(plug, prism)
  pose first_layer = [film_lift: 50]
  pose cover_on = [cover_place.x: 0, cover_place.z: 0]
'''
w('main.asm','assembly "Принтер выращивает нейрокубы" {\n'+'\n'.join(us)+'\n'+'\n'.join(fx)+'\n'+fits+'}')
