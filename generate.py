"""R6: all three main structures printable in PLA; real bolts/magnets remain metal."""
from cad_core import *

def ring(x,y,z,ro,ri,h):return cyl(x,y,z,ro,h).cut(cyl(x,y,z-1,ri,h+2))
def roof(xhalf,y0,y1,fronttop):
    top=lambda y:fronttop-P['roof_slope']*(y-y0)
    s=cq.Workplane('YZ').polyline([(y0,top(y0)-P['roof_thickness']),(y1,top(y1)-P['roof_thickness']),(y1,top(y1)),(y0,top(y0))]).close().extrude(xhalf*2).translate((-xhalf,0,0)).val()
    return s,top
def clip_top(xhalf,y0,y1,top):return cq.Workplane('YZ').polyline([(y0,0),(y1,0),(y1,top(y1)),(y0,top(y0))]).close().extrude(2*xhalf).translate((-xhalf,0,0)).val()
def wire(y,x0,x1,z0,z1):return cq.Wire.makePolygon([cq.Vector(x0,y,z0),cq.Vector(x1,y,z0),cq.Vector(x1,y,z1),cq.Vector(x0,y,z1)],close=True)
def keepout(y,x0,x1,z0,z1,h,up,dn):
    D=500
    return cq.Solid.makeLoft([wire(y,x0,x1,z0,z1),wire(y-D,x0-D*math.tan(math.radians(h)),x1+D*math.tan(math.radians(h)),z0-D*math.tan(math.radians(dn)),z1+D*math.tan(math.radians(up)))],ruled=True)

T=P['aluminium_plate_thickness'];B=P['base_thickness'];S=P['sensor_mount_height']
lidar_top=S+P['lidar_max_height'];flange_bottom=lidar_top+P['lowest_flange_gap']
shelf_top=flange_bottom+10;camera_bottom=shelf_top+1;camera_top=camera_bottom+50.8
assert abs(camera_bottom-P['camera_bottom_z'])<1e-6
base_anchors=[(x,y) for x in (-144,144) for y in (-130,0,130)]+[(-60,144),(60,144)]
spine_anchors=[(x,y) for x in (-86,86) for y in (-139,-24)]
datum=P['lidar_datum_y_assumed'];lh=[(58.5,datum-32.5),(-58.5,datum-77.5),(58.5,datum-77.5)]
low_mags=[(x,y) for x in (-116,116) for y in (-124,-60,20)]+[(-75,116),(75,116)]
shelf_mags=[(-48,-105),(48,-105)]

base=box(-152.4,152.4,-152.4,152.4,0,B)
# Flat floor avoids the earlier unsupported 36 mm blind bridge. Actual bolt head
# must finish below/flush with aluminium, or a measured local relief is required.
base=base.cut(box(-153,153,-2,2,-1,.8)).cut(box(-2,2,-153,153,-1,.8))
base=bore(base,base_anchors,10.4,-1,7)
base=bore(base,spine_anchors,10.4,-1,7)
base=bore(base,lh,18.4,-1,7)
for x,y in low_mags:
    post=rounded(x-18,x+18,y-17,y+17,5.9,18,4)
    post=post.cut(cyl(x,y,12.9,10.2,6));post=bore(post,[(x,y)],4.5,5,20)
    # Captive-nut access and separate outward drain, both accessible with hood off.
    direction=1 if x>0 else -1
    a,b=sorted((x-.1*direction,x+19*direction))
    post=post.cut(box(a,b,y-3.7,y+3.7,7.0,10.6))
    a,b=sorted((x+8*direction,x+20*direction))
    post=post.cut(xcyl(a,y,12.9,1.5,b-a))
    base=fuse(base,post)
# Interrupted exterior guide rails resist sideways slip without locking the lift path.
for sign in (-1,1):
    for y0,y1 in ((-110,-75),(80,115)):
        a,b=sorted((sign*139.8,sign*142.8));base=fuse(base,box(a,b,y0,y1,5.9,12))
for x0,x1 in ((-116,-94),(94,116)):base=fuse(base,box(x0,x1,139,142,5.9,12))
base=printable('01_full_PLA_base_304_8mm',base,'Full covering floor; print flat. Eight M5 base clamps, three proud LiDAR sleeves and four new combined M6 PLA-holder clamp limits. No 36 mm blind bridge. Underside drain grooves and 7.4 mm nut channels need calibrated short bridging.',group='Full base')

# Short camera island and rear cross-web replace the long thin metal cantilever.
spine=fuse(box(-25,25,-155,-90,flange_bottom,shelf_top),box(-78,78,-120,-90,flange_bottom,shelf_top))
for sign in (-1,1):
    side=box(70,78,-151,-12,B,shelf_top)
    opening=cq.Workplane('YZ').polyline([(-127,5),(-127,33),(-119,41),(-44,41),(-36,33),(-36,5)]).close().extrude(10).translate((69,0,0)).val()
    side=side.cut(opening)
    for ya,yb in ((-153,-125),(-38,-10)):side=fuse(side,box(70,96,ya,yb,B,14))
    if sign<0:side=side.mirror('YZ')
    spine=fuse(spine,side)
spine=bore(spine,spine_anchors,10.4,B-1,15)
spine=slot(spine,0,-143,16,6.8,flange_bottom-1,shelf_top+1)
spine=spine.cut(cyl(0,-143,flange_bottom-.1,9,5.1))
spine=bore(spine,shelf_mags,4.5,flange_bottom-1,shelf_top+1)
for x,y in shelf_mags:
    nut=cq.Workplane('XY').polygon(6,7.4/math.cos(math.pi/6)).extrude(3.7).translate((x,y,flange_bottom-.1)).val()
    spine=spine.cut(nut)
spine=printable('02_PLA_camera_bridge',spine,'Deck-down on the connected flat T-shaped top face. 8 mm side walls, 10 mm deck, short narrow camera island. Local removable supports required beneath four outboard foot pads and any unsupported transition identified by slicer. Camera head/nut pockets face upward. 4 x M6 combined metal limits L13.9 through base+feet. No printed threads.',group='PLA holder',angle=180)

low,ltop=roof(139,-153,138,72.4)
low=low.cut(box(-43.8,43.8,-154,-110,0,140))
hood=low
for sign in (-1,1):
    a,b=sorted((sign*135.4,sign*139));hood=fuse(hood,box(a,b,-153,138,8,80))
hood=fuse(hood,box(-139,139,134.4,138,8,80))
hood=hood.intersect(clip_top(142,-154,139,ltop))
# Bottom-open side cable portal permits the SAME straight lift for every feature.
hood=hood.cut(box(-141,-134,-115,-49,7,41))
for x0,x1 in ((-115,-45),(45,115)):
    for z in (35,49):hood=hood.cut(box(x0,x1,134,139,z,z+5))
upper,utop=roof(47.4,-153,-110,120.3)
hood=fuse(hood,upper)
for sign in (-1,1):
    a,b=sorted((sign*43.8,sign*47.4))
    wall=box(a,b,-153,-110,66,123).intersect(clip_top(50,-154,-109,utop))
    hood=fuse(hood,wall)
back=box(-47.4,47.4,-113.6,-110,66,123).intersect(clip_top(50,-154,-109,utop))
hood=fuse(hood,back)
for x0,x1 in ((-36,-8),(8,36)):hood=hood.cut(box(x0,x1,-114,-109,103,108))
# Lower magnetic feet and roof/side webs are built into the ONE hood.
for x,y in low_mags:
    foot=rounded(x-18,x+18,y-17,y+17,18,30,4)
    foot=foot.cut(cyl(x,y,17.9,10.2,5.2));foot=bore(foot,[(x,y)],4.5,17,32)
    direction=1 if x>0 else -1
    a,b=sorted((x-.1*direction,x+19*direction))
    foot=foot.cut(box(a,b,y-3.7,y+3.7,26,29.6))
    if y<100:
        a,b=sorted((x+13*direction,137*direction))
        web=box(a,b,y-9,y+9,29.9,ltop(y)-.5)
    else:web=box(x-9,x+9,y+12,136,29.9,ltop(y)-.5)
    hood=fuse(hood,foot,web)
# Two shelf magnet mates sit on short reinforced roof bosses, not the camera.
for x,y in shelf_mags:
    sole=shelf_top+5.1
    boss=rounded(x-16,x+16,y-15,y+15,sole,sole+14.3,3)
    boss=boss.cut(cyl(x,y,sole-.1,10.2,5.2));boss=bore(boss,[(x,y)],4.5,sole-1,86)
    boss=boss.cut(box(x-3.7,x+3.7,y-.1,y+16,sole+7.5,sole+11.1))
    hood=fuse(hood,boss)
hood=printable('03_single_cover_FRONT_DOWN',hood,'Preferred orientation: front opening on bed, 291 mm print Z. Brim and local supports at magnet feet/bosses and step transitions required. 3.6 mm roof/walls suit 0.6 mm nozzle. Single operational shell; do not print the alternative too. If usable Z is insufficient, use the upright alternative with substantially more roof supports.',group='Hood',angle=90)
scene[-1]['explode']=(0,0,145)
printable('05_ALTERNATIVE_same_cover_UPRIGHT',hood,'Alternative orientation of exactly the SAME installed shell; do NOT print in addition to part03. 112.3 mm print Z. Supports required beneath both roofs and magnetic feet; remove from open front/bottom and verify all pockets clear.',installed=False)
coupon=box(0,100,0,45,0,8)
for x,d in ((15,20.2),(45,20.4),(75,20.6)):coupon=coupon.cut(cyl(x,15,2.9,d/2,6))
coupon=bore(coupon,[(15,35),(40,35),(65,35)],10.4,-1,9)
printable('04_optional_magnet_fit_coupon',coupon,'Pocket fit coupon; nominal 20.2/20.4/20.6 mm pockets. Use actual coated hardware and 0.6 mm nozzle calibration before full prints.',installed=False)

al=bore(box(-152.4,152.4,-152.4,152.4,-T,0),base_anchors+lh,5.5,-T-1,1)
al=bore(al,spine_anchors,6.5,-T-1,1)
add('Existing 304.8 square aluminium',al,'#849ba7','Aluminium',explode=(0,0,-15))
lidar=box(-53,53,-157,-56,S,S+38.8)
for x,y in lh:lidar=fuse(lidar,ring(x,y,S,8.5,2.5,4))
lidar=fuse(lidar,box(-49,-40,-57,-24,S,S+3),box(40,49,-57,-24,S,S+3))
add('Robin E1X conservative envelope',lidar,'#40535d','Sensors')
window=box(-51,51,-157.2,-157,S+3,S+37.5);add('LiDAR front illustration',window,'#139c9b','Sensors')
connector=cq.Solid.makeCylinder(6,18,cq.Vector(-53,-91,S+18),cq.Vector(-1,0,0));add('LiDAR connector illustration',connector,'#53666e','Sensors')
cable=cq.Solid.makeCylinder(8,80,cq.Vector(-71,-91,S+18),cq.Vector(-1,0,0));add('Cable corridor',cable,'#bc85bb','Cable clearance')
camera=box(-35.9,35.9,-157,-123.4,camera_bottom,camera_top)
add('HERO13 overall envelope',camera,'#293c49','Sensors')
add('Camera lens illustration',box(6,32,-157.2,-157,camera_bottom+21,camera_top-3),'#2f627c','Sensors')
add('Camera display illustration',box(-31,-1,-157.2,-157,camera_bottom+13,camera_bottom+38),'#9ab5bf','Sensors')
pad=box(-24,24,-152,-124,shelf_top,camera_bottom)
add('1 mm camera pad',pad,'#596d64','Hardware')
camera_screw=fuse(cyl(0,-143,50.6,7,3),cyl(0,-143,53.6,3.175,10.5))
add('Camera 1/4-20 screw envelope',camera_screw,'#b4a687','Hardware',note='Clearance envelope only. Actual under-head length and socket depth must be measured. Preassemble before LiDAR closes underside driver route.')
add('Camera screw washer',ring(0,-143,53.6,8,3.3,.5),'#aa9d82','Hardware')
for coords,ro,ri,h,name in ((base_anchors,5,2.75,5.9,'Base M5 compression limit'),(spine_anchors,5,3.25,13.9,'Holder M6 combined compression limit'),(lh,9,2.75,S,'LiDAR M5 metal sleeve')):
    for x,y in coords:add(name,ring(x,y,0,ro,ri,h),'#b6aa91','Hardware')
access_checks=[]
assert spine.intersect(camera_screw).Volume()<.001,'Camera head/pocket clearance'
assert spine.intersect(ring(0,-143,53.6,8,3.3,.5)).Volume()<.001,'Camera washer clearance'
for x,y in spine_anchors:
    # Conservative cap-head envelope, not a particular supplier's approved screw.
    washer=ring(x,y,14,7,3.3,1)
    screw=fuse(cyl(x,y,15,6,7),cyl(x,y,-T-6,3,T+21))
    assert spine.intersect(washer).Volume()<.001 and spine.intersect(screw).Volume()<.001
    add('M6 cap-head fixing envelope',screw,'#a5aeb1','Hardware',note='Use metal socket-head fixings/washer that fit the verified envelope; measure thread length and actual head.')
    add('M6 top washer envelope',washer,'#b7bec0','Hardware')
    driver=cyl(x,y,22,3,65)
    assert all(driver.intersect(s).Volume()<.001 for s in (spine,base,lidar,camera))
    access_checks.append(dict(x_mm=x,y_mm=y,vertical_hex_key_envelope_clear=True))
for x,y in low_mags:
    add('Fixed 20x5 magnet',ring(x,y,12.9,10,2.25,5),'#b37b66','Magnets')
    add('Cover 20x5 magnet',ring(x,y,18.1,10,2.25,5),'#b37b66','Hood',explode=(0,0,145))
for x,y in shelf_mags:
    add('Shelf 20x5 magnet',ring(x,y,shelf_top,10,2.25,5),'#b37b66','Magnets')
    add('Cover shelf magnet',ring(x,y,shelf_top+5.2,10,2.25,5),'#b37b66','Hood',explode=(0,0,145))
add('Tripod head illustration',cyl(0,0,-T-28,28,28),'#415460','Tripod',note='Thread, anti-rotation and actual bolt-head clearance must be measured.')

ck=keepout(-157,-35.9,35.9,camera_bottom,camera_top,78,78,78)
lk=keepout(-157,-68,68,S,lidar_top,60,7,13)
owncam={'HERO13 overall envelope','Camera lens illustration','Camera display illustration'}
ownlidar={'Robin E1X conservative envelope','LiDAR front illustration','LiDAR connector illustration'}
optical=[]
for label,k,own in (('camera',ck,owncam),('lidar',lk,ownlidar)):
    hits=[];count=0
    for item in scene:
        if item['name'] in own:continue
        count+=1;v=k.intersect(scene_shapes[id(item)]).Volume()
        if v>.001:hits.append(dict(obstacle=item['name'],volume_mm3=v))
    optical.append(dict(sensor=label,obstacles=count,hits=hits,other_sensor_included=True))
assert not any(o['hits'] for o in optical),optical
fixed=[('base',base),('PLA_holder',spine),('aluminium',al),('lidar',lidar),('camera',camera)]
interference=[]
for i,(n,a) in enumerate(fixed+[('hood',hood)]):
    for nn,b in (fixed+[('hood',hood)])[i+1:]:
        v=a.intersect(b).Volume()
        if v>.001:interference.append(dict(a=n,b=nn,volume_mm3=v))
assert not interference,interference
# Check hood against every fixed illustrated item including sleeves, magnets and cable.
fixed_scene=[scene_shapes[id(item)] for item in scene if item['group']!='Hood']
lift_checks=[]
for lift in (0,1,2,3,4,6,8,12,20,35,50,75,100,125,145):
    moving=hood.translate((0,0,lift))
    hits=[]
    for item in scene:
        if item['group']=='Hood':continue
        v=moving.intersect(scene_shapes[id(item)]).Volume()
        if v>.001:hits.append(dict(name=item['name'],volume_mm3=v))
    assert not hits,('hood lift',lift,hits)
    lift_checks.append(dict(lift_mm=lift,clear=True))
gap=flange_bottom-lidar_top;assert abs(gap-4)<1e-6
assembly=cq.Assembly(name='R6_printable_PLA_bridge_single_cover')
for i,item in enumerate(scene):
    rgb=[int(item['color'][j:j+2],16)/255 for j in (1,3,5)]
    assembly.add(scene_shapes[id(item)],name=f'part_{i:03d}',color=cq.Color(*rgb))
assembly.export(str(ROOT/'step/complete_assembly.step'))
cq.exporters.export(ck,str(ROOT/'step/REFERENCE_camera_keepout.step'));cq.exporters.export(lk,str(ROOT/'step/REFERENCE_lidar_keepout.step'))
with (ROOT/'data/hole_coordinates_mm.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['feature','X_mm','Y_mm','Al_clearance_mm','PLA_clearance_mm','note'])
    for pts,name,d,dp,note in ((base_anchors,'Base M5',5.5,10.4,'compression limit OD10 L5.9'),(spine_anchors,'PLA holder M6 NEW',6.5,10.4,'combined metal limit OD10 L13.9 through 6 base+8 foot'),(lh,'LiDAR M5 VERIFY',5.5,18.4,'metal sleeve OD18 L6.3; verify OEM datum/handedness')):
        for x,y in pts:w.writerow([name,x,y,d,dp,note])
report=dict(revision=P['revision'],mesh_checks=checks,main_solid_interferences=interference,exact_optical_keepouts=optical,cover_lift_path=lift_checks,lowest_flange_gap_mm=round(gap,3),flat_shelf_underside_gap_mm=4.0,lidar_top_z=round(lidar_top,3),shelf_top_z=round(shelf_top,3),camera_bottom_z=round(camera_bottom,3),camera_top_z=round(camera_top,3),magnet_pairs=10,installed_printed_parts=3,notes=P['notes'],magnetic_retention='Magnet pull now loads PLA holder. Test peel/release, holder deflection, calibration recovery and retention. No positive latch or strength rating.',thermal='PLA holder directly carries camera and cover-magnet loads. No validated hot-weather creep/fatigue or calibration-stability claim. LiDAR sleeves offer limited heat paths.',browser='Viewer control tests separate from actual browser/GPU rendering.',wind_example=dict(estimated_uplift_N=round(.5*1.225*20**2*1.3*(.278*.291),1),assumed_wind_m_s=20,not_a_rating=True))
(ROOT/'data/validation.json').write_text(json.dumps(report,indent=2));(ROOT/'data/parts.json').write_text(json.dumps(parts,indent=2));(ROOT/'data/scene.json').write_text(json.dumps(scene,separators=(',',':')))
report['holder_fastener_access']=access_checks
report['camera_recess_hardware_clear']=True
(ROOT/'data/validation.json').write_text(json.dumps(report,indent=2))
if (ROOT/'viewer_template.html').exists():
    html=(ROOT/'viewer_template.html').read_text(encoding='utf-8')
    for marker,data in [('__SCENE__',scene),('__PARTS__',parts),('__CHECKS__',report)]:html=html.replace(marker,json.dumps(data,separators=(',',':')))
    (ROOT/'START_HERE.html').write_text(html,encoding='utf-8')
print('R6 CAD COMPLETE',report['lowest_flange_gap_mm'],flush=True)
if os.name=='nt' and sys.version_info[:2]==(3,14):sys.stdout.flush();sys.stderr.flush();os._exit(0)
