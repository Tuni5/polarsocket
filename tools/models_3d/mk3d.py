"""3D models (STEP) for footprints KiCad 10 ships without a model.
Outline and pads come from the footprint, heights from the source named at each part.
Usage: python3 mk3d.py <KiCad footprint dir> <project lib dir> <output dir>
Needs cadquery. Origin and axes follow KiCad: x right, y up, z = 0 on the board."""
import re, sys, os
import cadquery as cq
KFP, LIB, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
C = lambda r, g, b, a=1.0: cq.Color(r, g, b, a)
BLACK, DARK, GREY, TIN, GOLD = C(.13,.13,.135), C(.17,.17,.18), C(.5,.51,.53), C(.72,.72,.74), C(.83,.62,.22)
STEEL, GREEN, WHITE, CERAMIC, SUB = C(.62,.63,.65), C(.05,.28,.12), C(.88,.88,.86), C(.78,.74,.66), C(.30,.36,.16)

def pads(path):
    t = re.sub(r'\s+', ' ', open(path, encoding='utf8').read()); r = []
    for m in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+) \(at ([^)]*)\) \(size ([^)]*)\)(?: \(drill ([^)]*)\))?(.*?)(?=\(pad |$)', t):
        if m[1] == '' or 'Cu"' not in m[7]: continue
        a = [float(v) for v in m[4].split()]; w, h = map(float, m[5].split())
        if len(a) > 2 and round(a[2]) % 180 == 90: w, h = h, w
        r.append((m[1], a[0], -a[1], w, h, m[2]))
    return r
def box(x1, y1, z1, x2, y2, z2):
    return cq.Workplane('XY').box(x2-x1, y2-y1, z2-z1, centered=False).translate((x1, y1, z1))
def comp(items): return cq.Workplane('XY').newObject([cq.Compound.makeCompound([s for i in items for s in i.vals()])])
def save(name, parts):
    a = cq.Assembly(name=name)
    for i, (s, c) in enumerate(parts): a.add(s, color=c, name=f'p{i}')
    a.export(f'{OUT}/{name}.step')
    b = a.toCompound().BoundingBox()
    print(f'{name}: x {b.xmin:.2f}..{b.xmax:.2f}  y {b.ymin:.2f}..{b.ymax:.2f}  z {b.zmin:.2f}..{b.zmax:.2f}  {os.path.getsize(f"{OUT}/{name}.step")//1024} kB')

def nolead(name, path, L, W, H, body=BLACK, mark=None, lead=.2, lid=None, pin1=None):
    """Leadless package: lands are the footprint pads cut off at the body outline."""
    b = box(-L/2, -W/2, 0, L/2, W/2, H); P = []
    for n, x, y, w, h, _ in pads(path):
        x1, x2, y1, y2 = max(x-w/2, -L/2-.005), min(x+w/2, L/2+.005), max(y-h/2, -W/2-.005), min(y+h/2, W/2+.005)
        if x2-x1 > .02 and y2-y1 > .02: P.append(box(x1, y1, 0, x2, y2, lead))
    m = P[0]
    for q in P[1:]: m = m.union(q)
    b = box(-L/2, -W/2, .01, L/2, W/2, H).cut(m)
    r = [(b, body), (m, TIN)]
    if lid: r.append((box(-L/2+lid, -W/2+lid, H, L/2-lid, W/2-lid, H+.02), STEEL))
    if pin1:
        d = min(L, W)*.09
        r.append((cq.Workplane('XY').circle(d/2).extrude(.005).translate((pin1[0]*(L/2-1.7*d), pin1[1]*(W/2-1.7*d), H)), WHITE))
    save(name, r)

def bga(path, d, z):
    s = cq.Workplane('XY').sphere(d/2).translate((0, 0, z/2)).intersect(box(-1, -1, 0, 1, 1, z+.01)).val()
    return cq.Workplane('XY').newObject([cq.Compound.makeCompound([s.moved(cq.Location(cq.Vector(x, y, 0))) for _, x, y, *_ in pads(path)])])

K = lambda l, n: f'{KFP}/{l}.pretty/{n}.kicad_mod'
P = lambda n: f'{LIB}/polarsocket.pretty/{n}.kicad_mod'
A = lambda n: f'{LIB}/antmicro.pretty/{n}.kicad_mod'

# U14 FPGA. 19 x 19 mm, flip chip with lid (packaging guide); seated height 2.92 mm max. (distributor data, fpgakey.com)
n = 'Microchip_FCVG484_BGA-484_19x19mm_Layout22x22_P0.8mm'; f = K('Package_BGA', n)
lid = cq.Workplane('XY').rect(18.6, 18.6).extrude(1.52).edges('|Z').chamfer(1.0).faces('>Z').edges().chamfer(.12).translate((0, 0, 1.4))
save(n, [(bga(f, .5, .4), TIN), (box(-9.5, -9.5, .4, 9.5, 9.5, 1.4), SUB), (lid, GREY),
         (cq.Workplane('XY').circle(.45).extrude(.01).translate((-7.6, 7.6, 2.92)), DARK)])

# U15 LPDDR4. 10 x 14.5 mm; height 0.8 mm (Antmicro hardware-components model of the same package: 0.78 mm)
n = 'BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm'; f = K('Package_BGA', n)
save(n, [(bga(f, .32, .22), TIN), (box(-5, -7.25, .22, 5, 7.25, .8), BLACK),
         (cq.Workplane('XY').circle(.3).extrude(.005).translate((-4.2, 6.45, .8)), WHITE)])

# U34 TPS56C215: 3.5 x 3.5 mm, 1.0 mm max. (TI MPQF456, RNN0018A)
nolead('Texas_RNN0018A', K('Package_DFN_QFN', 'Texas_RNN0018A'), 3.5, 3.5, 1.0, pin1=(-1, 1))
# U33 U35 U36 TPS62823: 1.5 x 2.0 mm, 1.0 mm (Antmicro model)
nolead('QFN-8_2x1.5mm', A('QFN-8_2x1.5mm'), 1.5, 2.0, 1.0, pin1=(-1, 1))
# U20 RTL8211FS: 6 x 6 mm QFN, height drawn as 0.85 mm (usual QFN height, not checked)
nolead('QFN-48-1EP_6x6mm_P0.4mm_EP4.2x4.2mm', K('Package_DFN_QFN', 'QFN-48-1EP_6x6mm_P0.4mm_EP4.2x4.2mm'), 6, 6, .85, pin1=(-1, 1))
# U18 PTN5150A: X2QFN12 1.6 x 1.6 mm, 0.4 mm (Antmicro model of the same outline)
nolead('X2QFN-12_NXP_SOT1355-1', P('X2QFN-12_NXP_SOT1355-1'), 1.6, 1.6, .4, lead=.1, pin1=(-1, 1))
# X2 125 MHz oscillator DSC1123: 3.2 x 2.5 mm, height drawn as 0.85 mm (not checked)
nolead('Oscillator_SMD_6Pin_3.2x2.5mm', K('Oscillator', 'Oscillator_SMD_SiTime_SiT9121-6Pin_3.2x2.5mm'), 2.5, 3.2, .85, pin1=(-1, 1))
# X1 32.768 kHz oscillator: 2.5 x 2.0 mm, 0.9 mm (Antmicro model of ECS-2520MV)
nolead('Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm', K('Oscillator', 'Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm'), 2.0, 2.5, .88, body=CERAMIC, lid=.15)

# D3-D13, D15-D18, D21: 0402 diode 1.0 x 0.5 x 0.5 mm (Antmicro model)
save('D_0402_1005Metric', [(box(-.3, -.25, 0, .3, .25, .5), BLACK), (comp([box(-.5, -.25, 0, -.3, .25, .5), box(.3, -.25, 0, .5, .25, .5)]), TIN),
                           (box(-.27, -.2, .5, -.2, .2, .505), WHITE)])
# F1 fuse 452 series: 6.10 x 2.69 x 2.69 mm (Littelfuse datasheet), end caps 1.45 mm
save('Fuse_Littelfuse-NANO2-451_453', [(box(-1.6, -1.27, .07, 1.6, 1.27, 2.61), WHITE),
     (comp([box(-3.05, -1.345, 0, -1.6, 1.345, 2.69), box(1.6, -1.345, 0, 3.05, 1.345, 2.69)]), TIN)])

# U4 SOT-223-6: body 3.5 x 6.5 mm, over leads 7.1 mm, 1.66 mm high (Antmicro model); five leads and the tab
lead = lambda y, w, s: (cq.Workplane('XZ').polyline([(1.5, .75), (2.15, .75), (2.65, 0), (3.5, 0), (3.5, .26), (2.8, .26), (2.3, 1.01), (1.5, 1.01)]).close().extrude(w)
                        .translate((0, y+w/2, 0)).mirror('YZ') if s < 0 else cq.Workplane('XZ').polyline([(1.5, .75), (2.15, .75), (2.65, 0), (3.5, 0), (3.5, .26), (2.8, .26), (2.3, 1.01), (1.5, 1.01)]).close().extrude(w).translate((0, y+w/2, 0)))
save('SOT-223-6', [(box(-1.75, -3.25, .05, 1.75, 3.25, 1.66).edges('|Y').chamfer(.18), BLACK),
     (comp([lead(1.27*k, .45, -1) for k in range(-2, 3)] + [lead(0, 3.0, 1)]), TIN)])

# D31-D33 PowerDI5: body 4.0 x 5.4 mm, over leads 6.6 mm, 1.15 mm (Antmicro model); cathode tab right, two anode leads left
save('PowerDI5', [(box(-2.45, -2.0, .02, 2.95, 2.0, 1.15).edges('>Z').chamfer(.15), BLACK),
     (comp([box(-3.3, -1.38, 0, -2.0, -.5, .25), box(-3.3, .5, 0, -2.0, 1.38, .25), box(-.9, -1.8, 0, 3.3, 1.8, .24)]), TIN)])

# L11 L16 WE-PDF 1064: 10.2 x 10.2 mm, 6.35 mm high (Antmicro model); terminals at +-4.1 mm (footprint)
b = cq.Workplane('XY').rect(10.2, 10.2).extrude(5.35).edges('|Z').fillet(1.5).cut(cq.Workplane('XY').circle(4.35).extrude(1).translate((0, 0, 4.95))).translate((0, 0, 1.0))
save('L_WE-PDF-1064', [(b.union(cq.Workplane('XY').circle(4.1).extrude(6.25)).union(cq.Workplane('XY').circle(4.6).extrude(.9).translate((0, 0, .1))), DARK),
     (comp([box(-5.1, -1.2, 0, -3.0, 1.2, .1), box(3.0, -1.2, 0, 5.1, 1.2, .1), box(-5.12, -1.2, 0, -5.1, 1.2, 1.3), box(5.1, -1.2, 0, 5.12, 1.2, 1.3)]), TIN)])
# L12 L14 L15 IHLP-1212AE: 3.3 x 3.0 mm, 1.5 mm (Antmicro model)
save('L_Vishay-IHLP-1212AE', [(box(-1.5, -1.5, .1, 1.5, 1.5, 1.5).edges('|Z').chamfer(.2), GREY),
     (comp([box(-1.65, -.6, 0, -.7, .6, .1), box(.7, -.6, 0, 1.65, .6, .1), box(-1.65, -.6, 0, -1.5, .6, .75), box(1.5, -.6, 0, 1.65, .6, .75)]), TIN)])

# SW1 Alps SKRPABE010: 4.2 x 3.2 mm, 2.5 mm high (Alps datasheet); stem diameter not dimensioned, drawn as 2.0 mm
save('SW_Alps_SKRPABE010', [(box(-2.1, -1.6, .05, 2.1, 1.6, 1.6), DARK), (box(-2.0, -1.5, 1.6, 2.0, 1.5, 1.75), STEEL),
     (cq.Workplane('XY').circle(1.0).extrude(.75).translate((0, 0, 1.75)), BLACK),
     (comp([box(s*2.55 if s < 0 else 1.7, y-.25, 0, -1.7 if s < 0 else 2.55, y+.25, .15) for s in (-1, 1) for y in (-1.075, 1.075)]), TIN)])

# J3 J6 USB-C HRO TYPE-C-31-M-12: 8.94 x 7.35 mm, 3.26 mm high (hqonline.com); front at y = -3.65 mm (footprint)
def stadium(w, h, l): return cq.Workplane('XZ').slot2D(w, h).extrude(l)
o = stadium(8.94, 3.16, 7.3).translate((0, 3.65, 1.68)); i = stadium(8.34, 2.56, 6.3).translate((0, 2.65, 1.68))
tabs = comp([box(x-.1, y-h/2, -1.0, x+.1, y+h/2, 1.7) for x in (-4.32, 4.32) for y, h in ((3.13, 1.1), (-1.05, .8))])
fp = [(x, w) for x, w in {round(p[1], 2): .5*p[3] for p in pads(K('Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12')) if p[0] != 'SH'}.items()]
save('USB_C_Receptacle_HRO_TYPE-C-31-M-12', [(o.cut(i), STEEL), (tabs, STEEL), (box(-4.0, 2.4, .45, 4.0, 3.6, 2.9), DARK), (box(-3.4, -2.6, 1.33, 3.4, 2.5, 2.03), DARK),
     (comp([box(x-w/2, 3.4, 0, x+w/2, 4.55, .15) for x, w in fp] + [box(x-.125, -2.4, 2.03, x+.125, 1.5, 2.05) for x, _ in fp]), GOLD),
     (comp([cq.Workplane('XY').circle(.25).extrude(1.1).translate((x, 2.6, -.6)) for x in (-2.89, 2.89)]), DARK)])

# J1 CUI PJ-102AH: 9.0 x 14.4 mm, 11.0 mm high, axis 6.5 mm above the board, plug opening 6.5 mm (CUI datasheet)
j = box(-4.5, -13.7, 0, 4.5, .7, 11.0)
j = j.cut(cq.Workplane('XZ').circle(3.25).extrude(9.0).translate((0, -4.7, 6.5))).faces('<Y').edges('|Z').fillet(.6)
save('BarrelJack_CUI_PJ-102AH_Horizontal', [(j, BLACK), (cq.Workplane('XZ').circle(1.0).extrude(8.0).faces('<Y').fillet(.4).translate((0, -4.7, 6.5)), TIN),
     (comp([box(-.5, -.2, -3.5, .5, .2, 3), box(-.5, -6.2, -3.5, .5, -5.8, .2), box(4.5, -3.5, -3.5, 4.9, -2.5, 5)]), TIN)])

# J2 M.2 Key M Attend 123A-40M00: 4.0 mm high, body and card stop from the footprint (Attend drawing 1.3, sheet 1)
F = P('M.2_KeyM_Attend_123A-40M00'); Q = pads(F)
b = box(-10.9, -2.9, .1, 10.9, 5.0, 4.0).cut(box(-10.05, -3, 2.4, 10.05, 1.75, 3.3)).cut(box(-10.05, -3, 3.2, 10.05, -1.0, 4.1))
xk = sum(x for nn, x, *_ in Q if nn in ('58', '67'))/2
b = b.union(box(xk-.45, -2.0, 2.0, xk+.45, 1.75, 3.4)).union(cq.Workplane('XY').circle(.5).extrude(1.1).translate((-10, 0, -1))).union(cq.Workplane('XY').circle(.75).extrude(1.1).translate((10, 0, -1)))
save('M.2_KeyM_Attend_123A-40M00', [(b, BLACK), (comp([box(x-.09, (4.9 if y > 0 else -2.95), 0, x+.09, (5.85 if y > 0 else -2.0), .15) for nn, x, y, w, h, t in Q if nn != 'MP']), GOLD),
     (comp([box(x-.4, 3.4, 0, x+.4, 5.7, .2) for nn, x, y, *_ in Q if nn == 'MP']), TIN)])

# J7 HanRun HR911130A: 16.04 x 21.3 mm (HanRun drawing), 13.4 mm high (LINK-PP LPJG0806FBNL, sold as compatible), latch down; opening drawn after the RJ45 plug
y0, y1 = -10.9, 10.4
s = box(-8.02, y0, .3, 8.02, y1, 13.4).cut(box(-7.75, y0-.1, .5, 7.75, y0+.5, 13.1))
f = box(-7.75, y0+.1, .5, 7.75, y0+.6, 13.1).cut(box(-5.9, y0-1, 3.9, 5.9, y0+1, 10.9)).cut(box(-3.1, y0-1, 1.0, 3.1, y0+1, 4.0))
s = s.cut(box(-5.9, y0-1, 3.9, 5.9, y0+12, 10.9)).cut(box(-3.1, y0-1, 1.0, 3.1, y0+9, 4.0))
f = f.cut(box(-7.4, y0-1, 1.2, -4.0, y0+1, 3.2)).cut(box(4.0, y0-1, 1.2, 7.4, y0+1, 3.2))
R = pads(P('RJ45_HanRun_HR911130A'))
pin = comp([cq.Workplane('XY').circle(.5 if int(nn) > 14 else .25).extrude(3.6).translate((x, y, -3.1)) for nn, x, y, *_ in R])
save('RJ45_HanRun_HR911130A', [(s, STEEL), (f, BLACK), (box(-7.4, y0+.1, 1.2, -4.0, y0+.6, 3.2), C(.2,.75,.25)), (box(4.0, y0+.1, 1.2, 7.4, y0+.6, 3.2), C(.9,.75,.1)),
     (pin, TIN), (comp([cq.Workplane('XY').circle(1.6).extrude(2.7).translate((x, 0, -2.4)) for x in (-5.715, 5.715)]), BLACK),
     (comp([box(-3.57+1.02*k-.15, y0+4, 9.0, -3.57+1.02*k+.15, y0+11.9, 9.3) for k in range(8)]), GOLD)])
