import json
P='/home/user/1906d048-dd97-4efd-a43c-f2844882a250/project/'
F=lambda *n:[x+'.part' for x in n]
def mv(add,on,fr,**k): return {"add":add,"on":on,"from":fr,**k}
pr=F('loading_guide','lid_handle','hinge_base','hinge_leaf','saddle','roller','desiccant_tray','feedthrough')
b={"title":"Low-cost rack","about":"The rack alone: store and hand-load six spools, no heaters","show":"build","format":"4.160",
"buy":[
 {"name":"{material} filament","parts":pr,"note":"About 600 g with this version's quantities, for: {parts}. One 1 kg spool is enough.","inputs":["material = PETG"]},
 {"name":"M3 and M4 screws, nuts, T-nuts and 3.2 mm rivets","note":"M4 × 12 for saddles, hinges, handle and floor. M3 × 10 for walls, guides and hood."},
 {"name":"2020 corner bracket with M5 × 10 screws and T-nuts","count":16},
 {"name":"Micro switch, D2F size","count":5,"note":"Optional. They tell the screen that filament is loaded."},
 {"name":"PTFE tube, 2 mm bore, 4 mm outside","note":"About 1 m for each tool"},
 {"name":"Tube fitting, M10 thread, 4 mm tube","count":6},
 {"name":"Orange silica gel","count":1,"note":"500 g"},
 {"name":"Aluminum foil tape","count":1},
 {"name":"Furniture wall strap","count":1}],
"tools":["Hex keys","Screwdriver","Hacksaw and file","Drill and bits","Rivet gun"],
"inputs":[],
"before":[{"title":"Know what this version leaves out","note":"No chamber heater, dryer, filter, chute, ceiling or riser panels. Do not order those parts.\nIt keeps dry filament dry, but it can't dry a damp spool.\nEach part you make here also fits the full version later."}],
"making":[
 {"parts":pr,"steps":[{"title":"Print the plastic parts","note":"PETG.\nMake 3 loading guides, 6 filament passages, 4 saddles, 12 rollers, 2 hinge bases, 2 hinge leaves, 2 desiccant trays and 1 lid handle.","do":{"tool":"printer_3d"}}]},
 {"parts":F('rack_front','rack_rear','rack_side'),"steps":[{"title":"Have the wall sheets cut","note":"Send a sheet metal shop the STEP files. File every edge smooth before you handle it.","do":{"tool":"laser_cutter"}},{"title":"Have the wall sheets bent","do":{"tool":"press_brake"}}]},
 {"parts":F('corner_angle','visor_angle'),"steps":[{"title":"Saw the corner angles","do":{"tool":"hacksaw","in":"vise","on":"ends"}},{"title":"Drill the rivet holes","note":"3.3 mm, through the wall and angle together during assembly.","do":{"tool":"drill","on":"all"}}]}],
"flexible":["rollers"],
"steps":[
 {"title":"Start from the finished printer","note":"The 250 mm Voron 2.4 with the YUDX must already work.","moves":[mv("voron_bed","voron_base","+z"),mv("uprights","voron_base","+z")]+[mv(f"voron_beams[{i}]","uprights",d) for i,d in enumerate(("-y","+y","-x","+x","-y","+y","-x","+x"))]+[mv("voron_gantry","uprights","+z"),mv("yudx_head","voron_gantry","-y"),mv("docks","voron_gantry","+z"),mv("tools","docks","+z"),mv("voron_beams[8]","uprights","-y")]},
 {"title":"Bolt on the base rails","note":"Do this before anything goes on top. The rack makes the printer top-heavy, and these rails are meant to keep it from tipping.\nTwo people lift it.","moves":[mv("base_rails","voron_base","-z"),mv("feet","base_rails","-z",by="screw")]},
 {"title":"Raise the rack frame","note":"Two corner brackets on each post.\nLeave the space under the rack open, so that the printer stays cool for PLA.","moves":[mv("riser_posts","uprights","+z"),mv("rack_rails","riser_posts","+z"),mv("rack_beams","rack_rails","+z")]},
 {"title":"Bolt down the rack floor","note":"M4 screws into T-nuts at all four corners and along each beam.\nCover the two holes on the right with foil tape. They are for the dryer.","moves":[mv("rack_floor","rack_rails","+z")]},
 {"title":"Build the rack walls","note":"Cover the opening for the dryer vent in the rear wall with foil tape.","moves":[mv("rack_front","rack_floor","-y"),mv("rack_rear","rack_floor","+y"),mv("rack_sides[0]","rack_floor","+x"),mv("rack_sides[1]","rack_floor","-x"),mv(["front_angles","rear_angles"],"rack_floor","+z")]},
 {"title":"Screw the walls to the frame","moves":[mv("wall_screws_0","rack_front","-y",by="screw"),mv("wall_screws_1","rack_rear","+y",by="screw"),mv("wall_screws_2","rack_sides[0]","+x",by="screw"),mv("wall_screws_3","rack_sides[1]","-x",by="screw")]},
 {"title":"Strap it to the wall","note":"Fix the strap from the rear rack beam to a stud or masonry. Do this before you load any spools.","show":["rack_beams"]},
 {"title":"Fit the filament passages","note":"Thread a tube fitting into each from below, and run a PTFE tube to each tool.","moves":[mv("passages","rack_floor","+z")]},
 {"title":"Fit the loading guides","note":"Two M3 × 10 screws each. Each guide holds two passages down.\nIf you use the micro switches, glue one into each slot with its button just into the filament hole.","moves":[mv(f"loading_guides[{c}]","rack_floor","+z") for c in range(3)]},
 {"title":"Screw down the saddles","moves":[mv("saddles","rack_floor","+z")]},
 {"title":"Drop in the rollers","note":"Thread the rollers onto the axles first.","moves":[mv("rollers","axles","+x"),mv("axles","saddles","+z")]},
 {"title":"Fill the desiccant trays","note":"Dry the beads again when they lose their orange color.","moves":[mv("desiccant","rack_floor","+z")]},
 {"title":"Build the hood","note":"The clear front and sides lift with the lid.\nJoin the sheets to the angles with M3 screws and nuts, every 100 mm.","moves":[mv("hood_angle_front","lid","-z"),mv(["hood_angle_right","hood_angle_left"],"lid","-z"),mv("visor_front","hood_angle_front","-y"),mv("visor_right","hood_angle_right","+x"),mv("visor_left","hood_angle_left","-x"),mv(["hood_corner_right","hood_corner_left"],"visor_front","-z")]},
 {"title":"Put the spools in","note":"Load the two rows evenly, and check that each spool turns freely.","moves":[mv(["orange_spools","white_spools","blue_spools","green_spools[0]"],"rollers","+z")]},
 {"title":"Hinge the hood on","note":"It opens to 105°, so it should stay open by itself. Don't lean on it.","moves":[mv("lid_seal","rack_sides[0]","+z",glue=True),mv("hinge_bases","rack_rear","+y"),mv("lid","lid_seal","+z"),mv("hinge_leaves","lid","+z"),mv("hinge_pins","hinge_leaves","+x",by="press"),mv("lid_handle","lid","-y")]},
 {"title":"Load a filament","note":"Cut the tip at an angle and straighten the last 10 cm.\nPush it into the funnel by hand until it stops.\nTo unload, start Unload on the screen. It heats the nozzle and pulls the tip back, then you pull the filament out here.","show":["loading_guides"]}]}
json.dump(b,open(P+'low_cost_rack.tab.txt','w'),indent=1,ensure_ascii=False)

w={"title":"Explore warmup","about":"Estimate how long the chamber takes to get hot","show":"model","format":"4.160",
"headline":"About {round(minutes / 1 min) * 1 min as time} to {goal as temperature}",
"note":"A simple estimate, not a measurement. Real leaks and heaters will differ.",
"look":[0.9,0.9,0.45],
"hide":["orange_spools","white_spools","blue_spools","green_spools","yellow_spools"],
"faint":["rest"],
"let":{
 "sides":"2 * 383 mm * 403 mm","door":"383 mm * 403 mm","roof":"408 mm * 408 mm","deck":"369 mm * 369 mm",
 "film":"0.25 m2·K/W","sheet":"0.015 m2·K/W",
 "pad_r":"side_insulation.thick / (0.036 W/m/K)",
 "loss_door":"door / (film + sheet)",
 "loss_pads":"sides / (film + sheet + pad_r) + door / (film + 12 mm / (0.036 W/m/K))",
 "loss_roof":"roof / (film + 20 mm / (0.036 W/m/K))",
 "loss_deck":"deck / (film + sheet)",
 "loss_leaks":"0.8 W/K",
 "loss":"loss_door + loss_pads + loss_roof + loss_deck + loss_leaks",
 "store":"metal * 900 J/kg/K + 1.5 kJ/K",
 "power":"heaters + bed",
 "rise":"power / loss",
 "need":"goal - room",
 "reaches":"rise - need",
 "tau":"store / loss",
 "minutes":"if(rise > need, -tau * ln(1 - need / rise))",
 "top":"room + rise"},
"rows":[
 {"name":"Target","slider":"goal","range":["40 °C","65 °C"],"start":"45 °C","step":"1 K","shownAs":"temperature","note":"Stay at 45 °C or less until the parts near the heat are reprinted in ASA."},
 {"name":"Room","slider":"room","range":["10 °C","38 °C"],"start":"28 °C","step":"1 K","shownAs":"temperature"},
 {"name":"Two heaters","slider":"heaters","range":["150 W","300 W"],"start":"270 W","step":"10 W","shownAs":"power","parts":["chamber_heaters"],"color":"orange","label":True,"note":"Rated 300 W together. This type gives less as it warms up, so 270 W is a guess."},
 {"name":"Heat from the bed","slider":"bed","range":["0 W","150 W"],"start":"60 W","step":"10 W","shownAs":"power","parts":["voron_bed"],"color":"red","label":True,"note":"What a hot bed gives to the air. A guess: more at 100 °C, about nothing when it is off."},
 {"name":"Metal to warm up","slider":"metal","range":["3 kg","15 kg"],"start":"8 kg","step":"1 kg","shownAs":"mass","note":"Frame, gantry and back panel. A guess, and the one that changes the time most."},
 {"name":"Over the PETG limit by","value":"{max(goal - 45 °C, 0 K) as temperatureChange}","warn":"(goal - 45 °C) / 1 K","note":"Above 45 °C, print the orange and teal parts in ASA first."},
 {"name":"Heat to hold it there","value":"{loss * need as power}","note":"The heaters should run only part of the time once it is warm."},
 {"name":"Lost through the doors","parts":["right_door","left_door"],"color":"blue","value":"{loss_door * need as power}","note":"The doors have no insulation."},
 {"name":"Lost through insulated walls","parts":["right_pad","left_pad","back_insulation","floor_foam_left","floor_foam_right"],"color":"green","value":"{(loss_pads + loss_roof) * need as power}"},
 {"name":"Lost below and by leaks","value":"{(loss_deck + loss_leaks) * need as power}"}],
"charts":[{"name":"Chamber temperature","shownAs":"temperature","x":"clock","label":"Time","range":["0 s","60 min"],"xShownAs":"time","yrange":["10 °C","80 °C"],
 "lines":[{"name":"Chamber","y":"min(room + rise * (1 - exp(-clock / tau)), goal)"},{"name":"Target","y":"goal","dashed":True}]}]}
json.dump(w,open(P+'explore_warmup.tab.txt','w'),indent=1,ensure_ascii=False)
d=json.load(open(P+'design.json'))
d['suggest']=[{"title":"Explore drying","about":"Estimate hours to dry a spool"}]
s=json.dumps(d,ensure_ascii=False); open(P+'design.json','w').write(s)
json.dump({"title":"Add two tabs","reason":""},open(P+'change.json','w'))
import os,re,copy
if os.path.exists(P+'low_cost_rack.tab.txt'): os.remove(P+'low_cost_rack.tab.txt')
src=json.load(open(P+'build_it.tab.txt')); S={s['title']:s for s in src['steps']}; used=set()
def T(stage,title,**k):
    used.add(title); s=copy.deepcopy(S[title]); s['title']=f"{stage}: {title[0].lower()+title[1:] if not title.startswith(('TPU',)) else title}"; s.update(k); return s
def moves(title,keep): 
    return [m for m in S[title]['moves'] if keep(m)]
first=T("1 Printer","Start from the finished Voron",note="Stage 1 is the 250 mm Voron 2.4 with the YUDX and two tools.\nBuild it and print with it before you spend money on the other stages.\nAll six docks are drawn here, but you need only two now. Fit each of the others with its tool.\nLeave the back open for now, or close it with corrugated plastic.")
mm=[]
for m in first['moves']:
    if m['add']=='docks': mm.append(m)
    elif m['add']=='tools': mm+=[mv(f'tools[{i}]','docks','+z') for i in (0,1)]
    else: mm.append(m)
first['moves']=mm
SIDES=T("1 Printer","Hang the doors and side panels"); SIDES["title"]="1 Printer: fit the side panels"; SIDES["note"]="The doors can go on now too. They are drawn near the end, because more tools go in through the front."; dm=SIDES["moves"]; SIDES["moves"]=[m for m in dm if m["add"]!=["right_door","left_door"]]; DOORS={"title":"Hang the doors","note":"Do this in stage 1 if you like. They must be on before you heat the chamber.","moves":[m for m in dm if m["add"]==["right_door","left_door"]]}
O=[first,SIDES,
*[T("2 Rack",x) for x in ["Bolt on the base rails","Raise the riser"]],
T("2 Rack","Fit the ceiling and floor foam",note="Fit these now, because they can't go in once the rack is on top.\nCover the two holes on the right with foil tape until you add the dryer.\nFor PLA, print with the front doors open."),
*[T("2 Rack",x) for x in ["Bolt down the rack floor","Build the rack walls","Screw the walls to the frame","Strap it to the wall"]],
]
p=T("2 Rack","Fit the filament passages",note="Thread a tube fitting into each from below, and run a tube to each tool."); p['moves']=[mv("passages","rack_floor","+z")]; O.append(p)
O.append(T("2 Rack","Fit the loading guides"))
p=T("2 Rack","Screw down the saddles"); p['moves']=[mv("saddles","rack_floor","+z")]; O.append(p)
p=T("2 Rack","Drop in the rollers"); p['moves']=[mv("rollers","axles","+x"),mv("axles","saddles","+z")]; O.append(p)
O.append(T("2 Rack","Fill the desiccant trays"))
p=T("2 Rack","Try the spools in place",note="Load the two rows evenly, and check that each one turns freely.\nThe rack keeps dry filament dry. It can't dry a damp spool until you add the dryer.\nThen go to the two Hood steps and fit the hood now."); p["title"]="2 Rack: put six spools in"; p['moves']=[mv(["orange_spools","white_spools","blue_spools","green_spools[0]"],"rollers","+z")]; O.append(p)
HOOD=[T("Hood","Build the hood"),T("Hood","Hinge the hood on")]; HOOD[0]["note"]="Do this in stage 2, as soon as the rack stands. It is drawn here because the dryer goes in from above, through the open hood.\nJoin the sheets to the angles with M3 screws and nuts, every 100 mm."
O+=[T("3 Chute",x) for x in ["Set the chute on its stand","Press the wiper into its seat","Fit the back panel"]]
INS=copy.deepcopy(S["Insulate the back"]); INS.update(title="3 Chute: glue on the back insulation",note="It is needed only for the heated chamber, but it can't go in once the filter is on.",moves=[INS["moves"][0]]); O.append(INS)
O+=[T("3 Chute",x) for x in ["Screw the bin rail on","Slide in the waste bin"]]
O+=[T("4 Filter",x) for x in ["Assemble the filter box","Slide in the filter cartridge","Screw on the riser panels"]]
O+=[T("5 Heat",x) for x in ["Hang the 24 V supply box","Glue on the side insulation","Fix the chamber fan","Mount the two heaters","Fit the duct thermostat","Close the duct"]]
p=T("5 Heat","Insulate the back"); p["title"]="5 Heat: insulate the duct"; p["moves"]=p["moves"][1:]; O.append(p)
O+=[T("5 Heat",x) for x in ["Lay the dryer box in its foam","Fit the dryer heater","Fit the air wall and fans","Fit the moisture vent"]]
p=copy.deepcopy(S["Fit the filament passages"]); p.update(title="5 Heat: fit the dryer passages",note="Take the foil tape off the two holes.\nThe teal one takes 2.85 mm TPU and the 3 mm bore tube."); p['moves']=[mv(["dryer_passage","tpu_passage"],"dryer_box","+z")]; O.append(p)
O.append({"title":"5 Heat: fit the dryer rollers","note":"Screw down the saddles first, then drop in the axles with their rollers.","moves":[mv("dryer_saddles","dryer_box","+z"),mv("dryer_rollers","dryer_axles","+x"),mv("dryer_axles","dryer_saddles","+z")]})
O.append({"title":"5 Heat: try two spools","note":"Take them out again until the wiring is tested.","moves":[mv(["yellow_spools","green_spools[1]"],"dryer_rollers","+z")]})
O.append(T("5 Heat","Close the dryer")); O+=HOOD
O+=[T("5 Heat",x) for x in ["Wire the safety chain","Have the mains side checked","Test the cut-outs first"]]
O.append({"title":"6 Tools: add tools 3 to 5","note":"One at a time. Pass the dock in under the front rail, lift it and hook it on from behind. Park the tool, then set its offsets from the screen.","moves":[mv(f"tools[{i}]","docks","-y",slide=[0,0,"-130 mm"]) for i in (2,3,4)]})
O+=[T("6 Tools",x) for x in ["Hang the TPU extruder","Build the TPU tool","Park the TPU tool"]]
O[-1]["moves"]=[mv("tpu_front","docks","-y",slide=[0,0,"-130 mm"])]
HANG=[x for x in O if x["title"]=="6 Tools: hang the TPU extruder"][0]; HANG["moves"][1].update({"from":"-y","slide":[0,0,"-120 mm"]})
O.append(DOORS)
O.append(T("7 Hotter","Print the ASA set on this machine"))
print('unused:',set(S)-used)
n=copy.deepcopy(src); n.update(title="Build in stages",about="The same machine, bought and built a stage at a time",format="4.160",steps=O)
n["before"]=[{"title":"Buy one stage at a time","note":"The stages are:\n1 Printer with two tools. 2 Rack. 3 Chute. 4 Filter.\n5 Heat for the chamber and dryer. 6 More tools. 7 Hotter chamber.\nThe parts list covers all of them, so order only what your next stage needs."},src["before"][0]]
for i in n["buy"]:
    if "{material}" in i["name"]: i["name"]=i["name"].replace("{material}","PETG"); i["inputs"]=["material = PETG"]
n["flexible"]=list(dict.fromkeys(src.get("flexible",[])))
json.dump(n,open(P+'build_in_stages.tab.txt','w'),indent=1,ensure_ascii=False)
