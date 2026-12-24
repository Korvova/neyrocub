import math,os,sys
P=sys.argv[1]; os.makedirs(P,exist_ok=True)
for f in os.listdir(P):
    if f.endswith('.part.txt') or f.endswith('.asm.txt'): os.remove(P+'/'+f)
def n(v):
    if isinstance(v,(list,tuple)): return '['+', '.join(n(x) for x in v)+']'
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def add(a,b,k=1): return [a[i]+k*b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(a):
    l=math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def pl(o,z,x): return f"place(origin: {n(o)}, z: {n(z)}, x: {n(x)})"
O="  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
S="  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
def w(name,title,head,body): open(f"{P}/{name}.part.txt","w",encoding="utf8",newline="\n").write(f'partdown 2\npart "{title}" {{\n{head}{body}}}\n')
def pr(color,walls=4,infill=30,mat="PETG"): return f'  material "{mat}"\n  color "{color}"\n  made by print(walls: {walls}, infill: {infill})\n'
def bt(mat,color,des,dens=None,params=""):
    m=f'  material "{mat}"'+(f' (density: {dens} g/mm3)' if dens else '')
    return m+f'\n  color "{color}"\n  bought\n{params}  designation "{des}"\n'
G="#3b4048"; WH="#f3ece0"; DK="#2b2d32"
D1,D3b,D3=14,134,139
A=math.radians(15.3); ca,sa=math.cos(A),math.sin(A)
B=math.radians(24); cb,sb=math.cos(B),math.sin(B)
CHIP=[72,74,56]; M1=[72,-40,56]; L1=[-14,-40,56]; M2=[-82,-40,56]; M3=[-82,-40,178]
CUBE=[-5,-18.9,178]; L2=[63.5,-37.6,178]; M4=[92.4,-45.5,178]; CAM=[92.4,7,178]
LC=[72,74-120*cb,56+120*sb]; MI=[72,74-146*cb,56+146*sb]
yl,zl=MI[1],MI[2]
SPL=[-82,-40,116]; MC=[-40,-21.25,97.25]; e=[math.cos(math.radians(30.6)),math.sin(math.radians(30.6)),0]
print('LC',LC,'MI',MI)
UP=[0,0,1]
top3=[];bot3=[];low=[]     # screws: on top of upper deck, under it, on lower deck
BP=[[-114.5,2],[115,12],[34,92.5],[-30,92.5],[88,-118.2]]
BOS=n(BP); BOSM=n([[a,-b] for a,b in BP])
# ---------- shells
SWY=[-102,61.5]
PADS=""
for sx,sn in((-1,"left"),(1,"right")):
    for yy,yn in((-102,"front"),(61.5,"back")):
        if yy<0: lo=[[118,-112],[119.6,-107],[120,-102],[120,-91],[109.05,-91],[109.05,-112]]; hi=[[118,-112],[119.6,-107],[120,-102],[120,-91],[118.8,-91],[116.4,-112]]
        else: lo=[[120,50.5],[120,72.5],[109.05,72.5],[109.05,50.5]]; hi=[[120,50.5],[120,72.5],[118.8,72.5],[118.8,50.5]]
        m=f"{yn}_{sn}"; L=n([[sx*a,b] for a,b in lo]); H=n([[sx*a,b] for a,b in hi])
        PADS+=f"  sketch {m}_plan on xy(172) {{ outline = polygon({L}) }}\n  {m}_pad = extrude({m}_plan, 20)\n  sketch {m}_low on xy(191.9) {{ outline = polygon({L}) }}\n  sketch {m}_high on xy(203) {{ outline = polygon({H}) }}\n  {m}_slope = loft([{m}_low, {m}_high])\n  frame {m}_face = place(origin: {n([sx*109.05,yy,182])}, z: {n([-sx,0,0])}, x: [0, 1, 0])\n  sketch {m}_hole_plan on {m}_face {{ outline = repeat(circle(d: 3.3), at: [[-7, 0], [7, 0]]) }}\n  {m}_taps = cut({m}_hole_plan, depth: 8)\n"
w("base","Основание",pr(DK,4,25),f'''  sketch plan on xy(4) {{ outline = rect(244, 226, center: [0, -13], corner: 24) }}
  slab = extrude(plan, 10)
  foot_rim = chamfer(edges(slab.bottom, slab.sides), 4)
  // The lower deck lies in this recess.
  sketch well_plan on slab.top {{
    bosses = repeat(circle(d: 13), at: {BOS})
    outline = rect(230, 212, center: [0, -13], corner: 17) - bosses
  }}
  well = cut(well_plan, depth: 5)
  // This raised lip stands inside the shell, so no light gets out at the seam.
  sketch lip_plan on slab.top {{
    room = repeat(circle(d: 12), at: {BOS})
    outline = rect(237, 219, center: [0, -13], corner: 20.5) - rect(232, 214, center: [0, -13], corner: 18) - room
  }}
  seam_lip = extrude(lip_plan, 5)
  post_holes = hole(slab.bottom, at: [[-106, 80], [105, 80], [-106, -80], [106, -82]], d: 5.5)
  shell_holes = hole(slab.bottom, at: {BOSM}, d: 3.4)
  // Cool air comes in here, runs through a flat channel and comes up further back, so light can't get out.
  sketch channel_plan on xy(9) {{ outline = rect(90, 50, center: [-55, 55]) }}
  channel = cut(channel_plan, depth: 2)
  sketch intake_plan on xy(9) {{ outline = repeat(slot(from: [-92, 0], to: [-18, 0], width: 4), at: row(from: [0, 34], to: [0, 48], count: 3)) }}
  intake = cut(intake_plan, depth: 6)
{O}  frame print_bed = place(slab.bottom, at: [0, 0])
''')
w("lower_shell","Нижний корпус",pr(WH,4,20),f'''  sketch plan on xy(14) {{ outline = rect(244, 226, center: [0, -13], corner: 24) - rect(238, 220, center: [0, -13], corner: 21) }}
  wall = extrude(plan, 81)
  // The collar reaches up inside the upper shell, so the seam has no straight way out for light.
  sketch collar_plan on xy(86) {{ outline = rect(238.4, 220.4, center: [0, -13], corner: 21.2) - rect(231.2, 213.2, center: [0, -13], corner: 17.6) }}
  collar_root = extrude(collar_plan, 8.8)
  sketch collar_top_plan on xy(90) {{ outline = rect(237.2, 219.2, center: [0, -13], corner: 20.6) - rect(231.2, 213.2, center: [0, -13], corner: 17.6) }}
  collar = extrude(collar_top_plan, 13)
  // why: the underside slopes, so it prints without supports
  sketch slope_low on xy(85.9) {{ outline = rect(238, 220, center: [0, -13], corner: 21) }}
  sketch slope_high on xy(89.4) {{ outline = rect(231, 213, center: [0, -13], corner: 17.5) }}
  slope = cut(loft: [slope_low, slope_high])
  sketch boss_plan on xy(14) {{
    all = repeat(circle(d: 11), at: {BOS}) & rect(240, 222, center: [0, -13], corner: 22)
    outline = all
  }}
  bosses = extrude(boss_plan, 18)
  boss_holes = hole(bosses.bottom, at: {BOSM}, thread: "M3", depth: 14)
  // Four thicker places take the screws of the upper shell, two behind and two in front.
  sketch nut_plan on xy(90) {{ outline = repeat(rect(14, 8, center: [0, 92.4]), at: [[-70, 0], [70, 0]]) + repeat(rect(14, 8, center: [0, -118.4]), at: [[-85, 0], [85, 0]]) }}
  screw_pads = extrude(nut_plan, 13)
  frame back_face = place(origin: [0, 100, 0], z: [0, 1, 0], x: [-1, 0, 0])
  shell_taps = hole(back_face, at: [[-70, 99], [70, 99]], thread: "M3", depth: 11)
  frame front_face = place(origin: [0, -126, 0], z: [0, -1, 0], x: [1, 0, 0])
  front_taps = hole(front_face, at: [[-85, 99], [85, 99]], thread: "M3", depth: 11)
  sketch screen_plan on front_face {{ outline = rect(164, 58, center: [-9, 53], corner: 3) }}
  screen_opening = cut(screen_plan, depth: 8)
  button_hole = hole(front_face, at: [88, 54], d: 16.3, depth: 8)
  key_hole = hole(back_face, at: [90, 70], d: 16.3, depth: 8)
  power_hole = hole(back_face, at: [62, 70], d: 12.3, depth: 8)
  reset_hole = hole(back_face, at: [36, 70], d: 12.3, depth: 8)
  sketch vent_plan on back_face {{ outline = repeat(slot(from: [-16, 0], to: [16, 0], width: 3), at: row(from: [0, 40], to: [0, 70], count: 6)) }}
  vents = cut(vent_plan, depth: 8)
{O}  frame print_bed = place(wall.bottom, at: [0, 0])
''')
w("upper_shell","Верхний корпус",pr(WH,4,20),f'''  sketch plan on xy(95) {{ outline = rect(244, 226, center: [0, -13], corner: 24) }}
  body = extrude(plan, 129)
  facet = chamfer(edges(body.top, body.sides), 14)
  hollow = shell(open: body.bottom, wall: 3)
  // The window opening runs up the front, over the sloped edge and back along the top.
  sketch window_plan on yz(42) {{ outline = polygon([[-136, 142], [30, 142], [30, 230], [-136, 230]]) }}
  window = cut(window_plan, depth: 94)
  // Four pads carry the steel tongues of the lid switches. Their tops slope, so they print without supports.
{PADS}  frame back_face = place(origin: [0, 100, 0], z: [0, 1, 0], x: [-1, 0, 0])
  shell_screws = hole(back_face, at: [[-70, 99], [70, 99]], d: 3.4, depth: 8)
  frame front_face = place(origin: [0, -126, 0], z: [0, -1, 0], x: [1, 0, 0])
  front_screws = hole(front_face, at: [[-85, 99], [85, 99]], d: 3.4, depth: 8)
{O}  frame print_bed = place(body.top, at: [0, 0])
''')
w("window","Дымчатое окно",'''  material "Orange acrylic" (density: 0.00119 g/mm3)
  color "#6e3a17"
  made by laser then bend
''',f'''  // why: orange laser-safety acrylic is meant to stop 405 nm light, so the cube can be watched
  // rough: the exact grade must state OD 4 or more at 405 nm
  sketch plan on xy(120) {{ outline = rect(237.7, 219.7, center: [0, -13], corner: 20.8) }}
  body = extrude(plan, 100.85)
  facet = chamfer(edges(body.top, body.sides), 12.2)
  hollow = shell(open: body.bottom, wall: 3)
  // It is 6 to 8 mm larger than the opening all round and is glued in from inside with black silicone.
  sketch side_plan on yz {{ outline = rect(174, 100, center: [-49, 186]) }}
  trim_side = cut(side_plan, outside: true)
  sketch strip_plan on xz {{ outline = rect(110, 140, center: [-5, 180]) }}
  trim_strip = cut(strip_plan, outside: true)
{O}''')
# ---------- lower deck holders
def vert_mount(name,title,c,nn,wd,ht,deck,u0,u1,foot,screws,top=False):
    """vertical mirror; plate behind, foot rect in (behind, tangent) coordinates"""
    u=unit(cross(UP,nn)); beh=[-x for x in nn]
    org=add(c,beh,9)
    v0,v1=((deck-c[2]),ht/2+1) if not top else (-ht/2-1,deck-c[2])
    pts=[add(add(c,beh,b),u,t) for b,t in [(foot[0],foot[2]),(foot[1],foot[2]),(foot[1],foot[3]),(foot[0],foot[3])]]
    z0=deck if not top else deck-6
    sc=[add(add(c,beh,b),u,t) for b,t in screws]
    gus=[add(add(c,beh,b),u,t) for b,t in [(7,-3),(foot[1]-1 if foot[1]<20 else 9,-3),(foot[1]-1 if foot[1]<20 else 9,3),(7,3)]]
    face='pad.top' if not top else 'pad.bottom'
    hs=[[s[0],s[1] if not top else -s[1]] for s in sc]
    w(name,title,pr(G,4,40),f'''  // The mirror is glued to this plate, whose face is square to the line between the two beams.
  frame back = {pl(org,nn,u)}
  sketch plate_plan on back {{ outline = rect({n(u1-u0)}, {n(v1-v0)}, center: {n([(u0+u1)/2,(v0+v1)/2])}) }}
  plate = extrude(plate_plan, 6)
  sketch pad_plan on xy({n(z0)}) {{ outline = polygon({n([p[:2] for p in pts])}) }}
  pad = extrude(pad_plan, 6)
  brace = rib([{n(add(org,beh,0.5)[:0]) if False else "[0, 0]"}], on: xy, thickness: 1)
  screw_holes = hole({face}, at: {n(hs)}, d: 4.5)
{O}  frame print_bed = place({'pad.bottom' if not top else 'pad.top'}, at: [0, 0])
'''.replace("  brace = rib([[0, 0]], on: xy, thickness: 1)\n",""))
    return [s[:2] for s in sc],u
s,uM1=vert_mount("mirror_mount_1","Держатель зеркала 1",M1,unit([-1,1,0]),62,46,D1,-31,31,(4,26,-20,20),[(18,-13),(18,13)]); low+=s; nM1=unit([-1,1,0])
nML=unit([1,1,0]); ML=[-28,yl,zl]
s,uML=vert_mount("laser_mirror_mount","Держатель зеркала лазера",ML,nML,36,30,D3b,-18,18,(4,19,-14,12),[(13.5,-9),(13.5,7.5)],True); bot3+=s
nM4=unit([-ca,1+sa,0])
s,uM4=vert_mount("mirror_mount_4","Держатель зеркала 4",M4,nM4,50,46,D3,-25,25,(4,24,-14,17),[(17,-9),(17,11)]); top3+=s
print('M4 screws',s,'u',uM4,'M1',low)
w("chip_mount","Держатель чипа",pr(G,4,40),f'''  sketch pad_plan on xy(14) {{ outline = rect(56, 34, center: [72, 75]) }}
  pad = extrude(pad_plan, 6)
  sketch arm_plan on xy(14) {{ outline = rect(8, 6, center: [48, 83]) + rect(8, 6, center: [96, 83]) }}
  arms = extrude(arm_plan, 74)
  brace_a = rib([[91, 20], [86, 55]], on: yz(48), thickness: 6)
  brace_b = rib([[91, 20], [86, 55]], on: yz(96), thickness: 6)
  screw_holes = hole(pad.top, at: [[57, 66], [87, 66]], d: 4.5)
  frame board_face = place(origin: [72, 80, 56], z: [0, -1, 0], x: [1, 0, 0])
  board_taps = hole(board_face, at: [[-24.5, 28], [24.5, 28], [-24.5, -28], [24.5, -28]], thread: "M3", depth: 6)
{O}  frame print_bed = place(pad.bottom, at: [0, 0])
'''); low+=[[57,66],[87,66]]
w("lens_mount_1","Держатель линзы Ø75",pr(G,4,30),f'''  sketch ring_plan on yz(-23) {{
    outline = circle(d: 84, center: [-40, 56]) + rect(64, 40, center: [-40, 34])
  }}
  ring = extrude(ring_plan, 15)
  sketch pad_plan on xy(14) {{ outline = rect(26, 64, center: [-7, -40]) }}
  pad = extrude(pad_plan, 6)
  frame lens_axis = place(origin: [6.1, -40, 56], z: [1, 0, 0], x: [0, 1, 0])
  light_bore = hole(lens_axis, at: [0, 0], d: 72, depth: 30)
  // The lens drops in from this side and is held by three drops of glue.
  lens_pocket = hole(lens_axis, at: [0, 0], d: 75.4, depth: 26.9)
  screw_holes = hole(xz_dummy, at: [0, 0], d: 1)
{O}  frame print_bed = place(ring.start, at: [0, 0])
'''.replace("  screw_holes = hole(xz_dummy, at: [0, 0], d: 1)\n","  frame pad_face = place(origin: [0, -40, 20], z: [0, 0, 1], x: [1, 0, 0])\n  screw_holes = hole(pad_face, at: [[-1, -25], [-1, 25]], d: 4.5, depth: 7)\n")); low+=[[-1,-65],[-1,-15]]
w("mirror_mount_2","Держатель зеркала 2",pr(G,4,20),f'''  // The mirror lies on this 45-degree slope and sends the light straight up.
  sketch side_plan on xz(40) {{ outline = polygon([[-114.9, 14], [-54, 14], [-54, 23.76], [-111.5, 81.26], [-114.9, 81.26]]) }}
  wedge = extrude(side_plan, 60, both: true)
  sketch pad_plan on xy(14) {{ outline = rect(24, 84, center: [-80, -40]) }}
  pads = extrude(pad_plan, 6)
  frame pad_face = place(origin: [-80, -40, 20], z: [0, 0, 1], x: [1, 0, 0])
  screw_plan_holes = hole(pad_face, at: [[0, -36], [0, 36]], d: 4.5, depth: 7)
{O}  frame print_bed = place(wedge.bottom, at: [0, 0])
'''); low+=[[-80,-76],[-80,-4]]
# meaning bench
sn=add(MC,e,26); fl=add(MC,e,43.5)
st=[[-46,2],[-29,27],[-15,14]]
w("meaning_bench","Столик малого куба",pr(G,4,50),f'''  sketch plan on xy(89) {{ outline = polygon([[-50.5, -30], [-33, -30], [-23, -12], [8, -9.6], [-6.6, 15], [-12.5, 25], [-25, 37], [-50.5, 12]], corner: 3) }}
  table = extrude(plan, 3.25)
  // The 10 mm cube stands between these two rails, turned so that the light meets it at 15.3 degrees.
  // why: the rails touch only its closed sides and two edges, so light enters and leaves freely
  frame cube_seat = place(origin: {n([MC[0],MC[1],92.25])}, z: [0, 0, 1], x: {n([ca,sa,0])})
  sketch rail_plan on cube_seat {{
    outline = polygon([[-5, 5.1], [5.1, 5.1], [5.1, 4.3], [7, 4.3], [7, 7], [-5, 7]]) + polygon([[-5, -5.1], [5.1, -5.1], [5.1, -4.3], [7, -4.3], [7, -7], [-5, -7]])
  }}
  rails = extrude(rail_plan, 5, from: -0.5)
  // A short dark tube holds the small lens and the camera in one line.
  frame tube_start = place(origin: {n(sn)}, z: {n(e)}, x: {n(unit(cross(UP,e)))})
  sketch tube_plan on tube_start {{ outline = circle(d: 17.4) }}
  snout = extrude(tube_plan, 21.5)
  sketch flange_plan on tube_start {{ outline = rect(29, 29) }}
  flange = extrude(flange_plan, 4, from: 17.5)
  frame tube_end = place(origin: {n(add(MC,e,47.5))}, z: {n(e)}, x: {n(unit(cross(UP,e)))})
  light_bore = hole(tube_end, at: [0, 0], d: 13, depth: 24)
  frame tube_mouth = place(origin: {n(sn)}, z: {n([-x for x in e])}, x: {n([-x for x in unit(cross(UP,e))])})
  lens_pocket = hole(tube_mouth, at: [0, 0], d: 14.3, depth: 5.3)
  camera_holes = hole(tube_end, at: [[-11, 11], [11, 11]], d: 2.4, depth: 6)
  flat_bottom = cut(below: xy(89))
  post_holes = hole(table.top, at: {n(st)}, d: 4.5)
{O}  frame print_bed = place(table.bottom, at: [0, 0])
''')
# ---------- hung holders
nd=[0,-cb,sb]; d=[0,cb,-sb]
w("lens_mount_c","Держатель линзы Ø50",pr(G,4,40),f'''  frame lens_axis = place(origin: {n(LC)}, z: {n(d)}, x: [1, 0, 0])
  sketch ring_plan on lens_axis {{ outline = circle(d: 58) }}
  ring = extrude(ring_plan, 10, both: true)
  sketch neck_plan on xy(110) {{ outline = rect(60, 11, center: [72, -31.5]) }}
  neck = extrude(neck_plan, 24)
  sketch pad_plan on xy(128) {{ outline = rect(80, 11, center: [72, -31.5]) }}
  pad = extrude(pad_plan, 6)
  frame lens_out = place(origin: {n(add(LC,d,20))}, z: {n(d)}, x: [1, 0, 0])
  light_bore = hole(lens_out, at: [0, 0], d: 47, depth: 45)
  frame lens_in = place(origin: {n(add(LC,d,30))}, z: {n(d)}, x: [1, 0, 0])
  lens_pocket = hole(lens_in, at: [0, 0], d: 50.4, depth: 32)
  // why: the ring is open at the bottom, so it stays clear of the mirror below
  open_bottom = cut(below: xy(80.4))
  screw_holes = hole(pad.bottom, at: [[38, 32], [106, 32]], d: 4.5)
{O}  frame print_bed = place(pad.top, at: [0, 0])
'''); bot3+=[[38,-32],[106,-32]]
nMI=unit([-1,cb,-sb]); uMI=unit(cross(UP,nMI)); beh=[-x for x in nMI]
fr=add(MI,beh,3)
w("mirror_mount_i","Держатель зеркала 5",pr(G,4,30),f'''  sketch block_plan on xy(98) {{ outline = polygon([[50, -88], [97, -88], [97, -72], [92, -42], [50, -42]]) }}
  block = extrude(block_plan, 36)
  // why: this face is tilted two ways, so the light turns right and dips 24 degrees onto the chip
  frame front_side = {pl(fr,beh,[-x for x in uMI])}
  sketch front_plan on front_side {{ outline = rect(300, 300) }}
  mirror_face = cut(front_plan, depth: 150)
  frame rear_side = {pl(add(fr,beh,12),nMI,uMI)}
  sketch rear_plan on rear_side {{
    outline = rect(300, 300)
  }}
  sketch pad_plan on xy(128) {{ outline = rect(36, 12, center: [80, -82]) }}
  sketch head_plan on xy(128) {{ outline = repeat(circle(d: 8.5), at: [[70, -82], [90, -78]]) }}
  head_room = cut(head_plan, depth: 40)
  screw_holes = hole(block.top, at: [[70, -82], [90, -78]], d: 4.5)
{O}  frame print_bed = place(block.top, at: [0, 0])
'''.replace(f'''  frame rear_side = {pl(add(fr,beh,12),nMI,uMI)}
  sketch rear_plan on rear_side {{
    outline = rect(300, 300)
  }}
  sketch pad_plan on xy(128) {{ outline = rect(36, 12, center: [80, -82]) }}
''',''))
bot3+=[[70,-82],[90,-78]]
w("laser_mount","Держатель лазера",pr(G,5,60),f'''  sketch block_plan on xy(106.4) {{ outline = rect(22, 40, center: [-28, -4]) }}
  block = extrude(block_plan, 27.6)
  sketch pad_plan on xy(128) {{ outline = rect(44, 12, center: [-28, 10]) }}
  pad = extrude(pad_plan, 6)
  frame rear = place(origin: [-28, 16, {n(zl)}], z: [0, 1, 0], x: [-1, 0, 0])
  laser_bore = hole(rear, at: [0, 0], d: 12.2, depth: 31)
  light_bore = hole(rear, at: [0, 0], d: 5, depth: 41)
  frame front = place(origin: [-28, -24, {n(zl)}], z: [0, -1, 0], x: [1, 0, 0])
  lens_pocket = hole(front, at: [0, 0], d: 6.3, depth: 5.2)
  frame side = place(origin: [-17, 0, {n(zl)}], z: [1, 0, 0], x: [0, 1, 0])
  clamp_tap = hole(side, at: [0, 0], thread: "M3", depth: 8)
  screw_holes = hole(pad.bottom, at: [[-46, -10], [-10, -10]], d: 4.5)
{O}  frame print_bed = place(block.top, at: [0, 0])
'''); bot3+=[[-46,10],[-10,10]]
w("shutter_mount","Держатель затвора",pr(G,4,30),f'''  sketch block_plan on yz(-7) {{ outline = rect(42, 40, center: {n([yl,114])}) }}
  block = extrude(block_plan, 19)
  sketch pad_plan on xy(128) {{ outline = rect(29, 58, center: {n([7.5,yl])}) }}
  pad = extrude(pad_plan, 6)
  sketch path_plan on yz(-10) {{ outline = rect(29.4, 29.4, center: {n([yl,zl])}) }}
  light_path = extrude_dummy
  // The light spreads here, so the flange is open in the middle.
  sketch mouth_plan on xy(134) {{ outline = rect(12, 37, center: {n([18,yl])}) }}
  mouth = cut(mouth_plan)
  frame left_side = place(origin: [-7, {n(yl)}, {n(zl)}], z: [-1, 0, 0], x: [0, -1, 0])
  lens_pocket = hole(left_side, at: [0, 0], d: 36.4, depth: 8)
  // The 16-window shutter slides up into this slot from below.
  sketch slot_plan on xz({n(-yl)}) {{ outline = rect(4.4, 45, center: [5, {n(zl+17.4-22.5)}]) }}
  shutter_slot = cut(slot_plan, depth: 34.6, both: true)
  sketch array_plan on yz(12) {{ outline = rect(30.4, 30.4, center: {n([yl,zl])}) }}
  array_pocket = cut(array_plan, depth: 2.2)
  screw_holes = hole(pad.bottom, at: [[14, {n(-(yl-25))}], [14, {n(-(yl+25))}]], d: 4.5)
{O}  frame print_bed = place(pad.top, at: [0, 0])
'''.replace("  light_path = extrude_dummy\n","  light_path = cut(path_plan)\n")); bot3+=[[14,yl-25],[14,yl+25]]
w("splitter_mount","Держатель стекла-делителя",pr(G,4,40),f'''  // Two cheeks hold the thin glass by its edges, clear of the light between them.
  sketch cheek_plan on xz(40) {{ outline = polygon([[-114, 86], [-102, 86], [-54, 134], [-80, 134], [-114, 100]]) }}
  cheeks = extrude(cheek_plan, 70, both: true)
  sketch gap_plan on xz(40) {{ outline = rect(200, 200, center: [-82, 100]) }}
  light_gap = cut(gap_plan, depth: 50, both: true)
'''.replace('''  sketch gap_plan on xz(40) { outline = rect(200, 200, center: [-82, 100]) }
  light_gap = cut(gap_plan, depth: 50, both: true)
''','''  sketch gap_plan on xy(134) { outline = rect(80, 58, center: [-92, -40]) }
  light_gap = cut(gap_plan)
''')+f'''  sketch bar_plan on xy(128) {{ outline = rect(27.5, 88, center: [-64.25, -40]) - rect(40, 58, center: [-73, -40]) }}
  pad = extrude(bar_plan, 6)
  frame glass_plane = {pl(SPL,unit([1,0,-1]),[0,1,0])}
  sketch glass_plan on glass_plane {{ outline = rect(62.4, 90) }}
  glass_slot = cut(glass_plan, depth: 1.4, both: true)
  screw_holes = hole(pad.bottom, at: [[-65, 80], [-65, 0]], d: 4.5)
{O}  frame print_bed = place(pad.top, at: [0, 0])
'''); bot3+=[[-65,-80],[-65,0]]
# ---------- upper deck holders
h=[ca,sa,0]; mw=[sa,-ca,0]
fz=lambda a,b:[M3[0]+a*h[0]+b*mw[0],M3[1]+a*h[1]+b*mw[1]]
sm3=[fz(-2,-40),fz(-2,40)]
w("mirror_mount_3","Держатель зеркала 3",pr(G,4,30),f'''  // The mirror hangs under this slope and turns the rising light toward the cube.
  frame middle = {pl(M3,mw,h)}
  sketch slope_plan on middle {{ outline = polygon([[-26.87, -22.63], [22.63, 26.87], [18.39, 31.11], [-26.87, -14.15]]) }}
  slope = extrude(slope_plan, 64, both: true)
  sketch cheek_plan on middle {{ outline = polygon([[-26.87, -39], [12, -39], [24, 20], [22.63, 26.87], [18.39, 31.11], [-26.87, -14.15]]) }}
  sketch rest_plan on middle {{ outline = rect(200, 200) }}
  cheeks = extrude(cheek_plan, 4, from: 31.5)
  more_cheeks = extrude(cheek_plan, 4, from: -35.5)
  // why: this thin back wall carries the low edge of the slope, so it prints without supports
  sketch back_plan on middle {{ outline = polygon([[-28.7, -39], [-26.87, -39], [-26.87, -14.15], [-28.7, -16]]) }}
  back_wall = extrude(back_plan, 64, both: true)
  frame deck = place(origin: [{n(M3[0])}, {n(M3[1])}, 139], z: [0, 0, 1], x: {n(h)})
  sketch pad_plan on deck {{ outline = rect(20, 13, center: [-2, 40]) + rect(20, 13, center: [-2, -40]) }}
  pads = extrude(pad_plan, 6)
  screw_holes = hole(pads.top, at: {n(sm3)}, d: 4.5)
{O}  frame print_bed = place(pads.bottom, at: [0, 0])
'''.replace("  sketch rest_plan on middle { outline = rect(200, 200) }\n","")); top3+=sm3
cy,cz=CUBE[1],CUBE[2]
balls=[(-39,23,136),(-39,-23,224),(39,0,0)]
def seat(ax): return ax
turns=lambda s:" + ".join(f"move(turn({s}, {a} deg), by: {n([cy+y,cz+z])})" for y,z,a in balls)
mags=[[cy+a,cz+b] for a in(-12,12) for b in(-31.5,31.5)]
w("socket","Стенка с гнездом куба",pr("#c98a2b",5,50)+'  or made by print(process: "SLS"), material "PA12"\n',f'''  sketch plan on yz(34) {{ outline = rect(100, 75, center: {n([cy,176.5])}, corner: [0, 0, 3, 3]) }}
  wall = extrude(plan, 12)
  // Light leaves the cube at 15.3 degrees, so this window is wider toward the front.
  sketch window_plan on yz(34) {{ outline = polygon({n([[cy-32,cz-26.5],[cy+26,cz-26.5],[cy+26,cz+26.5],[cy-32,cz+26.5]])}, corner: 2) }}
  window = cut(window_plan)
  // Three pairs of steel pins catch three balls, so the cube always returns to the same place.
  // why: the pairs are uneven, so the frame goes in only one way
  sketch groove_plan on yz(39.4) {{
    one = rect(12.6, 12.7)
    outline = {turns("one")}
  }}
  grooves = cut(groove_plan, depth: 5.4)
  sketch magnet_plan on yz(37.1) {{ outline = repeat(circle(d: 6.2), at: {n(mags)}) }}
  magnet_pockets = cut(magnet_plan, depth: 3.1)
  // why: the second lens group stands close, so this corner is cut back
  sketch relief_plan on xy(130) {{ outline = polygon([[46.1, -41], [42, -56], [40.4, -69.5], [46.1, -69.5]]) }}
  relief = cut(relief_plan, both: true)
  foot_taps = hole(wall.bottom, at: [[40, 42], [40, -20]], thread: "M4", depth: 8)
{O}  frame print_bed = place(wall.end, at: [0, 0])
''')
w("cube_frame","Съёмная рамка куба",pr("#f2b134",5,50)+'  or made by print(process: "SLS"), material "PA12"\n',f'''  sketch plan on yz(20) {{ outline = rect(95, 72, center: {n([cy,cz])}, corner: 4) }}
  body = extrude(plan, 12)
  // why: light must pass through the holder, so it is a frame and not a solid disc
  sketch window_plan on yz(20) {{ outline = rect(53.4, 52, center: {n([cy-0.3,cz])}, corner: 1) }}
  window = cut(window_plan)
  sketch glass_plan on yz(24) {{ outline = rect(56.4, 56.4, center: {n([cy,cz])}) }}
  glass_pocket = cut(glass_plan, depth: 4)
  // Light leaves toward the front, so the window opens wider behind the glass on that side.
  sketch flare_plan on yz(32) {{ outline = rect(56.5, 52, center: {n([cy-2,cz])}, corner: 1) }}
  flare = cut(flare_plan, depth: 6)
  // The balls are glued into these cups.
  sketch cup_plan on yz(32) {{ outline = repeat(circle(d: 8.1), at: {n([[cy+y,cz+z] for y,z,a in balls])}) }}
  ball_cups = cut(cup_plan, depth: 3)
  sketch magnet_plan on yz(32) {{ outline = repeat(circle(d: 6.2), at: {n(mags)}) }}
  magnet_pockets = cut(magnet_plan, depth: 3.1)
{O}  frame print_bed = place(body.end, at: [0, 0])
''')
ax=[ca,-sa,0]; tn=[sa,ca,0]
w("lens_mount_2","Держатель линзы Ø65",pr(G,4,30),f'''  frame lens_axis = {pl(L2,ax,tn)}
  sketch ring_plan on lens_axis {{ outline = circle(d: 73) + rect(74, 14, center: [-3, -32]) }}
  ring = extrude(ring_plan, 12, both: true)
  // The back lens rests on this lip; the lip leaves out the side where the cube holder is.
  frame lens_back = {pl(add(L2,ax,-14.6),ax,tn)}
  sketch lip_plan on lens_back {{ outline = circle(d: 72.4) & rect(43, 80, center: [0.5, 0]) }}
  lip = extrude(lip_plan, 10)
  frame lens_front = {pl(add(L2,ax,4),ax,tn)}
  sketch front_plan on lens_front {{ outline = circle(d: 72.4) }}
  front_ring = extrude(front_plan, 7)
  sketch pad_plan on xy(139) {{ outline = rect(24, 14, center: [47, -79]) + rect(18, 12, center: [60, -5]) }}
  pads = extrude(pad_plan, 6)
  frame lens_out = {pl(add(L2,ax,20),ax,tn)}
  light_bore = hole(lens_out, at: [0, 0], d: 62.5, depth: 45)
  lens_pocket = hole(lens_out, at: [0, 0], d: 65.4, depth: 32.7)
  screw_holes = hole(pads.top, at: [[41, -79], [56, -5]], d: 4.5)
{O}  frame print_bed = place(pads.bottom, at: [0, 0])
'''); top3+=[[41,-79],[56,-5]]
w("camera_mount","Держатель камеры 1",pr(G,4,40),f'''  sketch plate_plan on xz(-7) {{ outline = rect(31, 55, center: [92.4, 166.5]) }}
  plate = extrude(plate_plan, 5)
  sketch pad_plan on xy(139) {{ outline = rect(31, 38, center: [92.4, 21]) }}
  pad = extrude(pad_plan, 6)
  brace = rib([[6, 160], [28, 144]], on: yz(92.4), thickness: 5)
  frame front = place(origin: [92.4, 2, 178], z: [0, -1, 0], x: [1, 0, 0])
  light_hole = hole(front, at: [0, 0], d: 25, depth: 6)
  camera_holes = hole(front, at: [[-11, 11], [11, 11], [-11, -11], [11, -11]], d: 2.4, depth: 6)
  screw_holes = hole(pad.top, at: [[83, 34], [102, 34]], d: 4.5)
{O}  frame print_bed = place(pad.bottom, at: [0, 0])
'''); top3+=[[83,34],[102,34]]
w("beam_trap","Ловушка света",pr("#17181b",3,20),f'''  // The light that the cube lets straight through ends on these black ribs.
  sketch pad_plan on xy(139) {{ outline = rect(28, 18, center: [62, 22]) }}
  pad = extrude(pad_plan, 6)
  sketch plate_plan on xy(139) {{ outline = rect(3, 22, center: [66, 20]) + repeat(polygon([[-6, -1.4], [0, -0.7], [0, 0.7], [-6, -0.4]]), at: row(from: [65, 12], to: [65, 30], count: 7)) }}
  plate = extrude(plate_plan, 70)
  screw_holes = hole(pad.top, at: [[54, 22], [72, 22]], d: 4.5)
{O}  frame print_bed = place(pad.bottom, at: [0, 0])
'''); top3+=[[54,22],[72,22]]
w("air_trap","Кожух вентилятора",pr(DK,3,20),f'''  // why: the inner wall reaches down to z 20, below every straight line that can be drawn through the slots
  sketch plan on xz(-97) {{ outline = rect(48, 59, center: [0, 49.5]) }}
  box = extrude(plan, 20)
  hollow = shell(open: box.back + box.bottom, wall: 2)
{O}  frame print_bed = place(box.top, at: [0, 0])
''')
# ---------- decks
posts=[[-106,-80],[105,-80],[-106,80],[106,82]]
AL='  material "6061-T6"\n  color "#b9c0c7"\n  made by laser then drill then thread\n'
w("lower_deck","Нижняя плита",AL,f'''  // why: aluminium moves far less than plastic when the box warms up, and the light must stay on its marks
  sketch plan on xy(9) {{
    room = repeat(circle(d: 14), at: {n(BP[:4])})
    air = repeat(slot(from: [-92, 0], to: [-18, 0], width: 4), at: row(from: [0, 60], to: [0, 74], count: 3))
    outline = rect(228, 184, corner: 16) - room - air
  }}
  plate = extrude(plan, 5)
  post_holes = hole(plate.top, at: {n(posts)}, d: 5.4)
  holder_taps = hole(plate.top, at: {n([list(x) for x in low])}, thread: "M4")
  bench_taps = hole(plate.top, at: {n(st)}, thread: "M4")
{O}''')
swt=[[sx*78,yy+k] for yy in(-102,61.5) for sx in(-1,1) for k in(-8.25,8.25)]
w("upper_deck","Верхняя плита",AL,f'''  sketch plan on xy(134) {{
    beam = rect(62, 62, center: [-82, -40])
    wires = slot(from: [-20, 86], to: [40, 86], width: 8)
    outline = rect(224, 205, center: [0, -13.5], corner: 16) - beam - wires
  }}
  plate = extrude(plan, 5)
  post_holes = hole(plate.top, at: {n(posts)}, d: 5.4)
  upper_taps = hole(plate.top, at: {n(top3)}, thread: "M4")
  lower_taps = hole(plate.top, at: {n(bot3)}, thread: "M4")
  socket_holes = hole(plate.top, at: [[40, -42], [40, 20]], d: 4.5)
  // The lid switches and the stand of the chip's control board are screwed here.
  switch_taps = hole(plate.top, at: {n(swt)}, thread: "M4")
  stand_taps = hole(plate.top, at: [[-12, 67], [12, 67]], thread: "M4")
{O}''')
allh=[(x,'t') for x in top3]+[(x,'b') for x in bot3]+[(x,'p') for x in posts]+[([40,-42],'s'),([40,20],'s')]
for i in range(len(allh)):
    for j in range(i):
        dd=math.dist(allh[i][0],allh[j][0])
        if dd<9.5: print('HOLES CLOSE',allh[i],allh[j],round(dd,1))
# ---------- bought
LP='''  param d: length = 50 in 4..80 "Диаметр"
  param f: length = 100 in 4..250 "Фокус"
  param edge: length = 3 in 0.8..6 "Толщина края"
'''
w("lens","Линза",bt("Glass","#cfeaf0","Линза двояковыпуклая Ø{d} мм, фокус {f} мм, просветление 405 нм",0.0025,LP),f'''  let sag = d * d / (8.32 * f)
  sketch half on xz {{ outline = path([0, -edge / 2 - sag], arc([d / 2, -edge / 2], radius: 1.04 * f, way: ccw), line([d / 2, edge / 2]), arc([0, edge / 2 + sag], radius: 1.04 * f, way: ccw)) }}
  glass = revolve(half, axis: y)
{S}''')
sg=lambda R,h: R-math.copysign(math.sqrt(R*R-h*h),R)
def dbl(name,title,des,d,z0,srf):   # srf: (vertex, radius) of the two glasses, z grows toward the cube
    H=d/2; q=[(z-z0,R) for z,R in srf]
    a=lambda i,h: q[i][0]+sg(q[i][1],h)
    ar=lambda i,out: f"arc({n([H,a(i,H)] if out else [0,a(i,0)])}, through: {n([H/2,a(i,H/2)])})"
    w(name,title,bt("Glass","#d5eef5",des,0.0029),f'''  // Radii were fitted by tracing rays at 405 nm: {", ".join(n(R) for z,R in srf)} mm, SF5 glass then BK7 glass.
  sketch flint_half on xz {{ outline = path({n([0,a(0,0)])}, {ar(0,1)}, line({n([H,a(1,H)])}), {ar(1,0)}) }}
  sketch crown_half on xz {{ outline = path({n([0,a(1,0)])}, {ar(1,1)}, line({n([H,a(2,H)])}), {ar(2,0)}) }}
  flint = revolve(flint_half, axis: y)
  crown = revolve(crown_half, axis: y)
  color flint.near({n([H,0,(a(0,H)+a(1,H))/2])}) "#e0b45c"
  color crown.near({n([H,0,(a(1,H)+a(2,H))/2])}) "#7fc4e0"
{S}''')
dbl("doublet_200","Линза 1, склейка","Склейка двух стёкол (ахромат) Ø75 мм, фокус 200 мм, просветление 405 нм, на заказ или готовый ахромат",75,0,[(0,220.32),(5,91.46),(22,-138.65)])
dbl("doublet_100_camera","Линза 2, склейка к камере","Склейка двух стёкол Ø65 мм, к камере, вместе с парной фокус 100 мм, просветление 405 нм",65,0,[(0,-312.37),(3,1564.69),(13.04,-66.99)])
dbl("doublet_100_cube","Линза 2, склейка к кубу","Склейка двух стёкол Ø65 мм, к кубу, вместе с парной фокус 100 мм, просветление 405 нм",65,0,[(13.54,274.28),(16.54,91.19),(27.49,-145.81)])
w("lens_spacer","Кольцо между склейками",pr("#17181b",3,100),f'''  sketch half on xz {{ outline = polygon([[31.25, 5.42], [32.4, 4.78], [32.4, 15.28], [31.25, 15.28]]) }}
  ring = revolve(half, axis: y)
{S}  frame print_bed = place(origin: [0, 0, 15.28], z: [0, 0, -1], x: [1, 0, 0])
''')
w("mirror","Зеркало",bt("Glass","#dfe8ee","Зеркало {wide} × {high} × 3 мм, диэлектрик 405 нм",0.0025,'  param wide: length = 50 in 20..90 "Ширина"\n  param high: length = 40 in 20..90 "Высота"\n'),f'''  sketch plan on xy {{ outline = rect(wide, high) }}
  glass = extrude(plan, 3, down: true)
  color glass.start "#f7fbff"
{S}''')
w("splitter","Стекло-делитель",bt("Glass","#cfeaf0","Стекло тонкое 62 × 76 × 1 мм без покрытия",0.0025),f'''  sketch plan on xy {{ outline = rect(62, 76) }}
  glass = extrude(plan, 1, both: true)
{S}''')
w("chip","Чип-проектор на плате",bt("FR4","#1f6b4a","DLP6500FYE, 1920 × 1080 зеркалец, плата чипа из набора DLPLCR6500EVM",0.0019),f'''  // rough: board and heat sink sizes are typical ones, not from a drawing
  sketch package_plan on xy {{ outline = rect(41, 33) }}
  package = extrude(package_plan, 4, down: true)
  sketch board_plan on xy(-4) {{ outline = rect(56, 64) }}
  board = extrude(board_plan, 2, down: true)
  // why: the mirrors tip along their diagonal, so the chip stands at 45 degrees and all the light stays in one upright plane
  sketch picture_plan on xy {{ outline = rect(14.5, 8.2, turn: 45 deg) }}
  picture = extrude(picture_plan, 0.2)
  sketch sink_plan on xy(-6) {{ outline = rect(38, 40) - repeat(rect(3, 41), at: row(from: [-14, 0], to: [14, 0], count: 5)) }}
  sketch sink_root_plan on xy(-6) {{ outline = rect(38, 40) }}
  sink_root = extrude(sink_root_plan, 4, down: true)
  sink = extrude(sink_plan, 13, down: true)
  board_holes = hole(board.top, at: [[-24.5, 28], [24.5, 28], [-24.5, -28], [24.5, -28]], d: 3.2, depth: 3)
  color picture.end "#9db7ff"
  color package.start "#3a3d44"
{S}''')
w("shutter","Затвор на 16 окон",bt("Glass","#7f93a8","Жидкокристаллический затвор 4 × 4 окна по 7,2 мм, на заказ",0.0025),f'''  // rough: a made-to-order part; sizes are what this light path needs
  sketch plan on xy {{ outline = rect(34, 36, center: [0, -1.2]) }}
  body = extrude(plan, 4, both: true)
  sketch cells on body.end {{ outline = repeat(rect(6.8, 6.8), at: grid(center: [0, 0], count: [4, 4], step: [7.2, 7.2])) }}
  windows = cut(cells, depth: 0.3)
{S}''')
w("lens_array","Сетка из 16 линз",bt("Glass","#cfeaf0","Линзовый растр 4 × 4, шаг 7,2 мм, фокус 54 мм",0.0025),f'''  sketch plan on xy {{ outline = rect(30, 30) }}
  body = extrude(plan, 2)
  sketch cells on body.end {{ outline = repeat(circle(d: 6.8), at: grid(center: [0, 0], count: [4, 4], step: [7.2, 7.2])) }}
  bumps = extrude(cells, 0.3)
{S}''')
w("laser","Лазерный модуль",bt("360 brass","#c9a24a","Лазерный модуль 405 нм, 100 мВт, питание 12 В, ток до 0,3 А, Ø12 × 30 мм, с регулировкой мощности"),f'''  sketch plan on xy {{ outline = circle(d: 12) }}
  body = extrude(plan, 30, down: true)
  exit = hole(body.start, at: [0, 0], d: 4, depth: 3)
  sketch tail_plan on body.end {{ outline = circle(d: 5) }}
  tail = extrude(tail_plan, 6)
{S}''')
w("camera","Камера",bt("6061-T6","#33373d","Монохромная USB3-камера 2/3 дюйма, общий затвор, 240 к/с в окне, 29 × 29 × 35 мм"),f'''  sketch plan on xy {{ outline = rect(29, 29, corner: 1.5) }}
  body = extrude(plan, 35, down: true)
  mouth = hole(body.start, at: [0, 0], d: 23, depth: 18.3)
  sketch sensor_plan on mouth.floor {{ outline = rect(8.4, 7.1) }}
  sensor = extrude(sensor_plan, 0.8)
  taps = hole(body.start, at: [[-11, 11], [11, 11], [-11, -11], [11, -11]], thread: "M2", depth: 4)
  color sensor.end "#6f7fd0"
{S}''')
w("big_cube","Большой нейрокуб",'  material "Resin" (density: 0.0012 g/mm3)\n  color "#8f7be8"\n  made by "grow in the resin machine"\n',f'''  sketch plan on yz(-30) {{ outline = rect(50, 50, center: {n([cy,cz])}) }}
  cube = extrude(plan, 50)
{O}''')
w("small_cube","Куб смысла",'  material "Resin" (density: 0.0012 g/mm3)\n  color "#8f7be8"\n  made by "grow in the resin machine"\n',f'''  sketch plan on xy {{ outline = rect(10, 10) }}
  cube = extrude(plan, 10, both: true)
{S}''')
w("cube_glass","Стекло под куб",bt("Glass","#cfeaf0","Стекло 56 × 56 × 4 мм",0.0025),f'''  sketch plan on yz(20) {{ outline = rect(56, 56, center: {n([cy,cz])}, corner: 1) }}
  glass = extrude(plan, 4)
{O}''')
for nm in("steel_ball","pin","cap_screw"): open(f"{P}/{nm}.part.txt","w",encoding="utf8",newline="\n").write(open(f"cad-215d/project/{nm}.part.txt",encoding="utf8").read())
w("button_screw","Винт с полукруглой головкой",bt("304 stainless","#a9afb6","Винт ISO 7380 M{d} × {length}",None,'  param d: length = 5 in 2..6 "Резьба"\n  param length: length = 16 in 4..40 "Длина"\n'),f'''  sketch head_plan on xy {{ outline = circle(d: d * 1.9) - ngon(6, across: d * 0.6) }}
  head_ring = extrude(head_plan, d * 0.55)
  sketch core_plan on xy {{ outline = circle(d: d * 1.9) }}
  core = extrude(core_plan, d * 0.25)
  sketch rod_plan on xy {{ outline = circle(d: d) }}
  rod = extrude(rod_plan, length, down: true)
{S}''')
w("deck_post","Стойка плит",bt("360 brass","#c8a45a","Стойка шестигранная М5 × 120 мм, резьба с двух концов"),f'''  sketch plan on xy {{ outline = ngon(6, across: 10) }}
  post = extrude(plan, 120)
  low_tap = hole(post.bottom, at: [0, 0], thread: "M5", depth: 15)
  high_tap = hole(post.top, at: [0, 0], thread: "M5", depth: 15)
{S}''')
w("bench_post","Стойка столика",bt("360 brass","#c8a45a","Стойка шестигранная М4 × 75 мм, снизу шпилька М4 × 5, сверху резьба"),f'''  sketch plan on xy {{ outline = ngon(6, across: 7) }}
  post = extrude(plan, 75)
  sketch stud_plan on xy {{ outline = circle(d: 4) }}
  stud = extrude(stud_plan, 4.8, down: true)
  high_tap = hole(post.top, at: [0, 0], thread: "M4", depth: 12)
{S}''')
w("magnet","Магнит",bt("NdFeB","#d5d9dd","Магнит N52 Ø6 × 3 мм",0.0075),f'''  sketch plan on xy {{ outline = circle(d: 6) }}
  magnet = extrude(plan, 3)
{S}''')
w("lid_switch","Датчик крышки с язычком",bt("ABS","#c8332b","Концевик с язычком и принудительным размыканием, 2 НЗ, 75 × 25 × 29 мм, контакт размыкается при выходе язычка на 4 мм (как 440K-E33080)"),f'''  // Sizes are from the maker's catalogue page: slot 6.5 mm from the head end, two M4 holes 36 mm from it.
  sketch plan on xy {{ outline = rect(75, 25, center: [31, 0], corner: 1.5) }}
  body = extrude(plan, 29)
  frame lid_side = place(origin: [0, 0, 29], z: [0, 0, 1], x: [1, 0, 0])
  sketch slot_plan on lid_side {{ outline = rect(4, 13) }}
  tongue_slot = cut(slot_plan, depth: 16.5)
  screw_holes = hole(lid_side, at: [[29.5, -8.25], [29.5, 8.25]], d: 4.3)
  frame tail = place(origin: [68.4, 0, 12.5], z: [1, 0, 0], x: [0, 1, 0])
  sketch gland_plan on tail {{ outline = circle(d: 18) }}
  gland = extrude(gland_plan, 18)
  color gland "#22252a"
{S}''')
w("lid_tongue","Язычок датчика",bt("304 stainless","#c9ced3","Плоский язычок из комплекта датчика"),f'''  // rough: the plate's outline and hole spacing differ by maker; measure before printing the upper shell
  sketch plan on yz(-1.5) {{ outline = rect(22, 16, center: [0, 11]) + rect(12, 20, center: [0, -5.4]) }}
  tongue = extrude(plan, 3)
  frame side = place(origin: [1.5, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  screw_holes = hole(side, at: [[-7, 13], [7, 13]], d: 4.3)
{S}''')
w("fuse_block","Колодка предохранителей",bt("ABS","#2b2d32","Колодка на 4 плавких предохранителя, 60 × 21 × 22 мм"),f'''  sketch plan on xy {{ outline = rect(60, 21, corner: 2) }}
  body = extrude(plan, 14)
  sketch fuse_plan on body.end {{ outline = repeat(rect(9, 15), at: row(from: [-21, 0], to: [21, 0], count: 4)) }}
  fuses = extrude(fuse_plan, 8)
  color fuses "#d8a13a"
{S}''')
w("reset_button","Кнопка сброса защиты",bt("ABS","#2f6fd0","Кнопка 12 мм без фиксации, НО, синяя"),f'''  sketch flange_plan on xy {{ outline = circle(d: 14.5) }}
  flange = extrude(flange_plan, 2)
  sketch cap_plan on flange.end {{ outline = circle(d: 9) }}
  cap = extrude(cap_plan, 2)
  sketch body_plan on xy {{ outline = circle(d: 12) }}
  body = extrude(body_plan, 16, down: true)
{S}''')
w("board_stand","Стойка платы чипа",pr(G,4,25),f'''  sketch foot_plan on xy(139) {{ outline = rect(38, 18, center: [0, 70]) }}
  foot = extrude(foot_plan, 6)
  sketch plate_plan on xz(-76) {{ outline = rect(140, 58, center: [0, 171]) + rect(38, 10, center: [0, 144]) }}
  plate = extrude(plate_plan, 3, down: true)
  brace_a = rib([[63, 144], [77, 172]], on: yz(-17.5), thickness: 3)
  brace_b = rib([[63, 144], [77, 172]], on: yz(17.5), thickness: 3)
  screw_holes = hole(foot.top, at: [[-12, 67], [12, 67]], d: 4.5)
{O}  frame print_bed = place(foot.bottom, at: [0, 0])
''')

w("foot","Резиновая ножка",bt("Rubber","#1c1d20","Резиновая ножка Ø18 × 4 мм с клеем",0.0012),f'''  sketch plan on xy {{ outline = circle(d: 18) }}
  foot = extrude(plan, 4)
{S}''')
w("display","Экран",bt("Glass","#101216","Сенсорный экран 6,86 дюйма 1280 × 480, HDMI, модуль 172 × 66 × 8 мм",0.002),f'''  // rough: module outline varies by maker; the opening leaves 4 mm to lap over it
  sketch plan on xy {{ outline = rect(172, 66, corner: 1) }}
  module = extrude(plan, 8, down: true)
  sketch words on module.start {{ line_one = text("Спроси меня", height: 11, font: mono, at: [0, 6], align: center)
    line_two = stroke([[-46, -14], [46, -14]], width: 1.6) }}
  picture = extrude(words, 0.15)
  color picture "#8fd6e8"
{S}''')
w("start_button","Кнопка с кольцом",bt("304 stainless","#c9ced3","Кнопка 16 мм с кольцевой подсветкой, без фиксации"),f'''  sketch flange_plan on xy {{ outline = circle(d: 19) }}
  flange = extrude(flange_plan, 2)
  sketch ring_plan on flange.end {{ outline = circle(d: 15) - circle(d: 12) }}
  light_ring = extrude(ring_plan, 0.4)
  sketch body_plan on xy {{ outline = circle(d: 16) }}
  body = extrude(body_plan, 27, down: true)
  color light_ring "#7fd4ff"
{S}''')
w("key_switch","Выключатель с ключом",bt("304 stainless","#b4bac0","Выключатель с ключом 16 мм, ключ вынимается в положении «выкл»"),f'''  sketch flange_plan on xy {{ outline = circle(d: 19) }}
  flange = extrude(flange_plan, 3)
  sketch body_plan on xy {{ outline = circle(d: 16) }}
  body = extrude(body_plan, 30, down: true)
  sketch slit_plan on flange.end {{ outline = rect(2, 8) }}
  slit = cut(slit_plan, depth: 2)
{S}''')
w("power_socket","Гнездо питания",bt("ABS","#22252a","Гнездо питания 5,5 × 2,1 мм на панель, 12 В, М12"),f'''  sketch flange_plan on xy {{ outline = circle(d: 15) }}
  flange = extrude(flange_plan, 2)
  sketch body_plan on xy {{ outline = circle(d: 12) }}
  body = extrude(body_plan, 18, down: true)
  opening = hole(flange.end, at: [0, 0], d: 6, depth: 12)
{S}''')
w("fan","Вентилятор",bt("ABS","#22252a","Вентилятор 40 × 40 × 10 мм, 12 В, тихий"),f'''  sketch plan on xy {{ outline = rect(40, 40, corner: 3) - circle(d: 37) + circle(d: 15) + rect(40, 3) + rect(3, 40) }}
  body = extrude(plan, 10)
{S}''')
def board(name,title,des,W_,H_,color,extra,legs):
    w(name,title,bt("FR4",color,des,0.0019),f'''  sketch plan on xy(6) {{ outline = rect({W_}, {H_}, corner: 3) }}
  board = extrude(plan, 1.6)
  sketch leg_plan on xy {{ outline = repeat(circle(d: 6), at: {n(legs)}) }}
  legs = extrude(leg_plan, 6)
{extra}{S}''')
board("raspberry_pi","Raspberry Pi 5","Raspberry Pi 5, 8 ГБ, с активным кулером",85,56,"#2f7d4f",'''  sketch usb_plan on xy(7.6) { outline = rect(17, 13, center: [34, -18]) + rect(17, 13, center: [34, 0]) + rect(21, 16, center: [32, 19]) }
  ports = extrude(usb_plan, 14)
  sketch cooler_plan on xy(7.6) { outline = rect(42, 50, center: [-6, 0]) }
  cooler = extrude(cooler_plan, 13)
  color cooler "#c5cad0"
  color ports "#aab0b6"
''',[[-39,-24.5],[-39,24.5],[19,-24.5],[19,24.5]])
board("safety_board","Плата защиты лазера","ESP32 DevKit 55 × 28 мм и реле лазера 12 В с самоблокировкой, две группы контактов",55,28,"#25324a",'''  sketch chip_plan on xy(7.6) { outline = rect(18, 25, center: [-14, 0]) }
  radio = extrude(chip_plan, 3)
  sketch relay_plan on xy(7.6) { outline = rect(15, 19, center: [15, 0]) }
  relay = extrude(relay_plan, 15)
  color relay "#3f77c9"
  color radio "#b9bec4"
''',[[-24,-10.5],[-24,10.5],[24,-10.5],[24,10.5]])
board("chip_driver","Плата управления чипом","Плата DLPC900 из набора DLPLCR6500EVM",136,54,"#1f6b4a",'''  // rough: the real board may be larger; the free place behind the cube is 200 x 58 mm
  sketch chip_plan on xy(7.6) { outline = rect(27, 27, center: [-30, 0]) + rect(12, 12, center: [10, 10]) + rect(40, 7, center: [38, -18]) }
  chips = extrude(chip_plan, 3)
  color chips "#2a2d33"
''',[[-63,-22],[-63,22],[63,-22],[63,22]])
w("label","Табличка о лазере",bt("PET","#ffd21f","Наклейка «Лазер 405 нм» 70 × 20 мм",0.0014),f'''  sketch plan on xy {{ outline = rect(70, 20, corner: 2) }}
  sheet = extrude(plan, 0.4)
  sketch words on sheet.end {{ a = text("ЛАЗЕР 405 нм", height: 4.6, font: mono, at: [0, 2.5], align: center)
    b = text("не открывать под током", height: 2.6, font: mono, at: [0, -5.5], align: center) }}
  print_ink = extrude(words, 0.1)
  color print_ink "#17181b"
{S}''')
def sign(name,W_,tx,sx):
    T=[(k,s,14-5.6*i-1.8) for i,(k,s) in enumerate(zip("abcdef",["Внутри лазер","класса 3B,","405 нм, 100 мВт.","При открытии","опасное излучение,","не смотреть на луч"]))]
    tl="\n".join(f'    {a} = text("{s}", height: 3.6, font: mono, at: [{n(tx)}, {n(y)}], align: left)' for a,s,y in T)
    P=lambda q: n([[sx+x*.77,y*.77] for x,y in q]); c=n([sx,-2.8])
    w(name,"Знак «лазер»",bt("PET","#ffd21f",f"Наклейка с лазерным треугольником, {W_} × 36 мм, текст из модели",0.0014),f'''  sketch plan on xy {{ outline = rect({W_}, 36, corner: 2) }}
  sheet = extrude(plan, 0.4)
  sketch words on sheet.end {{
{tl}
  }}
  sketch sign on sheet.end {{
    frame_line = polygon({P([[-13,-11],[13,-11],[0,11.5]])}) - polygon({P([[-10.2,-9.4],[10.2,-9.4],[0,8.3]])})
    outline = frame_line + circle(d: 2.8, center: {c}) + rect(5.6, 0.7, center: {n([sx+2.8,-2.8])}) + rect(0.6, 7, center: {c}) + rect(7, 0.6, center: {c}, turn: 45 deg) + rect(7, 0.6, center: {c}, turn: 135 deg)
  }}
  words_ink = extrude(words, 0.1)
  sign_ink = extrude(sign, 0.1)
  color words_ink.end "#17181b"
  color sign_ink.end "#17181b"
{S}''')
sign("laser_sign",80,-38,28)


# ---------- assembly
use=[];jn=[];fit=[]
ID=pl([0,0,0],[0,0,1],[1,0,0])
def U(name,file=None,copies=1,**k):
    a="".join(f", {a}: {n(b)}" for a,b in k.items())
    use.append(f'  use {name} = part("{file or name}.part"{a}{f", copies: {copies}" if copies>1 else ""})')
def F(name,parent="lower_deck"): jn.append(f'  joint {name}_j = fixed({parent}.o, {name}.o, same_way: true)')
def Q(name,places,parent="lower_deck"):
    if len(places)==1: jn.append(f'  joint {name}_j = fixed({parent}.o, {name}.seat, same_way: true, offset_a: {pl(*places[0])})')
    else:
        for i,p in enumerate(places): jn.append(f'  joint {name}_{i} = fixed({parent}.o, {name}[{i}].seat, same_way: true, offset_a: {pl(*p)})')
X=[1,0,0];Y=[0,1,0];Z=[0,0,1];mX=[-1,0,0];mY=[0,-1,0];mZ=[0,0,-1]
U("lower_deck"); 
for x,p in [("base","lower_deck"),("lower_shell","base"),("upper_shell","lower_shell"),("window","upper_shell")]: U(x);F(x,p)
U("posts","deck_post",4);Q("posts",[([*p,D1],Z,X) for p in posts])
U("upper_deck");F("upper_deck")
def onlow(x): U(x);F(x)
def onup(x): U(x);F(x,"upper_deck")
for x in["chip_mount","mirror_mount_1","lens_mount_1","mirror_mount_2","meaning_bench"]: onlow(x)
for x in["mirror_mount_3","socket","lens_mount_2","mirror_mount_4","camera_mount","beam_trap","laser_mount","laser_mirror_mount","shutter_mount","mirror_mount_i","lens_mount_c","splitter_mount"]: onup(x)
U("air_trap");F("air_trap","lower_shell")
U("chip");Q("chip",[(CHIP,mY,X)],"chip_mount")
def mir(name,c,nn,wd,ht,par,u=None): U(name,"mirror",wide=wd,high=ht);Q(name,[(c,nn,u or unit(cross(UP,nn)))],par)
mir("mirror_1",M1,nM1,62,46,"mirror_mount_1")
mir("mirror_2",M2,unit([1,0,1]),60,80,"mirror_mount_2",[0,-1,0])
n3=unit([ca,sa,-1]); mir("mirror_3",M3,n3,62,70,"mirror_mount_3",[sa,-ca,0])
mir("mirror_4",M4,nM4,50,46,"mirror_mount_4")
mir("mirror_5",MI,nMI,46,36,"mirror_mount_i")
mir("laser_mirror",ML,nML,36,30,"laser_mirror_mount")
def lens(name,c,z,dd,f,ed,par): U(name,"lens",d=dd,f=f,edge=ed);Q(name,[(c,z,[0,0,1] if abs(z[2])<.1 else [1,0,0])],par)
U("lens_1","doublet_200");Q("lens_1",[([-3.5,-40,56],mX,Z)],"lens_mount_1")
bax=[-x for x in ax]
for nm,fl in(("lens_2","doublet_100_camera"),("lens_spacer","lens_spacer"),("lens_2b","doublet_100_cube")): U(nm,fl);Q(nm,[(add(L2,ax,11.5),bax,Z)],"lens_mount_2")
lens("lens_c",LC,d,50,120,3,"lens_mount_c"); lens("laser_lens_big",[-2,yl,zl],X,36,60,2,"shutter_mount")
lens("laser_lens_small",[-28,-19.6,zl],mY,6,6,1,"laser_mount"); lens("small_lens",add(MC,e,30),e,14,35,2,"meaning_bench")
U("shutter");Q("shutter",[([5,yl,zl],X,[0,1,0])],"shutter_mount")
U("lens_array");Q("lens_array",[([9.8,yl,zl],X,[0,1,0])],"shutter_mount")
U("laser");Q("laser",[([-28,-15,zl],mY,X)],"laser_mount")
U("splitter");Q("splitter",[(SPL,unit([1,0,-1]),Y)],"splitter_mount")
U("camera_1","camera");Q("camera_1",[(CAM,mY,X)],"camera_mount")
U("camera_2","camera");Q("camera_2",[(add(MC,e,47.5),[-x for x in e],[-x for x in unit(cross(UP,e))])],"meaning_bench")
U("cube_frame");F("cube_frame","socket")
U("cube_glass");F("cube_glass","cube_frame");U("big_cube");F("big_cube","cube_glass")
U("balls","steel_ball",3);Q("balls",[([33,cy+y,cz+z],X,Y) for y,z,a in balls],"cube_frame")
pp=[]
for y,z,a in balls:
    r=[0,math.cos(math.radians(a)),math.sin(math.radians(a))]; t=[0,-r[2],r[1]]
    for s in(-4.25,4.25): pp.append((add([37.3,cy+y,cz+z],t,s),X,r))
U("pins","pin",6);Q("pins",pp,"socket")
U("frame_magnets","magnet",4);Q("frame_magnets",[([28.95,*m],X,Y) for m in mags],"cube_frame")
U("socket_magnets","magnet",4);Q("socket_magnets",[([34.05,*m],X,Y) for m in mags],"socket")
U("small_cube");Q("small_cube",[(MC,Z,[ca,sa,0])],"meaning_bench")
U("raspberry_pi");Q("raspberry_pi",[([-68,49,D1],Z,Y)])
U("safety_board");Q("safety_board",[([8,50,D1],Z,X)])
U("chip_driver");Q("chip_driver",[([0,79,171],Y,X)],"board_stand")
U("display");Q("display",[([-9,-123,53],mY,X)],"lower_shell")
U("start_button");Q("start_button",[([88,-126,54],mY,X)],"lower_shell")
U("key_switch");Q("key_switch",[([-90,100,70],Y,mX)],"lower_shell")
U("power_socket");Q("power_socket",[([-62,100,70],Y,mX)],"lower_shell")
U("fan");Q("fan",[([0,86,55],Y,mX)],"air_trap")
U("label");Q("label",[([0,100,125],Y,mX)],"upper_shell")
U("feet","foot",4);Q("feet",[([sx*90,(68 if sy>0 else -94),0],Z,X) for sx in(-1,1) for sy in(-1,1)],"base")
U("tongues","lid_tongue",4);Q("tongues",[([sx*107.5,yy,169],Z,X) for yy in(-102,61.5) for sx in(-1,1)],"upper_shell")
U("front_sign","laser_sign");Q("front_sign",[([-5,-126,119],mY,X)],"upper_shell")
U("lid_switches","lid_switch",4);Q("lid_switches",[([sx*107.5,yy,D3],Z,[-sx,0,0]) for yy in(-102,61.5) for sx in(-1,1)],"upper_deck")
U("inner_sign","laser_sign");Q("inner_sign",[([-7,-71,D3],Z,X)],"upper_deck")
U("board_stand");F("board_stand","upper_deck")
U("fuse_block");Q("fuse_block",[([-20,-103.5,9],Z,X)],"base")
U("reset_button");Q("reset_button",[([-36,100,70],Y,mX)],"lower_shell")
U("bench_posts","bench_post",3);Q("bench_posts",[([*p,D1],Z,X) for p in st])
def SC(name,file,dd,L,pl_,par,into):
    U(name,file,len(pl_),d=dd,length=L);Q(name,pl_,par); fit.append(f'  fit {name}_threads = threaded({name}, {into})')
SC("lower_screws","cap_screw",4,10,[([*p,D1+6],Z,X) for p in low],"lower_deck","lower_deck")
SC("upper_screws","cap_screw",4,10,[([*p,D3+6],Z,X) for p in top3],"upper_deck","upper_deck")
SC("hanging_screws","cap_screw",4,10,[([*p,D3b-6],mZ,X) for p in bot3],"upper_deck","upper_deck")
SC("socket_screws","cap_screw",4,12,[([40,-42,D3b],mZ,X),([40,20,D3b],mZ,X)],"upper_deck","socket")
SC("chip_screws","cap_screw",3,8,[([72+a,78,56+b],mY,X) for a in(-24.5,24.5) for b in(-28,28)],"chip_mount","chip_mount")
SC("base_screws","button_screw",5,16,[([*p,4],mZ,X) for p in posts],"base","posts")
SC("deck_screws","button_screw",5,12,[([*p,D3],Z,X) for p in posts],"upper_deck","posts")
SC("bench_screws","button_screw",4,10,[([*p,92.25],Z,X) for p in st],"meaning_bench","bench_posts")
fit.append("  fit bench_studs = threaded(bench_posts, lower_deck)")
SC("shell_screws","button_screw",3,20,[([*p,4],mZ,X) for p in BP],"base","lower_shell")
SC("lid_screws","button_screw",3,10,[([x,100,99],Y,X) for x in(-70,70)]+[([x,-126,99],mY,X) for x in(-85,85)],"upper_shell","lower_shell")
SC("switch_screws","cap_screw",4,35,[([*p,D3+29],Z,X) for p in swt],"upper_deck","upper_deck")
SC("stand_screws","cap_screw",4,10,[([x,67,D3+6],Z,X) for x in(-12,12)],"upper_deck","upper_deck")
SC("tongue_screws","button_screw",4,10,[([sx*106,yy+k,182],[-sx,0,0],Y) for yy in(-102,61.5) for sx in(-1,1) for k in(-7,7)],"upper_shell","upper_shell")
u2=unit(cross(UP,e))
SC("camera_screws_1","cap_screw",2,8,[([92.4+a,2,178+b],mY,X) for a in(-11,11) for b in(-11,11)],"camera_mount","camera_1")
SC("camera_screws_2","cap_screw",2,8,[(add(add(add(MC,e,43.5),u2,a),UP,11),[-x for x in e],u2) for a in(-11,11)],"meaning_bench","camera_2")
open(f"{P}/main.asm.txt","w",encoding="utf8",newline="\n").write('partdown 2\nassembly "Сигорий: вопрос и ответ" {\n  // why: this first version is meant for a cube of up to about 1 billion weights; the chip, the lens angles and the camera match the grower without a shrinking lens\n'+"\n".join(use)+"\n\n"+"\n".join(jn)+"\n\n"+"\n".join(fit)+"\n}\n")
