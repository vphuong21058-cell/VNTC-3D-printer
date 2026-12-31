import os
P='/home/user/1906d048-dd97-4efd-a43c-f2844882a250/project/'
O='frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])'
def w(n,t): open(P+n+'.txt','w').write('partdown 3\n'+t.strip()+'\n')
def part(n,title,body): w(n+'.part',f'part "{title}" {{\n{body.strip()}\n}}')
OR='#e8602c'; WH='#eef0f1'; AL='#c3c8cc'; VG='#5d636b'
ALU='material "6061-T6"'
SHEET='material "5052-H32 aluminum" (density: 2680 kg/m3, modulus: 70 GPa, yield: 190 MPa)'
PC='material "Polycarbonate" (density: 1200 kg/m3, modulus: 2.3 GPa, yield: 60 MPa)'
FOAM='material "Melamine foam" (density: 10 kg/m3)'
def pr(mat='ASA',walls=4,inf=40): return f'material "PETG"\n made by print(walls: {walls}, infill: {inf})\n or made by print(walls: {walls}, infill: {inf}), material "ASA"\n or made by print(process: "SLS"), material "PA12"'

def ext(n,title,col,b):
 part(n,title,f'''
 {ALU}
 color "{col}"
 {b}
 designation "2020 aluminum extrusion, 6 mm slot, {{length:mm}} mm"
 param length = 470 mm in 50..600 mm "Length"
 sketch profile on xy {{
  sq = rect(20 mm, 20 mm, corner: 1 mm)
  mouth = rect(6.2 mm, 3 mm, center: [0, 9 mm])
  tee = polygon([[-5.5 mm, 8.2 mm], [5.5 mm, 8.2 mm], [5.5 mm, 6.5 mm], [2.8 mm, 4 mm], [-2.8 mm, 4 mm], [-5.5 mm, 6.5 mm]])
  bore = circle(d: 4.2 mm)
  outline = sq - spin(mouth + tee, count: 4) - bore
 }}
 // The T-slot bar that everything bolts to
 bar = extrude(profile, length)
 {O}''')
ext('voron_bar','Voron frame bar',VG,'bought')
ext('rack_bar','Rack frame bar',AL,'bought')

# --- existing printer, simplified ---
part('voron_base','Voron electronics bay',f'''
 // rough: stands in for the Voron 2.4 skirts, feet and electronics bay
 material "ABS"
 color "#6b7078"
 bought
 designation ""
 sketch plan on xy {{ outline = rect(504 mm, 504 mm, corner: 14 mm) }}
 bay = extrude(plan, 58 mm, down: true)
 // Vents along the front skirt
 sketch vents_plan on bay.front {{ slots = repeat(slot(from: [-190 mm, -42 mm], to: [-180 mm, -16 mm], width: 5 mm), at: row(from: [0, 0], to: [130 mm, 0], count: 11)) }}
 vents = cut(vents_plan, depth: 4 mm)
 sketch screen_plan on bay.front {{ outline = rect(110 mm, 40 mm, center: [170 mm, -29 mm], corner: 4 mm) }}
 screen = extrude(screen_plan, 3 mm)
 sketch feet_plan on bay.bottom {{ feet = repeat(circle(d: 38 mm), at: grid(center: [0, 0], count: [2, 2], step: [420 mm, 420 mm])) }}
 feet = extrude(feet_plan, 14 mm)
 {O}''')
part('voron_bed','Voron heated bed',f'''
 // rough: stands in for the 350 mm bed, its deck and supports
 {ALU}
 color "#4a4f57"
 bought
 designation ""
 sketch deck_plan on xy(20 mm) {{ outline = rect(468 mm, 468 mm) - repeat(rect(24 mm, 24 mm), at: grid(center: [0, 0], count: [2, 2], step: [464 mm, 464 mm])) }}
 deck = extrude(deck_plan, 3 mm)
 sketch posts_plan on deck.top {{ posts = repeat(circle(d: 16 mm), at: grid(center: [0, 0], count: [2, 2], step: [310 mm, 310 mm])) }}
 posts = extrude(posts_plan, 32 mm)
 sketch bed_plan on xy(55 mm) {{ outline = rect(355 mm, 355 mm, corner: 6 mm) }}
 bed = extrude(bed_plan, 8 mm)
 color bed.top "#b98a3c"
 {O}''')
part('voron_gantry','Voron gantry',f'''
 // rough: stands in for the flying gantry with its rails and motors
 {ALU}
 color "#8b9199"
 bought
 designation ""
 sketch sides_plan on xy(405 mm) {{ beams = rect(20 mm, 420 mm, center: [-205 mm, 0]) + rect(20 mm, 420 mm, center: [205 mm, 0]) }}
 sides = extrude(sides_plan, 20 mm)
 sketch cross_plan on xy(407 mm) {{ beam = rect(400 mm, 16 mm, center: [0, 40 mm]) }}
 cross = extrude(cross_plan, 16 mm)
 sketch rail_plan on xz(-32 mm) {{ rail = rect(380 mm, 12 mm, center: [0, 415 mm]) }}
 rail = extrude(rail_plan, 8 mm)
 sketch back_plan on xy(405 mm) {{ beam = rect(400 mm, 20 mm, center: [0, 200 mm]) }}
 back_beam = extrude(back_plan, 20 mm)
 sketch motors_plan on xy(425 mm) {{ motors = repeat(rect(42 mm, 42 mm, corner: 4 mm), at: [[-200 mm, 190 mm], [200 mm, 190 mm]]) }}
 motors = extrude(motors_plan, 40 mm)
 {O}''')
part('yudx_head','YUDX toolhead',f'''
 // rough: overall size measured from the YUDX CAD, details left out
 material "ABS"
 color "#8f7f97"
 bought
 designation ""
 sketch body_plan on xy(368 mm) {{ outline = rect(58 mm, 62 mm, center: [60 mm, 14 mm], corner: 9 mm) }}
 body = extrude(body_plan, 122 mm)
 soft = fillet(edges(body.top, body.sides), 7 mm)
 sketch grip_plan on xz(17 mm) {{ slot_shape = rect(22 mm, 78 mm, center: [60 mm, 412 mm], corner: 2 mm) }}
 grip = cut(grip_plan, depth: 14 mm)
 sketch rail_slot on yz(20 mm) {{ gap = rect(26 mm, 24 mm, center: [41 mm, 415 mm]) }}
 rail_way = cut(rail_slot)
 {O}''')
part('yudx_dock','YUDX tool dock',f'''
 // rough: 44 mm wide and 122 mm tall like the YUDX dock, details left out
 material "ABS"
 color "#7a8089"
 bought
 designation ""
 sketch body_plan on yz {{ side_view = polygon([[-20 mm, 0], [2.5 mm, 0], [2.5 mm, 118 mm], [0, 122 mm], [-14 mm, 122 mm], [-20 mm, 112 mm]], corner: 2 mm) }}
 body = extrude(body_plan, 42.5 mm, both: true)
 sketch bar_plan on yz {{ bar = rect(21 mm, 21 mm, center: [-20 mm, 96 mm]) }}
 bar_way = cut(bar_plan)
 sketch window_plan on body.back {{ window = rect(24 mm, 66 mm, center: [0, 37 mm], corner: 3 mm) }}
 window = cut(window_plan, depth: 22 mm)
 sketch grille_plan on xz(20 mm) {{ holes = repeat(circle(d: 4 mm), at: spread(circle(d: 28 mm), step: 5.5 mm, margin: 2 mm, stagger: true)) }}
 // The tool's two latch tongues click in here
 sketch latch_plan on xz(6 mm) {{ slots = repeat(rect(13 mm, 11 mm), at: [[0, 102 mm], [0, 59 mm]]) }}
 latches = cut(latch_plan, depth: 10 mm)
 {O}''')
part('yudx_tool','YUDX tool with hotend',f'''
 // rough: stands in for one parked tool and its hotend
 material "ABS"
 color "{VG}"
 bought
 designation ""
 sketch body_plan on xy(20 mm) {{ outline = rect(20 mm, 25.6 mm, center: [0, -2.5 mm], corner: 2 mm) }}
 body = extrude(body_plan, 84 mm)
 sketch sink_plan on xy(2 mm) {{ outline = circle(d: 14 mm) }}
 sink = extrude(sink_plan, 19 mm)
 sketch nozzle_plan on xz {{ half = polygon([[0, -8 mm], [1 mm, -8 mm], [5 mm, 0], [5 mm, 3 mm], [0, 3 mm]]) }}
 nozzle = revolve(nozzle_plan, axis: y)
 sketch port_plan on body.top {{ port = circle(d: 8 mm) }}
 port = extrude(port_plan, 6 mm)
 {O}''')
part('voron_door','Voron front door',f'''
 {PC}
 color "#cfe3ea"
 bought
 designation ""
 sketch plan on xz(255 mm) {{ outline = rect(248 mm, 503 mm, center: [124.5 mm, 265 mm], corner: 3 mm) }}
 door = extrude(plan, 3 mm)
 sketch pull_plan on door.front {{ pull = rect(14 mm, 90 mm, center: [16 mm, 265 mm], corner: 6 mm) }}
 pull = extrude(pull_plan, 14 mm)
 color pull "{VG}"
 frame hinge = place(origin: [248.5 mm, -255 mm, 265 mm], z: [0, 0, 1], x: [1, 0, 0])''')

# --- chamber ---
part('side_insulation','Side insulation panel',f'''
 // why: cuts the heat lost through the side windows so a 300 W heater is enough
 {FOAM}
 color "{WH}"
 made by cut then glue
 param thick = 12 mm in 8..20 mm "Thickness"
 sketch plan on yz {{ outline = rect(480 mm, 500 mm, center: [0, 265 mm], corner: 8 mm) }}
 pad = extrude(plan, thick)
 soft = chamfer(edges(pad.right, pad.sides), 2 mm)
 {O}''')
part('chamber_back','Chamber back panel',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on xz(-255 mm) {{ outline = rect(506 mm, 503 mm, center: [0, 265 mm], corner: 3 mm) }}
 sheet = extrude(plan, 2 mm, down: true)
 // Chamber air leaves here, behind the heater fan
 sketch intake_plan on xz {{ rings = circle(d: 112 mm, center: [0, 400 mm]) - circle(d: 92 mm, center: [0, 400 mm]) + circle(d: 78 mm, center: [0, 400 mm]) - circle(d: 58 mm, center: [0, 400 mm]) + circle(d: 44 mm, center: [0, 400 mm]) - circle(d: 24 mm, center: [0, 400 mm])
  bars = rect(130 mm, 7 mm, center: [0, 400 mm]) + rect(7 mm, 130 mm, center: [0, 400 mm])
  openings = rings - bars }}
 intake = cut(intake_plan)
 // Hot air enters low, below the bed
 sketch outlet_plan on xz {{ slots = repeat(slot(from: [-70 mm, 76 mm], to: [-70 mm, 132 mm], width: 9 mm), at: row(from: [0, 0], to: [140 mm, 0], count: 11)) }}
 outlet = cut(outlet_plan)
 fan_screws = hole(sheet.back, at: grid(center: [0, 400 mm], count: [2, 2], step: [105 mm, 105 mm]), d: 4.4 mm)
 {O}''')
part('back_insulation','Back insulation panel',f'''
 {FOAM}
 color "{WH}"
 made by cut then glue
 sketch plan on xz(-257 mm) {{ outer = rect(480 mm, 500 mm, center: [0, 265 mm], corner: 8 mm)
  window = rect(192 mm, 426 mm, center: [0, 268 mm], corner: 4 mm)
  outline = outer - window }}
 pad = extrude(plan, 12 mm, down: true)
 {O}''')
part('heater_duct','Heater duct',f'''
 {SHEET}
 color "{AL}"
 made by laser then bend then "rivet"
 or made by laser then bend then weld
 param depth = 80 mm in 70..100 mm "Depth"
 sketch plan on xz(-257 mm) {{ outline = rect(168 mm, 400 mm, center: [0, 268 mm], corner: 3 mm) }}
 box = extrude(plan, depth, down: true)
 hollow = shell(open: box.front, wall: 1.5 mm)
 // The rim screws to the back panel
 sketch rim_plan on xz(-257 mm) {{ outline = rect(188 mm, 422 mm, center: [0, 268 mm], corner: 3 mm) - rect(165 mm, 397 mm, center: [0, 268 mm]) }}
 rim = extrude(rim_plan, 1.5 mm, down: true)
 rim_screws = hole(rim.back, at: [[-89 mm, 80 mm], [89 mm, 80 mm], [-89 mm, 268 mm], [89 mm, 268 mm], [-89 mm, 456 mm], [89 mm, 456 mm]], d: 3.4 mm)
 {O}''')
part('heater_jacket','Heater cover',f'''
 // why: keeps hands off the hot duct
 {FOAM}
 color "{WH}"
 made by cut then glue
 sketch plan on xz(-270 mm) {{ outer = rect(214 mm, 446 mm, center: [0, 268 mm], corner: 16 mm) }}
 cover = extrude(plan, 85 mm, down: true)
 soft = chamfer(edges(cover.back, cover.sides), 8 mm)
 sketch room_plan on xz(-269 mm) {{ room = rect(170 mm, 402 mm, center: [0, 268 mm], corner: 3 mm) }}
 room = cut(room_plan, both: true, depth: 137 mm)
 {O}''')
part('ptc_shelf','Heater shelf',f'''
 {SHEET}
 color "{AL}"
 made by laser then bend
 param wide = 164 mm in 45..180 mm "Width"
 param deep = 77 mm in 40..220 mm "Depth"
 param shift = 0 mm in -30..30 mm "Window offset"
 sketch plan on xy {{ outline = rect(wide, deep, corner: 1 mm) - rect(132 mm, 36 mm, center: [0, shift]) }}
 plate = extrude(plan, 1.5 mm)
 lip = flange(plate.front, 10 mm)
 {O}''')
part('ptc','24 V 150 W PTC heater',f'''
 // rough: typical size of an insulated 24 V PTC fin heater, check the one you buy
 {ALU}
 color "#b9a27a"
 bought
 designation "Insulated PTC fin heater, 24 V DC, 150 W, 120 °C surface, about 140 × 46 × 26 mm"
 sketch plan on xy {{ frame_shape = rect(140 mm, 46 mm, corner: 2 mm)
  fins = repeat(rect(3 mm, 15 mm), at: grid(center: [0, 0], count: [22, 2], step: [5.8 mm, 19 mm]))
  outline = frame_shape - fins }}
 body = extrude(plan, 26 mm)
 {O}''')
part('fan','Axial fan',f'''
 material "PBT" (density: 1310 kg/m3)
 color "#3c4148"
 bought
 designation "24 V fan, {{size:mm}} × {{size:mm}} × {{thick:mm}} mm, dual ball bearing, rated 70 °C or more"
 param size = 120 mm in 40..140 mm "Size"
 param thick = 38 mm in 10..38 mm "Thickness"
 param pitch = 105 mm in 32..125 mm "Hole spacing"
 sketch plan on xy {{ outline = rect(size, size, corner: size * 0.05) - circle(d: size * 0.95) }}
 frame_ring = extrude(plan, thick)
 sketch struts_plan on xy {{ struts = circle(d: size * 0.4) + spin(rect(size * 0.3, 3 mm, center: [size * 0.33, 0]), count: 4) }}
 struts = extrude(struts_plan, 3 mm)
 sketch hub_plan on xy(2 mm) {{ hub = circle(d: size * 0.36) + spin(rect(size * 0.3, size * 0.05, center: [size * 0.3, 0], turn: 0 deg), count: 7) }}
 hub = extrude(hub_plan, thick - 5 mm)
 screws = hole(frame_ring.top, at: grid(center: [0, 0], count: [2, 2], step: [pitch, pitch]), d: size * 0.035)
 {O}''')
part('psu_box','24 V supply in its box',f'''
 // rough: grounded steel box around a 24 V 600 W supply, both heater switches and the fused mains inlet
 material "Mild steel" (density: 7850 kg/m3, modulus: 200 GPa, yield: 250 MPa)
 mass 1.6 kg
 color "{WH}"
 bought
 designation "24 V 600 W enclosed supply in a grounded steel box with a fused, switched IEC inlet"
 sketch plan on xz(-275 mm) {{ outline = rect(122 mm, 270 mm, center: [178 mm, 195 mm], corner: 6 mm) }}
 box = extrude(plan, 62 mm, down: true)
 soft = fillet(edges(box.back, box.sides), 4 mm)
 sketch vents_plan on box.back {{ slots = repeat(slot(from: [-222 mm, 250 mm], to: [-134 mm, 250 mm], width: 4 mm), at: row(from: [0, 0], to: [0, 60 mm], count: 7)) }}
 vents = cut(vents_plan, depth: 2 mm)
 sketch inlet_plan on box.back {{ inlet = rect(48 mm, 28 mm, center: [-178 mm, 90 mm], corner: 3 mm) }}
 inlet = cut(inlet_plan, depth: 8 mm)
 sketch feet_plan on box.front {{ feet = repeat(circle(d: 12 mm), at: grid(center: [178 mm, 195 mm], count: [2, 2], step: [90 mm, 230 mm])) }}
 // Stand-offs hold the supply away from the warm wall
 feet = extrude(feet_plan, 6 mm)
 {O}''')

# --- riser and rack shell ---
def panel(n,title,mat,col,t,extra='',by='made by laser\n or made by cnc_router'):
 part(n,title,f'''
 {mat}
 color "{col}"
 {by}
 param width = 506 mm in 200..560 mm "Width"
 param height = 126 mm in 60..520 mm "Height"
 param thick = {t} mm in 2..6 mm "Thickness"
 sketch plan on xz {{ outline = rect(width, height, center: [0, height / 2], corner: 4 mm) }}
 sheet = extrude(plan, thick)
 // Screws go into T-nuts in the frame slots
 screws = hole(sheet.front, at: [[-width / 2 + 8 mm, 8 mm], [0, 8 mm], [width / 2 - 8 mm, 8 mm], [-width / 2 + 8 mm, height - 8 mm], [0, height - 8 mm], [width / 2 - 8 mm, height - 8 mm]], d: 3.4 mm)
 {extra}
 frame seats = axis(screws, at: sheet.front)
 {O}''')
panel('clear_panel','Clear panel',PC,'#cfe3ea',3)
panel('white_panel','Rack side panel',SHEET,WH,2)
panel('rack_back','Rack back panel',SHEET,WH,2,'// The dryer vent comes out here\n vent = hole(sheet.front, at: [-126.5 mm, 204 mm], d: 25 mm)')
part('m3_screw','M3 panel screw',f'''
 material "304 stainless"
 bought
 designation "ISO 7380 M3 × 8 button head screw with 2020 T-nut"
 sketch half_plan on xz {{ half = path([0, 0], line([2.85 mm, 0]), arc([0, 1.65 mm], center: [0, -1.64 mm], way: ccw)) }}
 head = revolve(half_plan, axis: y)
 sketch shank_plan on xy {{ outline = circle(d: 3 mm) }}
 shank = extrude(shank_plan, 7 mm, down: true)
 drive = hole(o_top, at: [0, 0], d: 2 mm, depth: 1 mm)
 frame seat = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])'''.replace(' drive = hole(o_top, at: [0, 0], d: 2 mm, depth: 1 mm)\n',''))
NOTCH='repeat(rect(42 mm, 42 mm), at: grid(center: [0, 0], count: [2, 2], step: [510 mm, 510 mm]))'
XS=[-188,-116,-44,28]; XD=126.5
feeds='['+', '.join(f'[{x} mm, {y} mm]' for x in XS+[XD] for y in(-14,14))+']'
part('ceiling','Chamber ceiling',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on xy(628 mm) {{ outline = rect(506 mm, 506 mm) - {NOTCH} }}
 sheet = extrude(plan, 2 mm)
 // One passage for each spool
 feeds = hole(sheet.top, at: {feeds}, d: 14.6 mm)
 {O}''')
for s,(a,b) in {'left':(-235,62),'right':(82,235)}.items():
 pts='['+', '.join(f'[{x} mm, {y} mm]' for x in (XS if s=='left' else [XD]) for y in(-14,14))+']'
 part('floor_foam_'+s,f'Floor insulation, {s}',f'''
 // why: keeps the hot chamber from warming the stored filament
 {FOAM}
 color "#dfe2e4"
 made by cut
 sketch plan on xy(630 mm) {{ outline = rect({b-a-1} mm, 469 mm, center: [{(a+b)/2} mm, 0]) }}
 pad = extrude(plan, 20 mm)
 feeds = hole(pad.top, at: {pts}, d: 15 mm)
 {O}''')
part('rack_floor','Rack floor',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 param thick = 3 mm in 2..5 mm "Thickness"
 sketch plan on xy(650 mm) {{ outline = rect(506 mm, 506 mm) - {NOTCH} }}
 sheet = extrude(plan, thick)
 feeds = hole(sheet.top, at: {feeds}, d: 14.6 mm)
 {O}''')
part('feedthrough','Filament passage',f'''
 // why: polycarbonate, since its lower end sits in the hot chamber
 {pr('PC',4,60)}
 color "{OR}"
 param length = 30 mm in 20..60 mm "Length below the flange"
 sketch flange_plan on xy {{ outline = circle(d: 24 mm) }}
 flange_ring = extrude(flange_plan, 4 mm)
 sketch stem_plan on xy {{ outline = circle(d: 14 mm) }}
 stem = extrude(stem_plan, length, down: true)
 bore = hole(flange_ring.top, at: [0, 0], d: 4.4 mm)
 // The tube fitting threads in from the chamber side
 fitting = hole(stem.bottom, at: [0, 0], thread: "M10x1", depth: 9 mm)
 mouth = chamfer(edges(flange_ring.top, bore.wall), 2.5 mm)
 frame print_bed = place(flange_ring.top, at: [0, 0])
 {O}''')
part('saddle','Roller saddle',f'''
 // why: polycarbonate, since two of these work inside the 80 °C dryer
 {pr('PC',5,50)}
 color "{OR}"
 param axle_height = 16 mm in 14..30 mm "Axle height"
 param axle_half = 55 mm in 45..70 mm "Half the axle spacing"
 sketch side_view on yz {{
  ears = repeat(circle(r: 10 mm), at: [[-axle_half, axle_height], [axle_half, axle_height]])
  legs = repeat(rect(20 mm, axle_height, center: [0, axle_height / 2]), at: [[-axle_half, 0], [axle_half, 0]])
  beam = rect(2 * axle_half, 9 mm, center: [0, 4.5 mm])
  outline = ears + legs + beam }}
 plate = extrude(side_view, 8 mm)
 // The axles drop in from above and can't slide out sideways
 sketch pockets_plan on plate.right {{ pockets = repeat(slot(from: [0, 0], to: [0, 20 mm], width: 8.3 mm), at: [[-axle_half, axle_height], [axle_half, axle_height]]) }}
 pockets = cut(pockets_plan, depth: 6.5 mm)
 sketch tabs_plan on xy {{ tabs = repeat(rect(18 mm, 16 mm, center: [15 mm, 0], corner: 3 mm), at: [[0, -27 mm], [0, 27 mm]]) }}
 tabs = extrude(tabs_plan, 4 mm)
 screws = hole(tabs.top, at: [[17 mm, -27 mm], [17 mm, 27 mm]], d: 4.4 mm)
 frame print_bed = place(plate.left, at: [0, 0])
 {O}''')
part('axle','Roller axle',f'''
 material "1018 steel"
 color "#aeb4ba"
 bought
 designation "8 mm smooth steel rod, {{length:mm}} mm"
 param length = 300 mm in 50..400 mm "Length"
 sketch plan on yz {{ outline = circle(d: 8 mm) }}
 rod = extrude(plan, length)
 {O}''')
part('roller','Spool roller',f'''
 {pr('PC',4,30)}
 color "#d9dcdf"
 sketch plan on yz {{ outline = circle(d: 22 mm) }}
 sleeve = extrude(plan, 32 mm, both: true)
 bore = hole(sleeve.right, at: [0, 0], d: 10 mm)
 // A 688 bearing presses into each end
 seat_a = hole(sleeve.right, at: [0, 0], d: 16.1 mm, depth: 5 mm)
 seat_b = hole(sleeve.left, at: [0, 0], d: 16.1 mm, depth: 5 mm)
 frame print_bed = place(sleeve.right, at: [0, 0])
 {O}''')
part('bearing','688 bearing',f'''
 material "4140 steel"
 color "#aeb4ba"
 bought
 designation "688ZZ ball bearing, 8 × 16 × 5 mm"
 sketch plan on yz {{ outline = circle(d: 16 mm) - circle(d: 8 mm) }}
 ring_body = extrude(plan, 5 mm)
 {O}''')
SP={'orange':'#ef7f36','white':'#f3f1ea','green':'#3f9c6d','blue':'#3d7fc4','yellow':'#f0c23e'}
for k,c in SP.items():
 part('spool_'+k,f'{k.capitalize()} filament spool',f'''
 // rough: a common 1 kg spool, 200 mm across and 66 mm wide
 material "PETG"
 mass 1.25 kg
 color "{c}"
 bought
 designation ""
 sketch wound_plan on yz {{ outline = circle(d: 178 mm) - circle(d: 55 mm) }}
 wound = extrude(wound_plan, 56 mm, both: true)
 sketch flange_plan on yz(28 mm) {{ disc = circle(d: 200 mm) - circle(d: 55 mm)
  windows = spin(slot(from: [58 mm, -14 mm], to: [58 mm, 14 mm], width: 26 mm), count: 6)
  outline = disc - windows }}
 flange_a = extrude(flange_plan, 5 mm)
 sketch flange_plan_b on yz(-33 mm) {{ disc = circle(d: 200 mm) - circle(d: 55 mm)
  windows = spin(slot(from: [58 mm, -14 mm], to: [58 mm, 14 mm], width: 26 mm), count: 6)
  outline = disc - windows }}
 flange_b = extrude(flange_plan_b, 5 mm)
 color flange_a "#7b8088"
 color flange_b "#7b8088"
 {O}''')
part('desiccant_tray','Desiccant tray',f'''
 // why: a third of a kilo of silica gel, and it can be dried again in the dryer bay
 {pr('PC',3,15)}
 color "{OR}"
 sketch plan on xy {{ outline = rect(200 mm, 58 mm, corner: 8 mm) }}
 body = extrude(plan, 36 mm)
 hollow = shell(open: body.top, wall: 2 mm)
 // Slots smaller than the beads let the air through
 sketch slots_plan on xz {{ slots = repeat(slot(from: [-85 mm, 9 mm], to: [-85 mm, 29 mm], width: 1.8 mm), at: row(from: [0, 0], to: [170 mm, 0], count: 35)) }}
 slots = cut(slots_plan)
 frame print_bed = place(body.bottom, at: [0, 0])
 {O}''')
part('lid_seal','Lid seal',f'''
 material "Silicone foam" (density: 500 kg/m3)
 color "#9aa0a6"
 made by cut
 sketch plan on xy(906 mm) {{ outline = rect(504 mm, 504 mm, corner: 3 mm) - rect(476 mm, 476 mm, corner: 3 mm) }}
 strip = extrude(plan, 3 mm)
 {O}''')
part('lid','Rack lid',f'''
 {PC}
 color "#9fb4bd"
 made by laser
 or made by cnc_router
 param thick = 5 mm in 3..6 mm "Thickness"
 sketch plan on xy(909 mm) {{ outline = rect(514 mm, 512 mm, corner: 10 mm) }}
 sheet = extrude(plan, thick)
 soft = chamfer(edges(sheet.top, sheet.sides), 1.5 mm)
 hinge_screws = hole(sheet.top, at: [[-172 mm, 238 mm], [-148 mm, 238 mm], [148 mm, 238 mm], [172 mm, 238 mm]], d: 4.4 mm)
 handle_screws = hole(sheet.top, at: [[-45 mm, -242 mm], [45 mm, -242 mm]], d: 4.4 mm)
 frame hinge = place(origin: [0, 270 mm, 909 mm], z: [-1, 0, 0], x: [0, 1, 0])
 {O}''')
part('lid_handle','Lid handle',f'''
 {pr()}
 color "{OR}"
 sketch plan on xy(914 mm) {{ outline = rect(130 mm, 26 mm, center: [0, -246 mm], corner: 10 mm) }}
 base = extrude(plan, 9 mm)
 // A lip past the lid's edge gives fingers a hold
 sketch lip_plan on xy(909 mm) {{ outline = rect(110 mm, 16 mm, center: [0, -268 mm], corner: 7 mm) }}
 lip_block = extrude(lip_plan, 14 mm)
 screws = hole(base.top, at: [[-45 mm, -242 mm], [45 mm, -242 mm]], d: 4.4 mm, counterbore_d: 8 mm, counterbore_depth: 4 mm)
 soft = fillet(edges(base.top, base.sides), 2 mm)
 {O}''')
part('hinge_leaf','Hinge, lid half',f'''
 {pr('ASA',5,60)}
 color "{OR}"
 sketch side_view on yz {{
  arm = polygon([[226 mm, 914 mm], [270 mm, 914 mm], [270 mm, 919 mm], [226 mm, 919 mm]])
  eye = circle(d: 14 mm, center: [270 mm, 909 mm])
  web = rect(14 mm, 10 mm, center: [270 mm, 914 mm])
  outline = arm + eye + web }}
 leaf = extrude(side_view, 20 mm, both: true)
 sketch wings_plan on xy(914 mm) {{ wings = rect(44 mm, 22 mm, center: [0, 237 mm], corner: 4 mm) }}
 wings = extrude(wings_plan, 5 mm)
 screws = hole(wings.top, at: [[-12 mm, 238 mm], [12 mm, 238 mm]], d: 4.4 mm)
 pin_hole = hole(leaf.right, at: [270 mm, 909 mm], d: 5.2 mm)
 {O}''')
part('hinge_base','Hinge, frame half',f'''
 {pr('ASA',5,60)}
 color "{OR}"
 sketch back_plan on xz(-257 mm) {{ outline = rect(46 mm, 34 mm, center: [0, 884 mm], corner: 3 mm) }}
 plate = extrude(back_plan, 5 mm, down: true)
 sketch ear_view on yz {{
  ear = polygon([[257 mm, 880 mm], [277 mm, 902 mm], [277 mm, 909 mm], [263 mm, 909 mm], [257 mm, 901 mm]]) + circle(d: 14 mm, center: [270 mm, 909 mm]) }}
 ears = extrude(ear_view, 46 mm, both: true)
 sketch gap_view on yz {{ room = rect(30 mm, 24 mm, center: [277 mm, 907 mm]) }}
 gap = cut(gap_view, both: true, depth: 21 mm)
 pin_hole = hole(ears.right, at: [270 mm, 909 mm], d: 5 mm)
 screws = hole(plate.back, at: [[-14 mm, 896 mm], [14 mm, 896 mm]], d: 5.4 mm)
 {O}''')
part('hinge_pin','Hinge pin',f'''
 material "304 stainless"
 bought
 designation "5 mm steel pin, 46 mm"
 sketch plan on yz {{ outline = circle(d: 5 mm, center: [270 mm, 909 mm]) }}
 pin = extrude(plan, 46 mm, both: true)
 {O}''')

# --- dryer ---
part('dryer_foam','Dryer insulation',f'''
 {FOAM}
 color "#dfe2e4"
 made by cut then glue
 sketch plan on xy(653 mm) {{ outline = rect(161 mm, 459 mm, center: [152.5 mm, 0], corner: 2 mm) }}
 block = extrude(plan, 225.5 mm)
 sketch room_plan on block.top {{ room = rect(141.4 mm, 439.4 mm, center: [152.5 mm, 0]) }}
 room = cut(room_plan, depth: 215.5 mm)
 feeds = hole(block.bottom, at: [[126.5 mm, -14 mm], [126.5 mm, 14 mm]], d: 15 mm)
 vent = hole(block.back, at: [-126.5 mm, 852 mm], d: 25 mm, depth: 12 mm)
 {O}''')
part('dryer_box','Dryer box',f'''
 {SHEET}
 color "{AL}"
 made by laser then bend then "rivet"
 or made by laser then bend then weld
 sketch plan on xy(663 mm) {{ outline = rect(141 mm, 439 mm, center: [152.5 mm, 0], corner: 1 mm) }}
 box = extrude(plan, 217 mm)
 hollow = shell(open: box.top, wall: 1.5 mm)
 // The rim covers the foam and carries the inner lid
 sketch rim_plan on xy(878.5 mm) {{ outline = rect(161 mm, 459 mm, center: [152.5 mm, 0], corner: 2 mm) - rect(138 mm, 436 mm, center: [152.5 mm, 0]) }}
 rim = extrude(rim_plan, 1.5 mm)
 feeds = hole(box.bottom, at: [[126.5 mm, 14 mm], [126.5 mm, -14 mm]], d: 14.6 mm)
 vent = hole(box.back, at: [-126.5 mm, 852 mm], d: 21 mm, depth: 3 mm)
 // Dry make-up air trickles in here
 bleed = hole(box.back, at: [-196 mm, 700 mm], d: 5 mm, depth: 3 mm)
 {O}''')
part('dryer_baffle','Dryer air wall',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on yz(169.7 mm) {{ outline = rect(435 mm, 212 mm, center: [0, 771 mm]) }}
 sheet = extrude(plan, 1.5 mm)
 // Two fans blow through here onto the front spool
 fans = hole(sheet.right, at: [[-175 mm, 790 mm], [-105 mm, 790 mm]], d: 56 mm)
 fan_screws = hole(sheet.right, at: [[-200 mm, 765 mm], [-150 mm, 765 mm], [-200 mm, 815 mm], [-150 mm, 815 mm], [-130 mm, 765 mm], [-80 mm, 765 mm], [-130 mm, 815 mm], [-80 mm, 815 mm]], d: 3.4 mm)
 // Air returns to the heater past the back spool
 sketch return_plan on yz {{ slots = repeat(slot(from: [110 mm, 700 mm], to: [110 mm, 840 mm], width: 10 mm), at: row(from: [0, 0], to: [90 mm, 0], count: 6)) }}
 return_slots = cut(return_plan)
 {O}''')
part('dryer_lid','Dryer lid',f'''
 {PC}
 color "#b9d3dc"
 made by laser
 or made by cnc_router
 sketch plan on xy(882 mm) {{ outline = rect(159 mm, 457 mm, center: [152.5 mm, 0], corner: 6 mm) }}
 sheet = extrude(plan, 4 mm)
 handle_screws = hole(sheet.top, at: [[152.5 mm, -40 mm], [152.5 mm, 40 mm]], d: 3.4 mm)
 // Magnets here and in the rim hold the lid down
 magnets = hole(sheet.bottom, at: [[77 mm, -222 mm], [228 mm, -222 mm], [77 mm, 222 mm], [228 mm, 222 mm]], d: 6.1 mm, depth: 2.2 mm)
 {O}''')
part('dryer_seal','Dryer lid seal',f'''
 material "Silicone foam" (density: 500 kg/m3)
 color "#9aa0a6"
 made by cut
 sketch plan on xy(880 mm) {{ outline = rect(141 mm, 439 mm, center: [152.5 mm, 0]) - rect(131 mm, 429 mm, center: [152.5 mm, 0]) }}
 strip = extrude(plan, 2 mm)
 {O}''')
part('dryer_handle','Dryer lid handle',f'''
 {pr('PC')}
 color "{OR}"
 sketch side_view on yz(142.5 mm) {{ outer = polygon([[-52 mm, 886 mm], [52 mm, 886 mm], [44 mm, 903 mm], [-44 mm, 903 mm]], corner: 3 mm)
  room = polygon([[-28 mm, 885 mm], [28 mm, 885 mm], [24 mm, 898 mm], [-24 mm, 898 mm]], corner: 2 mm)
  outline = outer - room }}
 grip = extrude(side_view, 20 mm)
 screws = hole(grip.bottom, at: [[152.5 mm, 40 mm], [152.5 mm, -40 mm]], d: 2.8 mm, depth: 10 mm)
 {O}''')
part('vent_body','Dryer vent',f'''
 {pr('PC')}
 color "{OR}"
 sketch face_plan on xz(-257 mm) {{ outline = circle(d: 48 mm, center: [126.5 mm, 852 mm]) }}
 face_plate = extrude(face_plan, 4 mm, down: true)
 sketch pipe_plan on xz(-261 mm) {{ outline = circle(d: 20 mm, center: [126.5 mm, 852 mm]) }}
 pipe = extrude(pipe_plan, 43 mm)
 // Two quarter openings that the shutter covers
 sketch bore_plan on xz(-261 mm) {{ ring_shape = circle(d: 16 mm, center: [126.5 mm, 852 mm]) - circle(d: 5 mm, center: [126.5 mm, 852 mm])
  webs = rect(20 mm, 9 mm, center: [126.5 mm, 852 mm])
  outline = ring_shape - webs }}
 bore = cut(bore_plan)
 frame pivot = place(origin: [126.5 mm, 261 mm, 852 mm], z: [0, 1, 0], x: [1, 0, 0])
 {O}''')
part('vent_shutter','Vent shutter',f'''
 {pr('PC')}
 color "#d9dcdf"
 sketch plan on xy {{ disc = circle(d: 30 mm)
  openings = (circle(d: 17 mm) - circle(d: 6 mm)) - rect(20 mm, 8 mm)
  outline = disc - openings }}
 disc = extrude(plan, 3 mm)
 sketch arm_plan on xy(3 mm) {{ arm = slot(from: [0, 0], to: [22 mm, 0], width: 6 mm) }}
 arm = extrude(arm_plan, 3 mm)
 frame hub = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])''')

