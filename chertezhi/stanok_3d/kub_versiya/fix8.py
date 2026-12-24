# Колесо убрано: один неподвижный куб, веса входят спереди, слово сбоку через зеркало и матовое стекло
import re
src=open('fix7.py',encoding='utf8').read().split('# --- laser clamp')[0]; exec(src)
GONE='b1_stand b1_split m3_stand m3_mount m3_mirror m4_stand m4_mount m4_mirror obj2_stand obj2_glass portal_stand mask_stand comb_stand combiner dump_stand rail_a rail_b lift_motor carriage nut block_a block_b wheel_motor wheel plates plate_masks word_cube outer_clips inner_clips lift turn'.split()
a=rd('main.asm'); out=[]
for l in a.split('\n'):
    s=l.strip()
    if any(re.match(r'(use %s =|joint %s(_j)? =|frame (at_)?%s(_at)? =)'%(n,n,n),s) for n in GONE): continue
    if s.startswith('// Lifting the wheel') or s.startswith('// Turning the wheel'): continue
    out.append(l)
a='\n'.join(out)
def r(o,n):
    global a
    assert a.count(o)==1,(a.count(o),o); a=a.replace(o,n)
r('frame at_l1_stand = place(origin: [74, 0, 0]','frame at_l1_stand = place(origin: [90, 12.5, 0]')
i=a.index('  frame at_cam_stand'); j=a.index('\n',i); a=a[:i]+'  frame at_cam_stand = place(origin: [220, 12.5, 0], z: [0, 0, 1], x: [1, 0, 0])'+a[j:]
for f in 'splitter splitter_stand combiner combiner_stand mask portal rail block lift_motor carriage nut wheel_motor wheel plate plate_mask word_cube clip beam_dump'.split(): os.remove(os.path.join(P,f+'.part.txt'))
PRN='material "PETG"\n    color "#4b535e"\n    made by print(walls: 4, infill: 40)\n    or made by print(process: "SLS"), material "PA12"\n    or made by machine, material "6061-T6"'
BASE='frame base = place(origin: [0, 0, 0], z: [0, 0, 1])'
part('cube','Куб-память 5 см','''material "PMMA" (density: 0.00119 g/mm3)
    color "#f2a51e"
    made by cast then grind
    or made by saw then grind
    param side: length = 50 in 40..50 "Сторона куба"
    // All weights live in this one block. It never moves.
    sketch plan on xy { block = rect(side, side) }
    block = extrude(plan, side)
    '''+SEAT)
part('diffuser','Матовое стекло','''material "Glass" (density: 0.00251 g/mm3)
    color "#e6eef0"
    bought
    designation "Матовое стекло 50 × 50 × 2 мм, рассеяние около 30°"
    // Glued to the cube: it spreads every word over the whole block.
    sketch plan on xy { pane = rect(50, 2) }
    pane = extrude(plan, 50)
    '''+SEAT)
part('cube_stand','Подставка куба',PRN+'''
    // The four sides of the cube stay open for the light.
    sketch foot_plan on xy {
      foot = rect(100, 63, center: [0, 4.5], corner: 6)
      s0 = slot(from: [-42, 2], to: [-42, 8], width: 6.6)
      s1 = slot(from: [42, 2], to: [42, 8], width: 6.6)
      outline = foot - s0 - s1
    }
    foot = extrude(foot_plan, 8)
    sketch column_plan on xy { column = rect(50, 52, center: [0, -1]) }
    column = extrude(column_plan, 40)
    // Two posts behind the cube carry the clamp plate.
    sketch post_plan on xy { posts = rect(11, 10, center: [-32, 31]) + rect(11, 10, center: [32, 31]) }
    posts = extrude(post_plan, 90)
    frame post_top = place(origin: [0, 31, 90], z: [0, 0, 1], x: [1, 0, 0])
    clamp_taps = hole(post_top, at: [[-32, 0], [32, 0]], thread: "M4", depth: 14)
    '''+BASE+'''
    frame cube_seat = place(origin: [0, 0, 40], z: [0, 0, 1])
    frame glass_seat = place(origin: [0, -26, 40], z: [0, 0, 1])
    frame clamp_seat = place(origin: [0, 0, 90], z: [0, 0, 1])
    frame clamp_screws = spin(place(origin: [32, 0, 96], z: [0, 0, 1], x: [1, 0, 0]), count: 2, about: z)''')
part('cube_clamp','Прижим куба','''material "6061-T6"
    color "#b9bec5"
    made by saw then drill
    or made by machine
    // Presses the cube down through a thin rubber pad.
    sketch plan on xy { plate = rect(75, 61, center: [0, 5.5], corner: 3) }
    plate = extrude(plan, 6)
    screw_holes = hole(plate.top, at: [[-32, 31], [32, 31]], d: 4.5)
    '''+SEAT)
part('word_mirror','Зеркало слова','''material "Glass" (density: 0.00251 g/mm3)
    color "#cfe3ee"
    bought
    designation "Зеркало плоское 34 × 40 × 4 мм, напыление спереди, для 532 нм"
    // The face toward the cube is the mirror.
    sketch plan on xy { pane = polygon([[-12.02, -12.02], [12.02, 12.02], [14.85, 9.19], [-9.19, -14.85]]) }
    pane = extrude(plan, 40)
    '''+SEAT)
part('word_mirror_stand','Стойка зеркала слова',PRN+'''
    // Turns the word half of the light into the side of the cube.
    sketch foot_plan on xy {
      foot = rect(64, 40, center: [4, -44], corner: 6)
      s0 = slot(from: [-19, -51], to: [-19, -45], width: 6.6)
      s1 = slot(from: [27, -51], to: [27, -45], width: 6.6)
      outline = foot - s0 - s1
    }
    foot = extrude(foot_plan, 8)
    sketch column_plan on xy { column = polygon([[-9.19, -14.85], [14.85, 9.19], [18, 9.19], [18, -36], [-9.19, -36]]) }
    column = extrude(column_plan, 86)
    // A small shelf under the glass.
    sketch shelf_plan on xy(40) { shelf = polygon([[-12.02, -12.02], [12.02, 12.02], [14.85, 9.19], [-9.19, -14.85]]) }
    shelf = extrude(shelf_plan, 5)
    '''+BASE+'''
    frame glass_seat = place(origin: [0, 0, 45], z: [0, 0, 1])''')
part('light_trap','Ловушка света',PRN+'''
    param beam: length = 65 in 60..80 "Высота луча"
    sketch foot_plan on xy {
      foot = rect(94, 24, corner: 6)
      s0 = slot(from: [-40, -2], to: [-40, 2], width: 6.6)
      s1 = slot(from: [40, -2], to: [40, 2], width: 6.6)
      outline = foot - s0 - s1
    }
    foot = extrude(foot_plan, 8)
    sketch body_plan on xy { body = rect(64, 24, corner: 3) }
    body = extrude(body_plan, beam + 38)
    // A deep pocket swallows the light that the cube did not turn.
    sketch mouth_side on body.front { mouth = rect(58, 70, center: [0, beam]) }
    mouth = cut(mouth_side, depth: 21)
    '''+BASE)
N=['  // One still cube: weights enter at its front, the word at its side.']
def use(n,f,a_,b='seat',c=0): N.append('  use %s = part("%s.part"%s)'%(n,f,', copies: %d'%c if c else '')); N.append('  joint %s_j = fixed(%s, %s.%s, same_way: true)'%(n,a_,n,b))
def wf(n,o): N.append('  frame %s = place(origin: %s, z: [0, 0, 1], x: [1, 0, 0])'%(n,o))
wf('at_cube','[0, 26, 0]');use('cube_stand','cube_stand','at_cube','base')
use('cube','cube','cube_stand.cube_seat');use('diffuser','diffuser','cube_stand.glass_seat');use('cube_clamp','cube_clamp','cube_stand.clamp_seat')
wf('clamp_at_l','[-32, 57, 96]');wf('clamp_at_r','[32, 57, 96]')
for s in 'lr': use('clamp_screw_'+s,'screw_m4','clamp_at_'+s);N.append('  fit clamp_t_%s = threaded(clamp_screw_%s, cube_stand)'%(s,s))
wf('at_wm','[-1, -13.5, 0]');use('word_stand','word_mirror_stand','at_wm','base');use('word_mirror','word_mirror','word_stand.glass_seat')
wf('at_trap','[0, 78, 0]');use('trap','light_trap','at_trap','base')
k='  use laser = part("laser.part")'; r(k,'\n'.join(N)+'\n'+k)
# base taps
b=rd('base.part'); m=re.search(r'let spots = (\[\[.*?\]\])',b); sp=eval(m.group(1))
order=[('m1',3),('m2',3),('b1',2),('m3',3),('m4',3),('obj1',2),('obj2',2),('col',2),('l1',2),('screen',4),('portal',4),('mask',2),('comb',2),('cam',4),('las',3),('sh',2),('dump',2),('tray',2)]
new=[];k=0
for n,c in order:
    s=sp[k:k+c];k+=c
    if n in('b1','m3','m4','obj2','portal','mask','comb','dump'): continue
    if n=='l1': s=[[90,-37.5],[90,62.5]]
    if n=='cam': s=[[250,-21.5],[250,46.5],[292,-21.5],[292,46.5]]
    new+=s
assert k==len(sp)
new+=[[-42,31],[42,31],[-20,-61.5],[26,-61.5],[-40,78],[40,78]]
w('base.part',b.replace(m.group(1),str(new)))
r('part("screw_m6.part", copies: 47)','part("screw_m6.part", copies: %d)'%len(new)); print(len(new),'screws')
w('main.asm',a)
s=rd('cube_stand.part').split('\n'); w('cube_stand.part','\n'.join(l for l in s if 'frame clamp_screws' not in l))
ed('drive_board.part',('"Плата моторов и затвора"','"Плата затвора"'),('Плата ESP32 с двумя драйверами TMC2209','Плата ESP32 с силовым ключом 5 В для затвора'))
ed('fuse_block.part',('лазер, моторы, платы','лазер, затвор, платы'))
ed('safety_relay.part',('One contact cuts the laser, the other the motors.','One contact cuts the laser, the other the shutter.'))
import json as _j
q=os.path.join(P,'design.json'); d=_j.load(open(q,encoding='utf8')); d.pop('suggest',None); _j.dump(d,open(q,'w',encoding='utf8'),ensure_ascii=False,indent=1)
