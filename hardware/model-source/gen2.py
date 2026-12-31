import glob,os,math
exec(open('/home/user/gen/base.py').read())
for f in glob.glob(P+'*.part.txt'):
    if any(k in f for k in('panel','yudx_head','voron_base','voron_bed','voron_gantry','voron_door','rack_back','heater_','chamber_back','insulation','ceiling','floor','psu','lid','hinge','dryer','vent_body','tray','m3_')): os.remove(f)
ext('voron_bar','Voron frame bar',VG,'bought'); ext('rack_bar','Rack frame bar',AL,'bought')
def rng(n,a,b,s=0): return a+(b-a)*s
SX=[-158,-86,-14]; DX=84.5; YC=45
def pts(l): return '['+', '.join(f'[{x} mm, {y} mm]' for x,y in l)+']'
FE=[(x,YC+d) for x in SX for d in(-14,14)]; FD=[(DX,YC-14),(DX,YC+14)]
TEAL='#1f9d94'
part('voron_base','Voron electronics bay',f'''
 // rough: stands in for the Voron 2.4 skirts, feet and electronics bay
 material "ABS"
 mass 6 kg
 color "#6b7078"
 bought
 designation ""
 sketch plan on xy {{ outline = rect(404 mm, 404 mm, corner: 14 mm) }}
 bay = extrude(plan, 58 mm, down: true)
 // Vents along the front skirt
 sketch vents_plan on bay.front {{ slots = repeat(slot(from: [0, -42 mm], to: [10 mm, -16 mm], width: 5 mm), at: row(from: [-160 mm, 0], to: [-10 mm, 0], count: 11)) }}
 vents = cut(vents_plan, depth: 4 mm)
 // rough: the screen that your software thread chooses goes here
 sketch screen_plan on bay.front {{ outline = rect(124 mm, 46 mm, center: [110 mm, -29 mm], corner: 4 mm) }}
 screen = extrude(screen_plan, 3 mm)
 color screen.end "#20303a"
 {O}'''.replace(' that your software thread chooses',''))
part('voron_bed','Voron heated bed',f'''
 // rough: stands in for the 250 mm bed, its deck and supports
 {ALU}
 color "#4a4f57"
 bought
 designation ""
 sketch deck_plan on xy(20 mm) {{ outline = rect(368 mm, 368 mm) }}
 deck = extrude(deck_plan, 3 mm)
 sketch posts_plan on deck.top {{ posts = repeat(circle(d: 16 mm), at: grid(center: [0, 0], count: [2, 2], step: [210 mm, 210 mm])) }}
 posts = extrude(posts_plan, 32 mm)
 sketch bed_plan on xy(55 mm) {{ outline = rect(255 mm, 255 mm, corner: 6 mm) }}
 bed = extrude(bed_plan, 8 mm)
 color bed.top "#b98a3c"
 {O}''')
part('voron_gantry','Voron gantry',f'''
 // rough: stands in for the flying gantry with its rails and motors
 {ALU}
 color "#8b9199"
 bought
 designation ""
 sketch sides_plan on xy(305 mm) {{ beams = rect(20 mm, 295 mm, center: [-160 mm, 12 mm]) + rect(20 mm, 295 mm, center: [160 mm, 12 mm]) }}
 sides = extrude(sides_plan, 20 mm)
 sketch cross_plan on xy(307 mm) {{ beam = rect(310 mm, 16 mm, center: [0, 40 mm]) }}
 cross = extrude(cross_plan, 16 mm)
 sketch rail_plan on xz(-34 mm) {{ rail = rect(290 mm, 12 mm, center: [0, 315 mm]) }}
 rail = extrude(rail_plan, 9 mm)
 sketch back_plan on xy(305 mm) {{ beam = rect(310 mm, 20 mm, center: [0, 150 mm]) }}
 back_beam = extrude(back_plan, 20 mm)
 sketch motors_plan on xy(324 mm) {{ motors = repeat(rect(42 mm, 42 mm, corner: 4 mm), at: [[-150 mm, 145 mm], [150 mm, 145 mm]]) }}
 motors = extrude(motors_plan, 41 mm)
 {O}''')
part('yudx_head','YUDX toolhead',f'''
 // rough: overall size measured from the YUDX CAD, details left out
 material "ABS"
 mass 0.45 kg
 color "#a596ad"
 bought
 designation ""
 sketch body_plan on xy(268 mm) {{ outline = rect(58 mm, 62 mm, center: [40 mm, 14 mm], corner: 9 mm) }}
 body = extrude(body_plan, 122 mm)
 soft = fillet(edges(body.top, body.sides), 7 mm)
 sketch grip_plan on xz(17 mm) {{ slot_shape = rect(22 mm, 78 mm, center: [40 mm, 312 mm], corner: 2 mm) }}
 grip = cut(grip_plan, depth: 14 mm)
 sketch rail_slot on yz {{ gap = rect(28 mm, 24 mm, center: [39 mm, 315 mm]) }}
 rail_way = cut(rail_slot)
 // The microswitch that levels the gantry and maps the bed
 sketch probe_plan on xy(268 mm) {{ probe = rect(13 mm, 6 mm, center: [43 mm, 2 mm]) }}
 probe = extrude(probe_plan, 5 mm, down: true)
 color probe "{OR}"
 {O}''')
for q in('body','arm','motor','gear','bearing'):
    if os.path.exists(P+f'feeder_{q}.part.txt'): os.remove(P+f'feeder_{q}.part.txt')
if os.path.exists(P+'tpu_tool.part.txt'): os.remove(P+'tpu_tool.part.txt')
# ---- T5: 2.85 mm TPU tool on YUDX's own tool body
PRN='''// why: reprint this in ASA before you raise the temperature limits
 material "PETG"
 made by print(walls: 4, infill: 60)
 or made by print(walls: 4, infill: 60), material "ASA"'''
part('tpu_front','TPU tool front',f'''
 // YUDX part 410 with its filament path bored out for 2.85 mm (GPL-3.0, github.com/dumplinglab/YUDX-tool-changer)
 {PRN}
 color "{TEAL}"
 body = import("yudx_tool_front.step", origin: place(origin: [0, -71 mm, -13.29 mm], z: [0, 1, 0], x: [1, 0, 0]))
 sketch bore_plan on xy(78 mm) {{ bore = circle(d: 3.4 mm) }}
 bore = cut(bore_plan, depth: 40 mm)
 // Leads the tip back in below the gears
 sketch lead_plan on xz {{ half = polygon([[0, 53.2 mm], [1.7 mm, 53.2 mm], [2.4 mm, 55.5 mm], [0, 55.5 mm]]) }}
 lead = cut(lead_plan, axis: y)
 {O}''')
part('tpu_back','TPU tool back',f'''
 // YUDX part 411, unchanged (GPL-3.0, github.com/dumplinglab/YUDX-tool-changer)
 {PRN}
 color "{TEAL}"
 body = import("yudx_tool_back.step", origin: place(origin: [0, -15.3 mm, 91.5 mm], z: [0, 0, -1], x: [1, 0, 0]))
 {O}''')
part('tpu_sink','TPU heat sink',f'''
 // Bolts into the YUDX tool with the same two screws as a Bambu hotend
 material "6061-T6"
 made by cnc
 color "{AL}"
 sketch stub_plan on xy(32.8 mm) {{ outline = rect(11.6 mm, 7 mm) }}
 stub = extrude(stub_plan, 6.5 mm)
 sketch low_plan on xy(11.8 mm) {{ outline = rect(15 mm, 14.4 mm, center: [0, 3.3 mm]) }}
 low = extrude(low_plan, 21 mm)
 sketch high_plan on xy(20 mm) {{ outline = rect(15 mm, 11 mm, center: [0, -9 mm]) }}
 high = extrude(high_plan, 12.8 mm)
 sketch back_slots_plan on yz {{ slots = repeat(rect(5.5 mm, 2 mm), at: [[8.25 mm, 15 mm], [8.25 mm, 19 mm], [8.25 mm, 23 mm], [8.25 mm, 27 mm], [8.25 mm, 31 mm]]) }}
 back_slots = cut(back_slots_plan, both: true, depth: 20 mm)
 sketch front_slots_plan on yz {{ slots = repeat(rect(9 mm, 2 mm), at: [[-10.5 mm, 23 mm], [-10.5 mm, 27 mm], [-10.5 mm, 31 mm]]) }}
 front_slots = cut(front_slots_plan, both: true, depth: 20 mm)
 path = hole(stub.top, at: [0, 0], d: 3.1 mm)
 break_thread = hole(low.bottom, at: [0, 0], thread: "M7x1", depth: 10 mm)
 sketch screws_plan on xz {{ holes = repeat(circle(d: 3.1 mm), at: [[-3.5 mm, 36.8 mm], [3.5 mm, 36.8 mm]]) }}
 screws = cut(screws_plan, both: true, depth: 20 mm)
 {O}''')
part('tpu_block','TPU heater block',f'''
 // The heater stands upright in front of the nozzle, because the YUDX opening is only 20 mm wide
 material "6061-T6"
 made by cnc
 color "#b9bdc2"
 sketch plan on xy(-1.8 mm) {{ outline = rect(14 mm, 19.5 mm, center: [0, -4.25 mm], corner: 1 mm) }}
 block = extrude(plan, 11.5 mm)
 heater = hole(block.top, at: [0, -9.6 mm], d: 6.1 mm)
 nozzle_thread = hole(block.top, at: [0, 0], thread: "M6x1")
 // Grub screw for the heater, and a hole for a 3 mm cartridge thermistor
 grub = hole(block.front, at: [0, 4 mm], thread: "M3", depth: 2.5 mm)
 thermistor = hole(block.right, at: [-4.7 mm, 4 mm], d: 3.1 mm, depth: 5 mm)
 {O}''')
part('tpu_nozzle','Nozzle and heat break, 2.85 mm',f'''
 // rough: outline only, with the threads left out
 material "Brass"
 color "#c9a24b"
 bought
 designation "V6-type heat break and 0.6 mm nozzle for 2.85 mm filament"
 sketch half_plan on xz {{ half = polygon([[0.3 mm, -8 mm], [1 mm, -8 mm], [3.5 mm, -5 mm], [3.5 mm, -2 mm], [2.4 mm, -2 mm], [2.4 mm, 10 mm], [1.9 mm, 10 mm], [1.9 mm, 12 mm], [2.9 mm, 12 mm], [2.9 mm, 21 mm], [1.6 mm, 21 mm], [1.6 mm, 0], [0.3 mm, -1 mm]]) }}
 body = revolve(half_plan, axis: y)
 {O}''')
part('tpu_heater','Cartridge heater',f'''
 // rough: wires left out
 material "Steel"
 color "#8d9399"
 bought
 designation "Cartridge heater, 6 × 20 mm, 24 V 40 W"
 sketch plan on xy(-1.8 mm) {{ outline = circle(d: 6 mm, center: [0, -9.6 mm]) }}
 body = extrude(plan, 20 mm)
 {O}''')
# ---- its own geared extruder, hung under the chamber ceiling
part('tpu_extruder','Geared extruder with motor, 2.85 mm',f'''
 // rough: outline of a Titan-type extruder on a slim NEMA17 motor
 material "ABS"
 mass 330 g
 color "#3c4148"
 bought
 designation "Titan-type 3:1 extruder for 2.85 or 3 mm filament, with a slim NEMA17 motor"
 sketch body_plan on xz(-22 mm) {{ outline = rect(44 mm, 46 mm, center: [84.5 mm, 482 mm], corner: 4 mm) }}
 body = extrude(body_plan, 25 mm, down: true)
 path = hole(body.top, at: [84.5 mm, 31 mm], d: 4.2 mm)
 sketch hub_plan on xz(-18 mm) {{ outline = circle(d: 21 mm, center: [84.5 mm, 482 mm]) }}
 hub = extrude(hub_plan, 4 mm, down: true)
 sketch motor_plan on xz(-18 mm) {{ outline = rect(42 mm, 42 mm, center: [84.5 mm, 482 mm], corner: 4 mm) }}
 motor = extrude(motor_plan, 25 mm)
 {O}''')
part('tpu_mount','TPU extruder bracket',f'''
 {PRN}
 color "{TEAL}"
 sketch plate_plan on xz(-22 mm) {{ outline = rect(48 mm, 69 mm, center: [84.5 mm, 493.5 mm], corner: 2 mm) - circle(d: 23 mm, center: [84.5 mm, 482 mm]) }}
 plate = extrude(plate_plan, 4 mm)
 sketch top_plan on xy(522 mm) {{ outline = rect(48 mm, 30 mm, center: [84.5 mm, 5 mm], corner: 2 mm) }}
 top = extrude(top_plan, 6 mm)
 motor_screws = hole(plate.back, at: [[-69 mm, 466.5 mm], [-100 mm, 466.5 mm], [-69 mm, 497.5 mm], [-100 mm, 497.5 mm]], d: 3.4 mm)
 ceiling_screws = hole(top.bottom, at: [[66 mm, 5 mm], [103 mm, 5 mm], [66 mm, -4 mm], [103 mm, -4 mm]], d: 3.4 mm)
 frame print_bed = place(plate.back, at: [-84.5 mm, 510 mm])
 {O}''')
part('voron_door','Voron front door',f'''
 {PC}
 color "#cfe3ea"
 bought
 designation ""
 sketch plan on xz(205 mm) {{ outline = rect(191.5 mm, 403 mm, center: [97 mm, 215 mm], corner: 3 mm) }}
 door = extrude(plan, 3 mm)
 sketch pull_plan on door.front {{ pull = rect(12 mm, 80 mm, center: [14 mm, 215 mm], corner: 5 mm) }}
 pull = extrude(pull_plan, 12 mm)
 color pull "{VG}"
 frame hinge = place(origin: [192.7 mm, -205 mm, 215 mm], z: [0, 0, 1], x: [1, 0, 0])''')
part('voron_window','Voron side panel',f'''
 {PC}
 color "#cfe3ea"
 bought
 designation ""
 sketch plan on yz(205 mm) {{ outline = rect(383 mm, 403 mm, center: [0, 215 mm], corner: 3 mm) }}
 sheet = extrude(plan, 3 mm)
 {O}''')
part('side_insulation','Side insulation panel',f'''
 // why: cuts the heat lost through the side windows so a 300 W heater is enough
 {FOAM}
 color "{WH}"
 made by cut then glue
 param thick = 12 mm in 8..20 mm "Thickness"
 sketch plan on yz(208 mm) {{ outline = rect(380 mm, 400 mm, center: [0, 215 mm], corner: 10 mm) }}
 pad = extrude(plan, thick)
 soft = chamfer(edges(pad.right, pad.sides), 2 mm)
 {O}''')
CX=-45
part('chamber_back','Chamber back panel',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on xz(-205 mm) {{ outline = rect(383 mm, 403 mm, center: [0, 215 mm], corner: 3 mm) }}
 sheet = extrude(plan, 2 mm, down: true)
 // The poop chute comes out here
 sketch chute_plan on xz {{ way = rect(62 mm, 35 mm, center: [117 mm, 34.5 mm], corner: 2 mm) }}
 chute_way = cut(chute_plan)
 rail_screws = hole(sheet.front.near([0, 205 mm, 250 mm]), at: [[65.5 mm, 28 mm], [168.5 mm, 28 mm], [65.5 mm, 48 mm], [168.5 mm, 48 mm]], d: 3.4 mm)
 // Chamber air leaves here, through the heater fan
 sketch intake_plan on xz {{ rings = circle(d: 112 mm, center: [{CX} mm, 325 mm]) - circle(d: 92 mm, center: [{CX} mm, 325 mm]) + circle(d: 78 mm, center: [{CX} mm, 325 mm]) - circle(d: 58 mm, center: [{CX} mm, 325 mm]) + circle(d: 44 mm, center: [{CX} mm, 325 mm]) - circle(d: 24 mm, center: [{CX} mm, 325 mm])
  bars = rect(130 mm, 7 mm, center: [{CX} mm, 325 mm]) + rect(7 mm, 130 mm, center: [{CX} mm, 325 mm])
  openings = rings - bars }}
 intake = cut(intake_plan)
 // Hot air enters low, around the bed
 sketch outlet_plan on xz {{ slots = repeat(slot(from: [0, 62 mm], to: [0, 118 mm], width: 9 mm), at: row(from: [{CX-70} mm, 0], to: [{CX+70} mm, 0], count: 11)) }}
 outlet = cut(outlet_plan)
 {O}''')
# ---- poop chute, bin and wiper
part('chute','Poop chute',f'''
 // why: metal, so hot filament can't soften it. Line the floor with PTFE film.
 material "5052-H32 aluminum" (density: 2680 kg/m3, modulus: 70 GPa, yield: 190 MPa)
 color "{AL}"
 made by laser then bend
 param slope = 0.5067 "Drop for each mm toward the back"
 sketch floor_plan on yz {{ outline = polygon([[129 mm, 60.5 mm], [213 mm, 17.94 mm], [213 mm, 16.82 mm], [129 mm, 59.38 mm]]) }}
 floor = extrude(floor_plan, 58 mm, both: true)
 sketch sides_plan on yz(28 mm) {{ outline = polygon([[129 mm, 61 mm], [129 mm, 59.38 mm], [213 mm, 16.82 mm], [213 mm, 45 mm], [204 mm, 45 mm], [170 mm, 61 mm]]) }}
 side_a = extrude(sides_plan, 1 mm)
 sketch sides_plan_b on yz(-29 mm) {{ outline = polygon([[129 mm, 61 mm], [129 mm, 59.38 mm], [213 mm, 16.82 mm], [213 mm, 45 mm], [204 mm, 45 mm], [170 mm, 61 mm]]) }}
 side_b = extrude(sides_plan_b, 1 mm)
 {O}'''.replace(' param slope = 0.5067 "Drop for each mm toward the back"\n',''))
part('chute_stand','Chute and wiper stand',f'''
 {pr('ASA',4,25)}
 color "{OR}"
 sketch side_view on yz(-30 mm) {{ outline = polygon([[134 mm, 23 mm], [160 mm, 23 mm], [160 mm, 43.4 mm], [134 mm, 56.57 mm]]) }}
 ramp = extrude(side_view, 60 mm)
 // The tower holds the wiper just left of the chute
 sketch tower_plan on xy(23 mm) {{ outline = rect(36 mm, 14 mm, center: [-48 mm, 135.8 mm]) }}
 tower = extrude(tower_plan, 35 mm)
 sketch foot_plan on xy(23 mm) {{ outline = rect(36 mm, 32 mm, center: [-48 mm, 144.8 mm], corner: 2 mm) }}
 foot = extrude(foot_plan, 4 mm)
 deck_screws = hole(foot.top.near([-48 mm, 158 mm, 27 mm]), at: [[-58 mm, 155 mm], [-38 mm, 155 mm]], d: 3.4 mm)
 sketch brush_plan on tower.top {{ outline = rect(30.4 mm, 8.4 mm, center: [-48 mm, 134.2 mm]) }}
 brush_seat = cut(brush_plan, depth: 6 mm)
 frame print_bed = place(ramp.bottom, at: [0, 0])
 {O}''')
part('wiper','Nozzle wiper',f'''
 // rough: size of a common replacement nozzle wiper, check the one you buy
 material "Silicone rubber" (density: 1150 kg/m3)
 color "#3c4148"
 bought
 designation "Silicone or brass-bristle nozzle wiper, base about 30 × 8 × 6 mm, 12 mm tall in all"
 sketch base_plan on xy {{ outline = rect(30 mm, 8 mm) }}
 base = extrude(base_plan, 6 mm)
 sketch fins_plan on base.top {{ fins = repeat(rect(1.6 mm, 7 mm), at: row(from: [-12 mm, 0], to: [12 mm, 0], count: 7)) }}
 fins = extrude(fins_plan, 6 mm)
 {O}''')
part('chute_hood','Waste bin rail',f'''
 {pr('ASA',4,25)}
 color "{OR}"
 // Seals to the back panel, so chamber air can't escape through the chute
 sketch plan on xz(-207 mm) {{ outer = rect(108 mm, 50 mm, center: [0, 32 mm], corner: 1 mm)
  room = rect(98 mm, 37 mm, center: [0, 28.5 mm]) + rect(88 mm, 20 mm, center: [0, 12 mm])
  outline = outer - room }}
 rail = extrude(plan, 84 mm, down: true)
 sketch back_plan on xz(-283 mm) {{ outline = rect(100 mm, 41 mm, center: [0, 34 mm]) }}
 back_wall = extrude(back_plan, 8 mm, down: true)
 // M3 screws from inside the chamber cut their own threads here
 screws = hole(rail.front.near([51.5 mm, 207 mm, 38 mm]), at: [[-51.5 mm, 28 mm], [51.5 mm, 28 mm], [-51.5 mm, 48 mm], [51.5 mm, 48 mm]], d: 2.6 mm, depth: 12 mm)
 // X through the side walls' front tabs
 frame print_bed = place(rail.top, at: [0, 0])
 {O}'''.replace(" // X through the side walls' front tabs\n",''))
part('waste_bin','Waste bin',f'''
 {pr('ASA',3,20)}
 color "{OR}"
 sketch plan on xy(10 mm) {{ outline = rect(86 mm, 78 mm, center: [0, 250 mm], corner: 4 mm) }}
 body = extrude(plan, 58 mm, down: true)
 // The flange slides into the rail from behind
 sketch flange_plan on xy(10 mm) {{ outline = rect(97 mm, 78 mm, center: [0, 250 mm], corner: 1 mm) }}
 flange_plate = extrude(flange_plan, 2.6 mm)
 sketch room_plan on flange_plate.top {{ outline = rect(81 mm, 73 mm, center: [0, 250 mm], corner: 3 mm) }}
 room = cut(room_plan, depth: 58 mm)
 sketch grip_plan on xy(6 mm) {{ outline = rect(60 mm, 14 mm, center: [0, 295 mm], corner: 3 mm) }}
 grip = extrude(grip_plan, 6.6 mm)
 frame print_bed = place(body.end, at: [0, 0])
 {O}''')
part('flap_pin','Flap pin',f'''
 material "1018 steel"
 bought
 designation "5 mm steel pin, 40 mm"
 sketch plan on xy(-54 mm) {{ outline = circle(d: 5 mm) }}
 pin = extrude(plan, 40 mm)
 {O}''')
part('back_insulation','Back insulation panel',f'''
 {FOAM}
 color "{WH}"
 made by cut then glue
 sketch plan on xz(-207 mm) {{ outer = rect(380 mm, 400 mm, center: [0, 215 mm], corner: 8 mm)
  window = rect(192 mm, 371 mm, center: [{CX} mm, 217.5 mm], corner: 4 mm)
  hood_room = rect(112 mm, 47 mm, center: [117 mm, 36 mm])
  outline = outer - window - hood_room }}
 pad = extrude(plan, 12 mm, down: true)
 {O}''')
part('heater_duct','Heater duct',f'''
 {SHEET}
 color "{AL}"
 made by laser then bend then "rivet"
 or made by laser then bend then weld
 param depth = 76 mm in 70..78 mm "Depth"
 sketch plan on xz(-207 mm) {{ outline = rect(168 mm, 345 mm, center: [{CX} mm, 217.5 mm], corner: 3 mm) }}
 box = extrude(plan, depth, down: true)
 hollow = shell(open: box.front, wall: 1.5 mm)
 // The rim screws to the back panel
 sketch rim_plan on xz(-207 mm) {{ outline = rect(188 mm, 367 mm, center: [{CX} mm, 217.5 mm], corner: 3 mm) - rect(165 mm, 342 mm, center: [{CX} mm, 217.5 mm]) }}
 rim = extrude(rim_plan, 1.5 mm, down: true)
 rim_screws = hole(rim.back, at: [[{-CX-89} mm, 55 mm], [{-CX+89} mm, 55 mm], [{-CX-89} mm, 217 mm], [{-CX+89} mm, 217 mm], [{-CX-89} mm, 380 mm], [{-CX+89} mm, 380 mm]], d: 3.4 mm)
 {O}''')
part('heater_jacket','Heater cover',f'''
 // why: keeps hands off the hot duct
 {FOAM}
 color "{WH}"
 made by cut then glue
 sketch plan on xz(-219 mm) {{ outer = rect(214 mm, 369 mm, center: [{CX} mm, 217.5 mm], corner: 16 mm) }}
 cover = extrude(plan, 76 mm, down: true)
 soft = chamfer(edges(cover.back, cover.sides), 6 mm)
 sketch room_plan on xz(-284 mm) {{ room = rect(170 mm, 347 mm, center: [{CX} mm, 217.5 mm], corner: 3 mm) }}
 room = cut(room_plan, down: true, depth: 90 mm)
 {O}'''.replace('on xz(-284 mm)','on cover.front').replace(f'center: [{CX} mm, 217.5 mm], corner: 3 mm) }}\n room = cut(room_plan, down: true, depth: 90 mm)',f'center: [{CX} mm, 217.5 mm], corner: 3 mm) }}\n room = cut(room_plan, depth: 65 mm)'))
part('psu_box','24 V supply in its box',f'''
 // rough: grounded steel box around a 24 V 600 W supply, both heater switches and the fused mains inlet
 material "Mild steel" (density: 7850 kg/m3, modulus: 200 GPa, yield: 250 MPa)
 mass 1.7 kg
 color "{WH}"
 bought
 designation "24 V 600 W enclosed supply (Mean Well LRS-600-24 or equal) in a grounded steel box with a fused, switched IEC inlet"
 sketch plan on xz(-225 mm) {{ outline = rect(130 mm, 290 mm, center: [135 mm, 205 mm], corner: 6 mm) }}
 box = extrude(plan, 66 mm, down: true)
 soft = fillet(edges(box.back, box.sides), 4 mm)
 sketch vents_plan on box.back {{ slots = repeat(slot(from: [-183 mm, 0], to: [-87 mm, 0], width: 4 mm), at: row(from: [0, 230 mm], to: [0, 320 mm], count: 8)) }}
 vents = cut(vents_plan, depth: 2 mm)
 sketch inlet_plan on box.back {{ inlet = rect(48 mm, 28 mm, center: [-135 mm, 95 mm], corner: 3 mm) }}
 inlet = cut(inlet_plan, depth: 8 mm)
 color inlet.floor "#3c4148"
 // Stand-offs hold the supply away from the warm wall
 sketch feet_plan on box.front {{ feet = repeat(circle(d: 12 mm), at: grid(center: [135 mm, 205 mm], count: [2, 2], step: [90 mm, 240 mm])) }}
 feet = extrude(feet_plan, 6 mm)
 {O}''')
part('thermostat','Safety thermostat',f'''
 // why: cuts a heater's power by itself if a fan, a sensor or the software fails
 material "360 brass"
 color "#c9b37a"
 bought
 designation "KSD301 manual-reset thermostat, normally closed, opens at 70 °C"
 sketch plan on xy {{ outline = circle(d: 16 mm) + slot(from: [-12 mm, 0], to: [12 mm, 0], width: 7 mm) }}
 body = extrude(plan, 3 mm)
 sketch cap_plan on body.top {{ outline = circle(d: 14 mm) }}
 cap = extrude(cap_plan, 8 mm)
 {O}''')
# riser
def rp(n,title,mat,col,t,cuts=''):
 part(n,title,f'''
 {mat}
 color "{col}"
 made by laser
 or made by cnc_router
 sketch plan on xz(205 mm) {{ outline = rect(406 mm, {112 if n=='riser_back' else 114} mm, center: [0, {473 if n=='riser_back' else 474} mm], corner: 3 mm) }}
 sheet = extrude(plan, {t} mm)
 // Screws go into T-nuts in the corner posts
 screws = hole(sheet.front, at: grid(center: [0, 480 mm], count: [2, 2], step: [390 mm, 80 mm]), d: 3.4 mm)
 {cuts}
 frame seats = axis(screws, at: sheet.front)
 {O}''')
rp('riser_panel','Riser panel',PC,'#cfe3ea',3)
rp('riser_back','Riser back panel',SHEET,AL,2,f'''// Air goes to the filter on one side and comes back on the other
 sketch ports_plan on xz {{ intake = repeat(slot(from: [0, 440 mm], to: [0, 510 mm], width: 9 mm), at: row(from: [59 mm, 0], to: [167 mm, 0], count: 10))
  outlet = repeat(slot(from: [0, 445 mm], to: [0, 505 mm], width: 9 mm), at: row(from: [-155 mm, 0], to: [-83 mm, 0], count: 7)) }}
 ports = cut(ports_plan)''')
part('m3_screw','M3 panel screw',f'''
 material "304 stainless"
 bought
 designation "ISO 7380 M3 × 8 button head screw with 2020 T-nut"
 sketch half_plan on xz {{ half = polygon([[0, -5 mm], [1.5 mm, -5 mm], [1.5 mm, 0], [2.85 mm, 0], [2.4 mm, 1.1 mm], [1.4 mm, 1.6 mm], [0, 1.65 mm]]) }}
 screw = revolve(half_plan, axis: y)
 frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])''')
# filter module
part('filter_housing','Filter housing',f'''
 {pr('ASA',3,20)}
 color "{WH}"
 // Fits a 250 mm print bed
 sketch plan on xz(-207 mm) {{ outline = rect(185 mm, 102 mm, center: [-97.5 mm, 475 mm], corner: 4 mm) }}
 box = extrude(plan, 86 mm, down: true)
 hollow = shell(open: box.right, wall: 2.5 mm)
 sketch intake_plan on box.front {{ window = rect(122 mm, 82 mm, center: [-116 mm, 475 mm], corner: 4 mm) }}
 intake = cut(intake_plan, depth: 4 mm)
 // The cartridge goes in from behind
 sketch door_plan on box.back {{ window = rect(136 mm, 94 mm, center: [116 mm, 475 mm], corner: 2 mm) }}
 door_way = cut(door_plan, depth: 4 mm)
 // This frame seals against the cartridge
 sketch wall_plan on xz(-248 mm) {{ outline = rect(140 mm, 98 mm, center: [-117 mm, 475 mm]) - rect(120 mm, 80 mm, center: [-116 mm, 475 mm]) }}
 {O}''')
part('filter_cartridge','HEPA and carbon cartridge',f'''
 // rough: size of the cartridge slot, choose a filter that fits it
 material "Paper" (density: 220 kg/m3)
 color "#f6f4ec"
 bought
 designation "H13 HEPA filter with an activated carbon layer, about 134 × 92 × 38 mm"
 sketch plan on xz(-210 mm) {{ outline = rect(134 mm, 92 mm, center: [-116 mm, 475 mm]) }}
 body = extrude(plan, 38 mm, down: true)
 // Pleats
 sketch pleat_plan on body.back {{ pleats = repeat(rect(3 mm, 80 mm), at: row(from: [58 mm, 475 mm], to: [174 mm, 475 mm], count: 20)) }}
 pleats = cut(pleat_plan, depth: 14 mm)
 color body.front "#4a4f57"
 {O}''')
part('filter_door','Filter door',f'''
 {pr('ASA',3,30)}
 color "{OR}"
 sketch plan on xz(-293 mm) {{ outline = rect(148 mm, 101 mm, center: [-116 mm, 475 mm], corner: 6 mm) }}
 cover = extrude(plan, 3 mm, down: true)
 sketch plug_plan on cover.front {{ plug = rect(135 mm, 93 mm, center: [-116 mm, 475 mm], corner: 2 mm) - rect(130 mm, 88 mm, center: [-116 mm, 475 mm]) }}
 plug = extrude(plug_plan, 6 mm)
 sketch pull_plan on cover.back {{ pull = rect(40 mm, 8 mm, center: [116 mm, 475 mm], corner: 3 mm) }}
 pull = extrude(pull_plan, 9 mm)
 {O}''')
part('flap_housing','Exhaust housing',f'''
 {pr('ASA',3,20)}
 color "{WH}"
 sketch plan on xz(-207 mm) {{ outline = rect(195 mm, 102 mm, center: [92.5 mm, 475 mm], corner: 4 mm) }}
 box = extrude(plan, 86 mm, down: true)
 hollow = shell(open: box.left, wall: 2.5 mm)
 // Cleaned air goes back to the chamber through here
 sketch return_plan on box.front {{ window = rect(86 mm, 72 mm, center: [119 mm, 475 mm], corner: 4 mm) }}
 return_way = cut(return_plan, depth: 4 mm)
 // Or out of the back through here
 sketch exhaust_plan on box.back {{ slots = repeat(slot(from: [0, 444 mm], to: [0, 506 mm], width: 7 mm), at: row(from: [-158 mm, 0], to: [-80 mm, 0], count: 8)) }}
 exhaust = cut(exhaust_plan, depth: 4 mm)
 shaft_hole = hole(box.bottom, at: [174 mm, -250 mm], d: 7 mm, depth: 4 mm)
 frame pivot = place(origin: [174 mm, 250 mm, 475 mm], z: [0, 0, 1], x: [-1, 0, 0])
 {O}''')
part('filter_flap','Air flap',f'''
 {pr('ASA',4,100)}
 color "{OR}"
 sketch plan on xy(-47 mm) {{ outline = slot(from: [0, 0], to: [97 mm, 0], width: 7 mm, end_width: 3 mm) }}
 flap = extrude(plan, 94 mm)
 // The pin goes in from below once the flap is inside the housing
 pin_hole = hole(flap.bottom, at: [0, 0], d: 5.1 mm, depth: 36 mm)
 frame hub = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])''')
part('servo','Small servo',f'''
 // rough: outline of a common 9 g servo
 material "PA12"
 mass 14 g
 color "#4f78a8"
 bought
 designation "Micro servo, metal gears, 5 V"
 sketch plan on xy(-27 mm) {{ outline = rect(23 mm, 12.2 mm, center: [-5.5 mm, 0], corner: 0.5 mm) }}
 body = extrude(plan, 22.5 mm)
 sketch ears_plan on xy(-11 mm) {{ outline = rect(32.2 mm, 12.2 mm, center: [-5.5 mm, 0]) }}
 ears = extrude(ears_plan, 2.5 mm)
 sketch shaft_plan on body.top {{ shaft = circle(d: 11 mm) }}
 gearbox = extrude(shaft_plan, 3 mm)
 {O}''')
# rack
NOTCH='repeat(rect(41 mm, 41 mm), at: grid(center: [0, 0], count: [2, 2], step: [410 mm, 410 mm]))'
part('ceiling','Chamber ceiling',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on xy(528 mm) {{ outline = rect(408 mm, 408 mm) - {NOTCH} }}
 sheet = extrude(plan, 2 mm)
 // One passage for each spool
 feeds = hole(sheet.top, at: {pts(FE+FD)}, d: 14.6 mm)
 // Tapped, for the TPU extruder bracket
 tpu_screws = hole(sheet.top, at: [[66 mm, 5 mm], [103 mm, 5 mm], [66 mm, -4 mm], [103 mm, -4 mm]], d: 2.5 mm)
 {O}''')
for s,(a_,b_) in {'left':(-185,20),'right':(40,185)}.items():
 part('floor_foam_'+s,f'Floor insulation, {s}',f'''
 // why: keeps the hot chamber from warming the stored filament
 {FOAM}
 color "#dfe2e4"
 made by cut
 sketch plan on xy(530 mm) {{ outline = rect({b_-a_-1} mm, 369 mm, center: [{(a_+b_)/2} mm, 0]) }}
 pad = extrude(plan, 20 mm)
 feeds = hole(pad.top, at: {pts(FE if s=="left" else FD)}, d: 15 mm)
 {O}''')
part('rack_floor','Rack floor',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 param thick = 3 mm in 2..3 mm "Thickness"
 sketch plan on xy(550 mm) {{ outline = rect(409 mm, 499 mm, center: [0, {YC} mm], corner: 1 mm) }}
 sheet = extrude(plan, thick)
 feeds = hole(sheet.top, at: {pts(FE+FD)}, d: 14.6 mm)
 // Tapped holes for the loading guides
 guide_screws = hole(sheet.top, at: {pts([(c,YC+d*31) for c in SX for d in(1,-1)])}, d: 2.5 mm)
 {O}''')
def wall(n,title,L,sides,extra='',mat=SHEET,col=WH,top=660):
 part(n,title,f'''
 {mat}
 color "{col}"
 made by laser then bend
 param width = {L} mm in 300..540 mm "Width"
 // The brim at the top carries the lid seal
 sketch side_view on yz {{ outline = polygon([[0, 531 mm], [-2 mm, 531 mm], [-2 mm, {top-2} mm], [-14 mm, {top-2} mm], [-14 mm, {top} mm], [0, {top} mm]]) }}
 wall = extrude(side_view, width, both: true)
 screws = hole(wall.front.near([0, -2 mm, 600 mm]), at: [[{-sides} mm, 540 mm], [0, 540 mm], [{sides} mm, 540 mm]], d: 3.4 mm)
 {extra}
 frame seats = axis(screws, at: wall.front.near([0, -2 mm, 600 mm]))
 {O}''')
wall('rack_side','Rack side wall',500,225)
wall('rack_front','Rack front wall',414,170)
wall('rack_rear','Rack back wall',432,170,top=804,extra=f'''// The dryer vent comes out here
 sketch vent_plan on xz {{ vent = circle(d: 22 mm, center: [{-DX} mm, 752 mm]) }}
 vent = cut(vent_plan)''')
# ---- hand loading: one twin guide per spool column
part('loading_guide','Loading guide',f'''
 // Stays cool, so PETG is enough
 material "PETG"
 made by print(walls: 4, infill: 30)
 or made by print(process: "SLS"), material "PA12"
 color "#3f7ea6"
 sketch base_plan on xy {{ outline = rect(30 mm, 72 mm, corner: 5 mm) }}
 base = extrude(base_plan, 7 mm)
 sketch tower_plan on xy(7 mm) {{ outline = rect(20 mm, 50 mm, corner: 4 mm) }}
 tower = extrude(tower_plan, 50 mm)
 // The base sits over the two filament passages and holds them down
 passages = hole(base.bottom, at: [[0, -14 mm], [0, 14 mm]], d: 24.8 mm, depth: 4.2 mm)
 bores = hole(tower.top, at: [[0, -14 mm], [0, 14 mm]], d: 2.6 mm)
 // Wide mouths, so the filament finds its own way in
 funnels = chamfer(edges(tower.top, bores.wall), 7 mm)
 floor_screws = hole(base.top.near([0, 31 mm, 7 mm]), at: [[0, 31 mm], [0, -31 mm]], d: 3.4 mm)
 // A slot for a micro switch beside each filament
 sketch switch_plan on yz(10 mm) {{ outline = rect(8 mm, 14 mm, center: [-8.5 mm, 30 mm]) }}
 switch_room = cut(switch_plan, depth: 13 mm)
 other_side = spin(switch_room, count: 2, about: z)
 frame print_bed = place(base.bottom, at: [12 mm, 0])
 {O}''')
part('visor_front','Hood front',f'''
 {PC}
 color "#b9d3dc"
 made by laser
 or made by cnc_router
 sketch plan on xz(212 mm) {{ outline = rect(430 mm, 146 mm, center: [0, 736 mm], corner: 2 mm) }}
 sheet = extrude(plan, 3 mm)
 {O}''')
part('visor_right','Hood right side',f'''
 {PC}
 color "#b9d3dc"
 made by laser
 or made by cnc_router
 sketch plan on yz(212 mm) {{ outline = rect(504 mm, 146 mm, center: [40 mm, 736 mm], corner: 2 mm) }}
 sheet = extrude(plan, 3 mm)
 {O}''')
part('visor_left','Hood left side',f'''
 {PC}
 color "#b9d3dc"
 made by laser
 or made by cnc_router
 sketch plan on yz(-215 mm) {{ outline = rect(504 mm, 146 mm, center: [40 mm, 736 mm], corner: 2 mm) }}
 sheet = extrude(plan, 3 mm)
 {O}''')
part('visor_angle','Hood angle',f'''
 {ALU}
 color "{AL}"
 made by saw then drill
 designation "15 × 15 × 1.5 mm aluminum angle"
 param length = 390 mm in 60..500 mm "Length"
 sketch plan on xy {{ outline = polygon([[0, 0], [15 mm, 0], [15 mm, 1.5 mm], [1.5 mm, 1.5 mm], [1.5 mm, 15 mm], [0, 15 mm]]) }}
 bar = extrude(plan, length)
 {O}''')
part('corner_angle','Corner angle',f'''
 {ALU}
 color "{AL}"
 made by saw then drill
 designation "15 × 15 × 1.5 mm aluminum angle"
 sketch plan on xy(553.5 mm) {{ outline = polygon([[0, 0], [15 mm, 0], [15 mm, 1.5 mm], [1.5 mm, 1.5 mm], [1.5 mm, 15 mm], [0, 15 mm]]) }}
 param length = 246 mm in 60..260 mm "Length"
 bar = extrude(plan, length)
 {O}''')
part('desiccant_tray','Desiccant tray',f'''
 // why: about a quarter of a kilo of silica gel, which can be dried again in the dryer bay
 {pr('PC',3,15)}
 color "{OR}"
 sketch plan on xy {{ outline = rect(180 mm, 50 mm, corner: 8 mm) }}
 body = extrude(plan, 34 mm)
 hollow = shell(open: body.top, wall: 2 mm)
 // Slots smaller than the beads let the air through
 sketch slots_plan on xz {{ slots = repeat(slot(from: [0, 9 mm], to: [0, 27 mm], width: 1.8 mm), at: row(from: [-78 mm, 0], to: [78 mm, 0], count: 32)) }}
 slots = cut(slots_plan)
 frame print_bed = place(body.bottom, at: [0, 0])
 {O}''')
s=open(P+'feedthrough.part.txt').read()
open(P+'tpu_passage.part.txt','w').write(s.replace('Filament passage','TPU passage').replace('// why: polycarbonate','// why: 2.85 mm TPU bypasses the feeder and is pushed through here by hand\n // why: polycarbonate').replace(OR,TEAL).replace('d: 4.4 mm','d: 5 mm'))
LX,LY=438,528
part('lid_seal','Lid seal',f'''
 material "Silicone foam" (density: 500 kg/m3)
 color "#9aa0a6"
 made by cut
 // Under the hood's front and sides
 sketch plan on xy(660 mm) {{ outline = rect(436 mm, 512 mm, center: [0, 38 mm], corner: 1 mm) - rect(416 mm, 512 mm, center: [0, 48 mm]) }}
 strip = extrude(plan, 3 mm)
 // On the back wall
 sketch back_plan on xy(804 mm) {{ outline = rect(432 mm, 16 mm, center: [0, 300 mm]) }}
 back_strip = extrude(back_plan, 5 mm)
 sketch posts_plan on xy(663 mm) {{ posts = rect(7 mm, 3 mm, center: [212.5 mm, 293.5 mm]) + rect(7 mm, 3 mm, center: [-212.5 mm, 293.5 mm]) }}
 posts = extrude(posts_plan, 141 mm)
 {O}''')
HX=150
part('lid','Rack lid',f'''
 {PC}
 color "#9fb4bd"
 made by laser
 or made by cnc_router
 param thick = 3 mm in 2.5..3 mm "Thickness"
 sketch plan on xy(809 mm) {{ outline = rect({LX} mm, {LY} mm, center: [0, {YC} mm], corner: 10 mm) }}
 sheet = extrude(plan, thick)
 hinge_screws = hole(sheet.top, at: [[{-HX-12} mm, 286 mm], [{-HX+12} mm, 286 mm], [{HX-12} mm, 286 mm], [{HX+12} mm, 286 mm]], d: 4.4 mm)
 handle_screws = hole(sheet.top, at: [[-45 mm, -200 mm], [45 mm, -200 mm]], d: 4.4 mm)
 frame hinge = place(origin: [0, 318 mm, 807 mm], z: [-1, 0, 0], x: [0, 1, 0])
 {O}''')
part('lid_handle','Lid handle',f'''
 {pr()}
 color "{OR}"
 // The front lip gives fingers a hold past the lid's edge
 sketch side_view on yz {{ outline = polygon([[-190 mm, 812 mm], [-190 mm, 819 mm], [-228 mm, 819 mm], [-236 mm, 813 mm], [-236 mm, 803 mm], [-226 mm, 803 mm], [-220 mm, 807 mm], [-220 mm, 812 mm]], corner: 1 mm) }}
 grip = extrude(side_view, 130 mm, both: true)
 screws = hole(grip.top, at: [[-45 mm, -200 mm], [45 mm, -200 mm]], d: 4.4 mm)
 frame print_bed = place(grip.right, at: [0, 0])
 {O}''')
part('hinge_leaf','Hinge, lid half',f'''
 {pr('ASA',5,60)}
 color "{OR}"
 sketch side_view on yz {{
  arm = polygon([[276 mm, 812 mm], [318 mm, 812 mm], [318 mm, 818 mm], [276 mm, 818 mm]])
  eye = circle(d: 14 mm, center: [318 mm, 807 mm])
  web = polygon([[311 mm, 807 mm], [325 mm, 807 mm], [318 mm, 818 mm], [311 mm, 818 mm]])
  outline = arm + eye + web }}
 leaf = extrude(side_view, 20 mm, both: true)
 sketch wings_plan on xy(812 mm) {{ wings = rect(44 mm, 20 mm, center: [0, 286 mm], corner: 4 mm) }}
 wings = extrude(wings_plan, 6 mm)
 screws = hole(wings.top, at: [[-12 mm, 286 mm], [12 mm, 286 mm]], d: 4.4 mm)
 pin_hole = hole(leaf.right, at: [318 mm, 807 mm], d: 5.2 mm)
 frame print_bed = place(leaf.right, at: [0, 0])
 {O}''')
part('hinge_base','Hinge, rack half',f'''
 {pr('ASA',5,60)}
 color "{OR}"
 sketch ear_view on yz {{
  ear = polygon([[297 mm, 760 mm], [302 mm, 760 mm], [325 mm, 794 mm], [325 mm, 807 mm], [311 mm, 807 mm], [311 mm, 800.5 mm], [297 mm, 800.5 mm]]) + circle(d: 14 mm, center: [318 mm, 807 mm]) }}
 ears = extrude(ear_view, 46 mm, both: true)
 // Room for the lid half to turn
 sketch gap_view on yz {{ room = rect(40 mm, 40 mm, center: [324 mm, 807 mm]) }}
 gap = cut(gap_view, both: true, depth: 21 mm)
 pin_hole = hole(ears.right, at: [318 mm, 807 mm], d: 5 mm)
 sketch screw_view on xz {{ screws = circle(d: 4.4 mm, center: [-14 mm, 770 mm]) + circle(d: 4.4 mm, center: [14 mm, 770 mm]) }}
 screws = cut(screw_view)
 frame print_bed = place(ears.right, at: [0, 0])
 {O}''')
part('hinge_pin','Hinge pin',f'''
 material "304 stainless"
 bought
 designation "5 mm steel pin, 46 mm"
 sketch plan on yz {{ outline = circle(d: 5 mm, center: [318 mm, 807 mm]) }}
 pin = extrude(plan, 46 mm, both: true)
 {O}''')
# dryer x 30..199, liner 40..189
FXc=114.5
part('dryer_foam','Dryer insulation',f'''
 {FOAM}
 color "#dfe2e4"
 made by cut then glue
 sketch plan on xy(553 mm) {{ outline = rect(169 mm, 459 mm, center: [{FXc} mm, {YC} mm], corner: 2 mm) }}
 block = extrude(plan, 225.5 mm)
 sketch room_plan on block.top {{ room = rect(149.4 mm, 439.4 mm, center: [{FXc} mm, {YC} mm]) }}
 room = cut(room_plan, depth: 215.5 mm)
 feeds = hole(block.bottom, at: {pts([(x,-y) for x,y in FD])}, d: 15 mm)
 vent = hole(block.back, at: [{-DX} mm, 752 mm], d: 21 mm, depth: 12 mm)
 {O}''')
part('dryer_box','Dryer box',f'''
 {SHEET}
 color "{AL}"
 made by laser then bend then "rivet"
 or made by laser then bend then weld
 sketch plan on xy(563 mm) {{ outline = rect(149 mm, 439 mm, center: [{FXc} mm, {YC} mm], corner: 1 mm) }}
 box = extrude(plan, 217 mm)
 hollow = shell(open: box.top, wall: 1.5 mm)
 // The rim covers the foam and carries the inner lid
 sketch rim_plan on xy(778.5 mm) {{ outline = rect(169 mm, 459 mm, center: [{FXc} mm, {YC} mm], corner: 2 mm) - rect(146 mm, 436 mm, center: [{FXc} mm, {YC} mm]) }}
 rim = extrude(rim_plan, 1.5 mm)
 feeds = hole(box.bottom, at: {pts([(x,-y) for x,y in FD])}, d: 14.6 mm)
 vent = hole(box.back, at: [{-DX} mm, 752 mm], d: 20.6 mm, depth: 3 mm)
 // Dry make-up air trickles in here
 bleed = hole(box.back, at: [-158 mm, 600 mm], d: 5 mm, depth: 3 mm)
 {O}''')
part('dryer_baffle','Dryer air wall',f'''
 {SHEET}
 color "{AL}"
 made by laser
 or made by cnc_router
 sketch plan on yz(127.7 mm) {{ outline = rect(435 mm, 212 mm, center: [{YC} mm, 671 mm]) }}
 sheet = extrude(plan, 1.5 mm)
 // Two fans blow through here onto the front spool
 fans = hole(sheet.right, at: [[-130 mm, 690 mm], [-60 mm, 690 mm]], d: 56 mm)
 fan_screws = hole(sheet.right, at: [[-155 mm, 665 mm], [-105 mm, 665 mm], [-155 mm, 715 mm], [-105 mm, 715 mm], [-85 mm, 665 mm], [-35 mm, 665 mm], [-85 mm, 715 mm], [-35 mm, 715 mm]], d: 2.1 mm)
 // Air returns to the heater past the back spool
 sketch return_plan on yz {{ slots = repeat(slot(from: [0, 600 mm], to: [0, 740 mm], width: 10 mm), at: row(from: [150 mm, 0], to: [240 mm, 0], count: 6)) }}
 return_slots = cut(return_plan)
 {O}''')
part('dryer_seal','Dryer lid seal',f'''
 material "Silicone foam" (density: 500 kg/m3)
 color "#9aa0a6"
 made by cut
 sketch plan on xy(780 mm) {{ outline = rect(166 mm, 456 mm, center: [{FXc} mm, {YC} mm]) - rect(148 mm, 438 mm, center: [{FXc} mm, {YC} mm]) }}
 strip = extrude(plan, 3 mm)
 {O}''')
part('dryer_lid','Dryer lid',f'''
 {PC}
 color "#b9d3dc"
 made by laser
 or made by cnc_router
 sketch plan on xy(783 mm) {{ outline = rect(167 mm, 457 mm, center: [{FXc} mm, {YC} mm], corner: 6 mm) }}
 sheet = extrude(plan, 3 mm)
 handle_screws = hole(sheet.top, at: [[{FXc} mm, {YC-40} mm], [{FXc} mm, {YC+40} mm]], d: 3.4 mm)
 // Magnets glued underneath and steel tabs on the rim hold the lid down
 {O}''')
part('dryer_handle','Dryer lid handle',f'''
 {pr('PC')}
 color "{OR}"
 sketch side_view on yz({FXc-10} mm) {{ outer = polygon([[{YC-52} mm, 786 mm], [{YC+52} mm, 786 mm], [{YC+44} mm, 803 mm], [{YC-44} mm, 803 mm]], corner: 3 mm)
  room = polygon([[{YC-28} mm, 785 mm], [{YC+28} mm, 785 mm], [{YC+24} mm, 798 mm], [{YC-24} mm, 798 mm]], corner: 2 mm)
  outline = outer - room }}
 grip = extrude(side_view, 20 mm)
 screws = hole(grip.bottom.near([{FXc} mm, {YC-40} mm, 786 mm]), at: [[{FXc} mm, {-YC-40} mm], [{FXc} mm, {-YC+40} mm]], d: 2.8 mm, depth: 10 mm)
 frame print_bed = place(grip.right, at: [0, 0])
 {O}''')
part('vent_body','Dryer vent',f'''
 {pr('PC')}
 color "{OR}"
 sketch face_plan on xz(-297 mm) {{ outline = circle(d: 46 mm, center: [{DX} mm, 752 mm]) }}
 face_plate = extrude(face_plan, 4 mm, down: true)
 sketch pipe_plan on xz(-300 mm) {{ outline = circle(d: 20 mm, center: [{DX} mm, 752 mm]) }}
 pipe = extrude(pipe_plan, 39 mm)
 // Two quarter openings that the shutter covers
 sketch bore_plan on xz {{ ring_shape = circle(d: 16 mm, center: [{DX} mm, 752 mm]) - circle(d: 5 mm, center: [{DX} mm, 752 mm])
  webs = rect(20 mm, 9 mm, center: [{DX} mm, 752 mm])
  outline = ring_shape - webs }}
 bore = cut(bore_plan)
 // The cage holds the servo and lets the moist air out at the sides
 sketch cage_plan on face_plate.back {{ ring_shape = circle(d: 46 mm, center: [{-DX} mm, 752 mm]) - circle(d: 34 mm, center: [{-DX} mm, 752 mm])
  gaps = rect(60 mm, 18 mm, center: [{-DX} mm, 752 mm])
  outline = ring_shape - gaps }}
 cage = extrude(cage_plan, 7 mm)
 frame pivot = place(origin: [{DX} mm, 301.3 mm, 752 mm], z: [0, 1, 0], x: [1, 0, 0])
 {O}''')
part('vent_cap','Vent servo cap',f'''
 {pr('PC')}
 color "{OR}"
 sketch plan on xy {{ outline = circle(d: 46 mm) - rect(23.6 mm, 12.8 mm, center: [5.5 mm, 0]) }}
 cap = extrude(plan, 6 mm)
 {O}''')
s=open(P+'vent_shutter.part.txt').read(); i=s.index(' sketch arm_plan'); k=s.index(' frame hub')
open(P+'vent_shutter.part.txt','w').write(s[:i]+' // The servo turns this spigot\n sketch arm_plan on disc.top { spigot = circle(d: 8 mm) }\n spigot = extrude(arm_plan, 2.5 mm)\n'+s[k:])

part('foot','Rubber foot',f'''
 material "Rubber" (density: 1200 kg/m3)
 color "#3c4148"
 bought
 designation "Rubber foot, 38 mm, M5 screw"
 sketch plan on xy {{ outline = circle(d: 38 mm) }}
 pad = extrude(plan, 16 mm, down: true, draft: 6 deg)
 {O}''')
# ================= assembly
A=[]; a=A.append; jn=0
def fr(n,o,z='[0, 0, 1]',x='[1, 0, 0]'): a(f' frame {n} = place(origin: [{", ".join(str(round(v,3))+" mm" if v else "0" for v in o)}], z: {z}, x: {x})')
def j(f,p,extra=', same_way: true'):
 global jn; jn+=1; a(f' joint j{jn} = fixed({f}, {p}{extra})')
def single(use,file=None,params='',at='world',mirror=''):
 a(f' use {use} = part("{file or use}.part"{params})'); j(at,use+'.o')
def bars(n,file,L,items):
 a(f' use {n} = part("{file}.part", length: {L} mm, copies: {len(items)})')
 for i,(o,d) in enumerate(items):
  z,x={'x':('[1, 0, 0]','[0, 0, 1]'),'y':('[0, 1, 0]','[0, 0, 1]'),'z':('[0, 0, 1]','[1, 0, 0]')}[d]
  fr(f'{n}_{i}',o,z,x); j(f'{n}_{i}',f'{n}[{i}].o')
C4=[(195,195),(-195,195),(-195,-195),(195,-195)]
a('// The existing 250 mm Voron 2.4 with the YUDX tool changer. These parts are simplified.')
bars('uprights','voron_bar',430,[((x,y,0),'z') for x,y in C4])
bars('voron_beams','voron_bar',370,[it for z in(10,420) for it in(((-185,-195,z),'x'),((-185,195,z),'x'),((-195,-185,z),'y'),((195,-185,z),'y'))]+[((-185,-155,296),'x')])
a('// why: the rack makes the printer tall, so longer base rails and wide feet resist tipping')
bars('base_rails','rack_bar',500,[((-190,-205,-68),'y'),((190,-205,-68),'y')])
a(' use feet = part("foot.part", copies: 4)')
for i,(x,y) in enumerate(((-190,-180),(190,-180),(190,270),(-190,270))): fr(f'foot_{i}',(x,y,-78)); j(f'foot_{i}',f'feet[{i}].o')
for s in('voron_base','voron_bed','voron_gantry','yudx_head'): single(s)
a(' use docks = part("yudx_dock.part", copies: 6)\n use tools = part("yudx_tool.part", copies: 5)')
for i in range(6):
 x=-110+44*i; fr(f'dock_{i}',(x,-135,200)); fr(f'tool_{i}',(x,-112,210)); j(f'dock_{i}',f'docks[{i}].o')
 if i<5: j(f'tool_{i}',f'tools[{i}].o')
a('// T5: soft TPU, 2.85 mm')
for n in('tpu_front','tpu_back','tpu_sink','tpu_block','tpu_nozzle','tpu_heater'): single(n,at='tool_5')
a(' use right_door = part("voron_door.part")\n use left_door = part("voron_door.part", mirror: yz)')
fr('right_hinge',(192.7,-205,215)); fr('left_hinge',(-192.7,-205,215),'[0, 0, 1]','[-1, 0, 0]')
a(' joint right_door_swing = revolute(right_hinge, right_door.hinge, same_way: true, limit: 0..110 deg, at: 0 deg)')
a(' joint left_door_swing = revolute(left_hinge, left_door.hinge, same_way: true, limit: -110..0 deg, at: 0 deg)')
def pair(n,file):
 a(f' use right_{n} = part("{file}.part")\n use left_{n} = part("{file}.part", mirror: yz)'); 
 j('world',f'right_{n}.o'); fr(f'left_{n}_seat',(0,0,0),'[0, 0, 1]','[-1, 0, 0]'); j(f'left_{n}_seat',f'left_{n}.o')
pair('window','voron_window')
a('// The heated chamber'); pair('pad','side_insulation')
for s in('chamber_back','back_insulation','heater_duct','heater_jacket','psu_box'): single(s)
a('// The poop chute, its bin and the nozzle wiper'); fr('chute_at',(117,0,0)); fr('bin_at',(117,0,0),'[0, 1, 0]')
for s in('chute','chute_stand','chute_hood'): single(s,at='chute_at')
a(' use waste_bin = part("waste_bin.part")\n joint bin_slide = prismatic(bin_at, waste_bin.slide, same_way: true, limit: 0..150 mm, at: 0 mm)')
fr('wiper_at',(69,134.2,52)); single('wiper',at='wiper_at')
a(' use shelves = part("ptc_shelf.part", deep: 71 mm, copies: 2)\n use chamber_heaters = part("ptc.part", copies: 2)')
for i,z in enumerate((205,150)):
 fr(f'shelf_{i}',(CX,245.6,z)); fr(f'ptc_{i}',(CX,245.6,z+1.5)); j(f'shelf_{i}',f'shelves[{i}].o'); j(f'ptc_{i}',f'chamber_heaters[{i}].o')
a(' use chamber_fan = part("fan.part", size: 120 mm, thick: 38 mm, pitch: 105 mm)'); fr('chamber_fan_seat',(CX,207,325),'[0, 1, 0]'); j('chamber_fan_seat','chamber_fan.o')
a('// The riser gives the filament tubes room to loop')
bars('riser_posts','rack_bar',100,[((x,y,430),'z') for x,y in C4])
bars('rack_rails','rack_bar',500,[((-195,-205,540),'y'),((195,-205,540),'y')])
bars('rack_beams','rack_bar',370,[((-185,-195,540),'x'),((-185,195,540),'x'),((-185,285,540),'x'),((30,-185,540),'y')])
R={'front':'[1, 0, 0]','right':'[0, 1, 0]','left':'[0, -1, 0]','back':'[-1, 0, 0]'}
a(' use riser_panels = part("riser_panel.part", copies: 3)')
for i,s in enumerate(('front','right','left')): fr(f'riser_{s}',(0,0,0),'[0, 0, 1]',R[s]); j(f'riser_{s}',f'riser_panels[{i}].o')
fr('riser_rear',(0,0,0),'[0, 0, 1]',R['back']); single('riser_back',at='riser_rear')
for i in range(3): a(f' use riser_screws_{i} = part("m3_screw.part", copies: 4)'); j(f'riser_panels[{i}].seats',f'riser_screws_{i}.seat')
a(' use riser_screws_3 = part("m3_screw.part", copies: 4)'); j('riser_back.seats','riser_screws_3.seat')
a('// The HEPA and carbon filter')
for s in('filter_housing','filter_cartridge','filter_door','flap_housing'): single(s)
a(' use filter_fan = part("fan.part", size: 80 mm, thick: 38 mm, pitch: 71.5 mm)'); fr('filter_fan_seat',(-46,250,475),'[1, 0, 0]','[0, 1, 0]'); j('filter_fan_seat','filter_fan.o')
a(' use air_flap = part("filter_flap.part")\n joint flap = revolute(flap_housing.pivot, air_flap.hub, same_way: true, limit: -21..21 deg, at: -21 deg)')
a(' use flap_pin = part("flap_pin.part")'); j('air_flap.hub','flap_pin.o'); a(' use flap_servo = part("servo.part")'); fr('flap_servo_seat',(174,250,422),'[0, 0, 1]'); j('flap_servo_seat','flap_servo.o')
a('// The rack body')
for s in('ceiling','floor_foam_left','floor_foam_right','rack_floor'): single(s)
fr('front_at',(0,-205,0)); single('rack_front',at='front_at'); fr('rear_at',(0,295,0),'[0, 0, 1]',R['back']); single('rack_rear',at='rear_at')
a(' use rack_sides = part("rack_side.part", copies: 2)'); fr('side_r',(205,YC,0),'[0, 0, 1]',R['right']); fr('side_l',(-205,YC,0),'[0, 0, 1]',R['left']); j('side_r','rack_sides[0].o'); j('side_l','rack_sides[1].o')
for k,p in enumerate(('rack_front','rack_rear','rack_sides[0]','rack_sides[1]')): a(f' use wall_screws_{k} = part("m3_screw.part", copies: 3)'); j(p+'.seats',f'wall_screws_{k}.seat')
a(' use front_angles = part("corner_angle.part", length: 104 mm, copies: 2)\n use rear_angles = part("corner_angle.part", length: 246 mm, copies: 2)')
for i,(x,y,d) in enumerate(((-205,-205,'[1, 0, 0]'),(205,-205,'[0, 1, 0]'),(205,295,'[-1, 0, 0]'),(-205,295,'[0, -1, 0]'))): fr(f'angle_{i}',(x,y,0),'[0, 0, 1]',d); j(f'angle_{i}',(f'front_angles[{i}].o' if i<2 else f'rear_angles[{i-2}].o'))
a('// Eight spools: six in dry storage and two in the dryer')
a(' use passages = part("feedthrough.part", length: 34 mm, copies: 6)')
for i,(x,y) in enumerate(FE): fr(f'feed_{i}',(x,y,553)); j(f'feed_{i}',f'passages[{i}].o')
fr('feed_7',(DX,FD[1][1],564.5)); fr('feed_8',(DX,FD[0][1],564.5))
single('dryer_passage','feedthrough',', length: 45.5 mm',at='feed_7'); single('tpu_passage','tpu_passage',', length: 45.5 mm',at='feed_8')
a('// The TPU tool has its own extruder')
for n in('tpu_mount','tpu_extruder'): single(n)
a('// Hand loading for bays 1 to 6')
a(' use loading_guides = part("loading_guide.part", copies: 3)')
for c,x in enumerate(SX): fr(f'guide_{c}',(x,YC,553)); j(f'guide_{c}',f'loading_guides[{c}].o')
ns=0; a(' use saddles = part("saddle.part", copies: 4)\n use dryer_saddles = part("dryer_saddle.part", copies: 4)')
for(x0,x1,z) in((-202,30,553),(41.6,127.6,564.5)):
 for y in(YC-113,YC+113):
  for x,d in((x0,'[1, 0, 0]'),(x1,'[-1, 0, 0]')): fr(f'saddle_{ns}',(x,y,z),'[0, 0, 1]',d); j(f'saddle_{ns}',f'saddles[{ns}].o' if ns<4 else f'dryer_saddles[{ns-4}].o'); ns+=1
a(' use axles = part("axle.part", length: 228 mm, copies: 4)\n use dryer_axles = part("axle.part", length: 82 mm, copies: 4)\n use rollers = part("roller.part", copies: 12)\n use dryer_rollers = part("dryer_roller.part", copies: 4)')
k=r=b=0
cols=[(x,569) for x in SX]+[(DX,580.5)]
for y in(YC-113,YC+113):
 for s in(-55,55):
  fr(f'axle_{k}',(-200,y+s,569)); j(f'axle_{k}',f'axles[{k}].o')
  fr(f'daxle_{k}',(43.6,y+s,580.5)); j(f'daxle_{k}',f'dryer_axles[{k}].o'); k+=1
  for x,z in cols:
   fr(f'roller_{r}',(x,y+s,z)); j(f'roller_{r}',f'rollers[{r-r//4}].o' if r%4<3 else f'dryer_rollers[{r//4}].o'); r+=1
sc=math.sqrt(111**2-55**2)+.05
for n in SP: 
 if n not in('orange','blue','green','white','yellow'): continue
order=[('orange',0,-1),('white',1,-1),('green',2,-1),('yellow',3,-1),('blue',0,1),('orange',1,1),('white',2,1),('green',3,1)]
from collections import Counter
cn=Counter(o[0] for o in order); seen=Counter()
for n in cn: a(f' use {n}_spools = part("spool_{n}.part", copies: {cn[n]})' if cn[n]>1 else f' use {n}_spools = part("spool_{n}.part")')
for n,c,s in order:
 i=seen[n]; seen[n]+=1; x,z=cols[c]; fr(f'{n}_{i}',(x,YC+113*s,z+sc)); j(f'{n}_{i}',f'{n}_spools'+(f'[{i}]' if cn[n]>1 else '')+'.o')
a(' use desiccant = part("desiccant_tray.part", copies: 2)')
for i,y in enumerate((-172,262)): fr(f'tray_{i}',(-86,y,553)); j(f'tray_{i}',f'desiccant[{i}].o')
a('// The two-spool dryer')
for s in('dryer_foam','dryer_box','dryer_baffle'): single(s)
a(' use dryer_shelf = part("ptc_shelf.part", wide: 175 mm, deep: 52 mm)'); fr('dryer_shelf_seat',(157,25,671),'[0, -1, 0]','[0, 0, 1]'); j('dryer_shelf_seat','dryer_shelf.o')
a(' use dryer_heater = part("ptc.part")'); fr('dryer_heater_seat',(157,23.5,671),'[0, -1, 0]','[0, 0, 1]'); j('dryer_heater_seat','dryer_heater.o')
a(' use dryer_fans = part("fan.part", size: 60 mm, thick: 25 mm, pitch: 50 mm, copies: 2)')
for i,y in enumerate((-130,-60)): fr(f'dfan_{i}',(129.2,y,690),'[1, 0, 0]','[0, 1, 0]'); j(f'dfan_{i}',f'dryer_fans[{i}].o')
a(' use thermostats = part("thermostat.part", copies: 2)'); fr('stat_0',(CX,281.5,95),'[0, -1, 0]'); fr('stat_1',(187.5,-10,740),'[-1, 0, 0]','[0, 1, 0]'); j('stat_0','thermostats[0].o'); j('stat_1','thermostats[1].o')
single('vent_body')
a(' use shutter = part("vent_shutter.part")\n joint vent = revolute(vent_body.pivot, shutter.hub, same_way: true, limit: 0..90 deg, at: 90 deg)')
fr('vent_cap_seat',(DX,308,752),'[0, 1, 0]'); single('vent_cap',at='vent_cap_seat')
fr('vent_servo_seat',(DX,307,752),'[0, -1, 0]','[-1, 0, 0]'); a(' use vent_servo = part("servo.part")'); j('vent_servo_seat','vent_servo.o')
single('dryer_seal')
a(' use dryer_lid = part("dryer_lid.part")\n frame dryer_lid_seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n joint dryer_lid_lift = prismatic(dryer_lid_seat, dryer_lid.o, same_way: true, limit: 0..260 mm, at: 0 mm)')
a(' use dryer_handle = part("dryer_handle.part")'); j('dryer_lid.o','dryer_handle.o')
a('// The lid'); single('lid_seal')
a(' use lid = part("lid.part")\n frame lid_hinge = place(origin: [0, 318 mm, 807 mm], z: [-1, 0, 0], x: [0, 1, 0])\n joint lid_swing = revolute(lid_hinge, lid.hinge, same_way: true, limit: 0..105 deg, at: 0 deg)')
a('// The hood lifts with the lid, so the spools stand clear of the walls')
for s in('visor_front','visor_right','visor_left'): a(f' use {s} = part("{s}.part")'); j('lid.o',s+'.o')
def hang(n,file,L,at,z,x): a(f' use {n} = part("{file}.part", length: {L} mm)\n joint hang_{n} = fixed(lid.o, {n}.o, same_way: true, offset_a: place(origin: [{at[0]} mm, {at[1]} mm, {at[2]} mm], z: {z}, x: {x}))')
hang('hood_angle_front','visor_angle',390,(-195,-212,809),'[1, 0, 0]','[0, 0, -1]')
hang('hood_angle_right','visor_angle',470,(212,-195,809),'[0, 1, 0]','[0, 0, -1]')
hang('hood_angle_left','visor_angle',470,(-212,-195,809),'[0, 1, 0]','[1, 0, 0]')
hang('hood_corner_right','visor_angle',126,(212,-212,663),'[0, 0, 1]','[0, 1, 0]')
hang('hood_corner_left','visor_angle',126,(-212,-212,663),'[0, 0, 1]','[1, 0, 0]')
a(' use lid_handle = part("lid_handle.part")'); j('lid.o','lid_handle.o')
a(' use hinge_leaves = part("hinge_leaf.part", copies: 2)\n use hinge_bases = part("hinge_base.part", copies: 2)\n use hinge_pins = part("hinge_pin.part", copies: 2)')
for i,x in enumerate((-HX,HX)):
 fr(f'hb_{i}',(x,0,0)); j(f'hb_{i}',f'hinge_bases[{i}].o'); j(f'hb_{i}',f'hinge_pins[{i}].o')
 a(f' joint leaf_{i} = fixed(lid.o, hinge_leaves[{i}].o, same_way: true, offset_a: place(origin: [{x} mm, 0, 0], z: [0, 0, 1]))')
a(' pose open = [lid_swing: 100 deg, right_door_swing: 95 deg, left_door_swing: -95 deg]')
a(' pose exhaust = [flap: 21 deg]')
w('main.asm','assembly "YUDX with heated chamber and drying rack" {\n'+'\n'.join(A)+'\n}')

part('roller','Spool roller',f'''
 {pr('PC',4,30)}
 color "#d9dcdf"
 // Turns straight on the 8 mm rod, so it needs no ball bearings
 sketch plan on yz {{ outline = circle(d: 22 mm) }}
 sleeve = extrude(plan, 32 mm, both: true)
 bore = hole(sleeve.right, at: [0, 0], d: 8.6 mm)
 frame print_bed = place(sleeve.right, at: [0, 0])
 {O}''')
# ---- plastics: cool parts stay PETG, hot-zone parts start in PETG and get reprinted in ASA
import re
def rd(n): return open(P+n+'.part.txt').read()
def wr(n,t): open(P+n+'.part.txt','w').write(t)
for n,t0,t1 in(('saddle','Roller saddle','Dryer roller saddle'),('roller','Spool roller','Dryer spool roller')):
    wr('dryer_'+n,re.sub(r'color "#\w+"',f'color "{OR}"',rd(n).replace(t0,t1),count=1))
for n in('saddle','roller','lid_handle','hinge_base','hinge_leaf'):
    t=re.sub(r'\n or made by print\([^\n]*material "ASA"','',rd(n)); wr(n,re.sub(r'color "#\w+"','color "#3f7ea6"',t,count=1))
for f in glob.glob(P+'*.part.txt'):
    t=open(f).read()
    if 'made by print' in t:
        t=re.sub(r'// why: polycarbonate[^\n]*','// why: reprint this in ASA before you raise the temperature limits' if 'material "ASA"' in t else '// Stays cool, so PETG is enough',t); open(f,'w').write(t)
t=rd('waste_bin').replace('frame o =','frame slide = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])\n frame o ='); wr('waste_bin',t)

# ---- edits the person made on the page: keep them
t=rd('servo'); wr('vent_servo',t.replace('part "Small servo"','part "Small vent servo"')); wr('servo',t.rstrip()[:-1].rstrip()+'\n  push_1 = offset(body.back, by: 20 mm)\n}\n')
m=open(P+'main.asm.txt').read(); a0='fixed(world, filter_door.o, same_way: true)'; assert m.count(a0)==1
assert m.count('use vent_servo = part("servo.part")')==1; m=m.replace('use vent_servo = part("servo.part")','use vent_servo = part("vent_servo.part")')
open(P+'main.asm.txt','w').write(m.replace(a0,'fixed(world, filter_door.o, same_way: true, offset_a: place(origin: [0, 6 mm, 0], z: [0, 0, 1], x: [1, 0, 0]))'))
