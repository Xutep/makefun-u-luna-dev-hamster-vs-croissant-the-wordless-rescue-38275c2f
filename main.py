import math, os, struct, zlib

W = H = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)

def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)

def mix(c1, c2, t):
    return tuple(clamp(c1[i] + (c2[i]-c1[i]) * t) for i in range(3))

def span(x0, x1, y, col, a=1.0):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0); x1 = min(S, x1)
    if x1 <= x0:
        return
    i = (y * S + x0) * 3
    j = (y * S + x1) * 3
    if a >= 1:
        buf[i:j] = bytes(col) * (x1 - x0)
    else:
        r, g, b = col
        ia = 1 - a
        for k in range(i, j, 3):
            buf[k] = int(buf[k] * ia + r * a)
            buf[k+1] = int(buf[k+1] * ia + g * a)
            buf[k+2] = int(buf[k+2] * ia + b * a)

def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(int(y0*SS), int(y1*SS)):
        span(int(x0*SS), int(x1*SS), y, col, a)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    # (u/rx)^2+(v/ry)^2<=1 with u=dx*cr+dy*sr, v=-dx*sr+dy*cr
    A = (cr/rx)**2 + (sr/ry)**2
    B0 = 2 * cr * sr * (1/rx**2 - 1/ry**2)
    C0 = (sr/rx)**2 + (cr/ry)**2
    R = math.sqrt((rx*cr)**2 + (ry*sr)**2) + 2
    Ry = math.sqrt((rx*sr)**2 + (ry*cr)**2) + 2
    for yy in range(int((cy-Ry)*SS), int((cy+Ry)*SS)):
        dy = yy/SS - cy
        B = B0 * dy
        C = C0 * dy * dy - 1
        disc = B*B - 4*A*C
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        dx0 = (-B - sq) / (2*A)
        dx1 = (-B + sq) / (2*A)
        span(int((cx+dx0)*SS), int((cx+dx1)*SS), yy, col, a)

def ring(cx, cy, rx, ry, width, col, a=1.0, rot=0.0, a0=0.0, a1=6.2832):
    steps = max(40, int(max(rx, ry) * 1.4))
    for i in range(steps + 1):
        t = a0 + (a1-a0) * i / steps
        lx, ly = math.cos(t)*rx, math.sin(t)*ry
        x = cx + lx*math.cos(rot) - ly*math.sin(rot)
        y = cy + lx*math.sin(rot) + ly*math.cos(rot)
        ellipse(x, y, width, width, col, a)

def poly(points, col, a=1.0):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    for y in range(int(min(ys)*SS), int(max(ys)*SS)):
        py = y/SS + 0.25
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]; x2, y2 = points[(i+1) % len(points)]
            if (y1 <= py < y2) or (y2 <= py < y1):
                nodes.append(x1 + (py-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            span(int(nodes[i]*SS), int(nodes[i+1]*SS), y, col, a)

def line(x1, y1, x2, y2, width, col, a=1.0):
    steps = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, width, width, col, a)

def curve(p0, p1, p2, width, col, a=1.0):
    steps = 90
    prev = p0
    for i in range(1, steps + 1):
        t = i / steps
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        line(prev[0], prev[1], x, y, width, col, a)
        prev = (x, y)

def rrect(x0, y0, x1, y1, r, col, a=1.0):
    rect(x0+r, y0, x1-r, y1, col, a)
    rect(x0, y0+r, x1, y1-r, col, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        ellipse(cx, cy, r, r, col, a)

# --- cozy kitchen ---
for y in range(H):
    t = y / H
    c = mix((252,231,196), (238,196,150), t) if y < 690 else mix((196,128,78), (150,88,52), (y-690)/334)
    rect(0, y, W, y+1, c)
# wall tiles
for row in range(5):
    for col_i in range(8):
        x = col_i*132 + (66 if row % 2 else 0) - 40
        y = 36 + row*118
        rrect(x, y, x+118, y+104, 14, (228,233,212))
        rrect(x+5, y+5, x+113, y+99, 12, (237,241,225))
# window glow left-top
rrect(58, 52, 330, 372, 90, (255,248,220), 0.95)
rrect(76, 70, 312, 354, 76, (255,236,180), 0.9)
ellipse(150, 150, 62, 62, (255,214,110), 0.9)
poly([(76,354),(76,306),(150,262),(224,322),(268,282),(312,322),(312,354)], (168,196,150))
ellipse(150, 300, 62, 34, (178,204,158))
ellipse(268, 312, 46, 30, (158,190,144))
line(194, 70, 194, 354, 7, (146,104,70))
line(76, 214, 312, 214, 7, (146,104,70))
ring(194, 212, 136, 160, 8, (146,104,70), 1, 0, 3.14, 6.283)
# shelf with jars right-top
rect(690, 178, 978, 194, (150,96,58))
for jx, jc, jh in [(716,(232,160,90),92),(800,(196,96,80),72),(878,(240,205,130),104)]:
    rrect(jx, 178-jh, jx+58, 178, 12, jc, 0.95)
    rrect(jx+8, 178-jh+14, jx+24, 168, 7, (255,255,255), 0.35)
    rect(jx+4, 178-jh-12, jx+54, 178-jh+2, (120,72,44))
# hanging lamp
line(520, 0, 520, 86, 4, (110,74,50))
poly([(452,150),(588,150),(548,82),(492,82)], (214,92,72))
ellipse(520, 152, 70, 14, (255,220,150))
ellipse(520, 210, 210, 90, (255,230,160), 0.18)
# counter top + front
poly([(0,688),(1024,688),(1024,770),(0,800)], (214,150,94))
rect(0, 770, 1024, 1024, (166,102,62))
for i in range(9):
    y = 706 + i*34
    curve((0,y),(512,y-18),(1024,y+8), 2.2, (176,112,66), 0.55)
rect(0, 682, 1024, 694, (240,190,130))
# cabinet knobs hint
for kx in (180, 512, 844):
    ellipse(kx, 900, 16, 16, (120,72,42))
    ellipse(kx-4, 894, 6, 6, (220,170,110))

# shadows
ellipse(650, 742, 330, 42, (90,50,28), 0.32)
ellipse(252, 752, 150, 30, (90,50,28), 0.35)

# plate peeking behind croissant
ellipse(742, 700, 268, 62, (250,246,235))
ellipse(742, 692, 268, 62, (255,252,242))
ellipse(742, 692, 205, 42, (238,226,204))
ring(742, 692, 252, 54, 5, (210,120,90), 0.8)

# --- giant croissant: overlapping golden segments along a crescent ---
segments = [
    (438, 622, 72, 52, -0.62, (205,124,52)),
    (518, 556, 108, 88, -0.42, (226,152,66)),
    (632, 522, 146, 118, -0.14, (238,170,78)),
    (752, 538, 140, 112, 0.20, (232,158,70)),
    (852, 598, 104, 84, 0.52, (220,140,60)),
    (916, 676, 64, 46, 0.82, (200,118,50)),
]
for cx, cy, rx, ry, rot, col in segments:
    ellipse(cx, cy+10, rx, ry, mix(col, (120,62,26), 0.35), 1, rot)
    ellipse(cx, cy, rx, ry, col, 1, rot)
    ellipse(cx-rx*0.28, cy-ry*0.38, rx*0.52, ry*0.34, mix(col, (255,226,160), 0.48), 1, rot)
    ellipse(cx+rx*0.30, cy+ry*0.42, rx*0.48, ry*0.30, mix(col, (140,72,28), 0.22), 1, rot)
# segment grooves
for gx, gy, grx, gry, grot in [(482,592,82,72,-0.52),(578,540,114,100,-0.28),(694,530,124,108,0.02),(806,566,108,92,0.36),(888,638,72,60,0.66)]:
    ring(gx, gy, grx, gry, 6, (164,92,40), 0.65, grot, -1.25, 1.25)
    ring(gx-8, gy-6, grx, gry, 3.5, (255,214,140), 0.65, grot, -1.1, 1.1)
# flaky speckles (deterministic)
seed = 1234567
for _ in range(260):
    seed = (seed * 1103515245 + 12345) & 0x7fffffff
    sx = 400 + seed % 560
    seed = (seed * 1103515245 + 12345) & 0x7fffffff
    sy = 420 + seed % 320
    # keep speckles roughly inside crescent band
    if ((sx-660)/300)**2 + ((sy-575)/175)**2 < 1:
        ellipse(sx, sy, 5, 2.6, (255,220,150), 0.5, (sx % 7) * 0.4)

# rope from croissant tip to hamster paws
curve((438,622),(396,606),(352,606), 8, (122,82,48))
curve((438,622),(396,592),(352,592), 3.5, (196,156,104))
ellipse(430, 618, 16, 13, (122,82,48))
ellipse(426, 613, 7, 5, (196,156,104))

# --- tiny hamster, leaning back, braced ---
# scarf fluttering behind (effort!)
poly([(196,566),(96,528),(66,566),(118,584),(74,622),(176,612)], (214,72,66))
poly([(196,566),(120,548),(150,584),(120,606),(182,600)], (232,96,84))
# tail + body leaning left
ellipse(176, 686, 30, 22, (255,240,222))
ellipse(252, 636, 104, 92, (244,190,130), 1, -0.28)
ellipse(238, 660, 78, 66, (255,232,200), 1, -0.28)
ellipse(214, 590, 62, 42, (250,208,152), 0.9, -0.4)
# haunch + braced feet
ellipse(196, 690, 58, 48, (238,176,116), 1, -0.3)
ellipse(150, 738, 52, 20, (255,214,178), 1, -0.15)
ellipse(268, 742, 56, 20, (255,214,178), 1, 0.1)
for tx in (112, 138, 164):
    ellipse(tx, 742, 11, 9, (255,196,168))
for tx in (306, 330):
    ellipse(tx, 746, 11, 9, (255,196,168))
# head, huge cheeks
ellipse(282, 540, 92, 80, (248,200,142), 1, -0.12)
ellipse(322, 574, 62, 48, (255,236,208))
ellipse(238, 578, 52, 42, (255,232,200))
# ears
ellipse(224, 472, 34, 36, (244,190,130))
ellipse(224, 474, 19, 21, (255,178,168))
ellipse(322, 468, 32, 34, (244,190,130))
ellipse(322, 470, 17, 19, (255,178,168))
# determined squeezed eyes + brows
curve((252,536),(272,526),(292,536), 6, (70,42,28))
curve((318,530),(336,521),(352,531), 6, (70,42,28))
line(246, 508, 294, 522, 8, (120,72,40))
line(356, 502, 320, 518, 8, (120,72,40))
# nose, gritted mouth, tooth
ellipse(342, 562, 13, 9, (232,120,120))
curve((312,592),(338,584),(360,594), 5, (120,64,44))
rrect(330, 592, 348, 612, 4, (255,255,255))
line(339, 594, 339, 610, 2.5, (200,180,160))
# blush
ellipse(252, 580, 22, 13, (255,160,140), 0.65)
ellipse(362, 580, 18, 11, (255,160,140), 0.6)
# arms straining to rope
curve((298,640),(332,622),(350,606), 17, (244,190,130))
curve((268,652),(310,636),(340,620), 15, (238,176,116))
ellipse(352, 604, 21, 17, (255,220,188))
ellipse(340, 622, 19, 15, (255,214,178))
for fx in range(3):
    line(362, 592+fx*11, 376, 590+fx*11, 4, (230,180,140))
# sweat drops flying
for dx, dy, dr in [(196,486,13),(158,522,10),(372,470,11),(404,512,8),(232,438,9)]:
    poly([(dx,dy-dr*1.7),(dx-dr,dy+dr*0.6),(dx+dr,dy+dr*0.6)], (140,205,245))
    ellipse(dx, dy+dr*0.35, dr, dr*0.85, (140,205,245))
    ellipse(dx-dr*0.3, dy+dr*0.1, dr*0.32, dr*0.32, (235,250,255))
# strain marks near feet
for mx, my in [(96,712),(84,742),(120,770)]:
    line(mx, my, mx-34, my+4, 5, (150,96,58), 0.7)
# crumbs trail from plate toward hamster
seed = 987654
for _ in range(46):
    seed = (seed * 1103515245 + 12345) & 0x7fffffff
    cx = 360 + seed % 560
    seed = (seed * 1103515245 + 12345) & 0x7fffffff
    cy = 716 + seed % 52
    ellipse(cx, cy, 4 + seed % 6, 3 + seed % 4, (226,164,92), 0.9, (seed % 9) * 0.35)
# one brave crumb on hamster head
ellipse(282, 458, 12, 8, (232,170,96), 1, 0.4)

# warm vignette
for y in range(0, H, 16):
    for x in range(0, W, 16):
        d = math.hypot(x-512, y-500) / 720
        if d > 0.72:
            rect(x, y, x+16, y+16, (96,52,30), min(0.30, (d-0.72)*0.55))

# downsample + write PNG
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        r = g = b = 0
        for dy in range(SS):
            base = ((y*SS+dy)*S + x*SS) * 3
            for dx in range(SS):
                i = base + dx*3
                r += buf[i]; g += buf[i+1]; b += buf[i+2]
        n = SS*SS
        raw += bytes((r//n, g//n, b//n))

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
