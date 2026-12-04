#!/usr/bin/env python3
# Build-time renderer for the 3 December 2026 news broadsheet (account b65 layout).
import math, os, random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (243, 234, 211); PAPER = (250, 246, 233); INK = (24, 24, 28)
NAVY = (18, 38, 74); RED = (176, 32, 40); TEAL = (13, 105, 105)
GOLD = (196, 138, 28); SKY = (150, 190, 214); SAND = (222, 199, 150)
GREY = (96, 96, 100); WHITE = (255, 255, 255)
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(path, size): return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
rng = random.Random(65)
for _ in range(260):  # faint paper grain, seeded
    x, y = rng.randrange(W), rng.randrange(H)
    d.point((x, y), fill=(232, 220, 192))

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def text_block(x, y, text, font, width, fill=INK, leading=None, max_lines=99):
    leading = leading or int(font.size * 1.22)
    for ln in wrap(text, font, width)[:max_lines]:
        d.text((x, y), ln, font=font, fill=fill); y += leading
    return y

# ---------- masthead (b65 geometry: date left, dark tally box right) ----------
d.rectangle([0, 0, W, 24], fill=NAVY)
d.text((14, 4), "THE WORLD IN ONE PAGE", font=F(SANS_B, 14), fill=WHITE)
r = "41 STORIES  ·  13 LEADS  ·  28 ALSO"
d.text((W - 14 - d.textlength(r, font=F(SANS_B, 14)), 4), r, font=F(SANS_B, 14), fill=(255, 214, 120))
d.rectangle([0, 24, W, 29], fill=RED)
d.text((16, 36), "THURSDAY", font=F(SANS_B, 20), fill=RED)
d.text((14, 56), "3 DECEMBER 2026", font=F(SERIF_B, 58), fill=INK)
d.rectangle([742, 36, 1008, 122], fill=NAVY)
d.text((758, 44), "41", font=F(SERIF_B, 52), fill=(255, 214, 120))
d.text((838, 52), "stories of\none day", font=F(SANS_B, 19), fill=WHITE)
d.text((758, 104), "every fact dated 3 Dec", font=F(SANS, 13), fill=SKY)
tick = "KYIV MALL HIT · NEPAL DECLARES 3,915 DEAD · HORMUZ MINE CLAIM DENIED · BITCOIN -14% · EL NINO STRONGEST SINCE 1950"
d.rectangle([0, 128, W, 152], fill=(30, 30, 34))
d.text((14, 133), tick, font=F(SANS_B, 13), fill=WHITE)

# ---------- key numbers strip ----------
stats = [("25+4", "dead in Kyiv strikes"), ("5,366", "Nepal flood toll"),
         ("-14%", "Bitcoin in one day"), ("20,000+", "Gaza tents flooded"),
         ("850", "India seats, 177-65"), ("20:14 UTC", "Clipper Earth swing")]
sx = 0
for i, (num, lab) in enumerate(stats):
    wdt = W // 6 if i < 5 else W - sx
    d.rectangle([sx, 152, sx + wdt, 204], fill=TEAL if i % 2 else NAVY)
    d.text((sx + 10, 156), num, font=F(SERIF_B, 24), fill=(255, 214, 120))
    d.text((sx + 10, 186), lab, font=F(SANS, 11), fill=WHITE)
    sx += wdt

# ---------- story cards: (id, kicker, headline, body, source, badge, why) ----------
CARDS = {
1: ("UKRAINE · WAR", "Russian missile hits Kyiv mall roof, 4 dead",
    "Thursday strike on Obolon mall; Wednesday barrage killed 25, hit German embassy + National Opera, 90+ wounded.",
    "BBC · Reuters", "CONFIRMED", "Why it matters: strikes now hit embassies and cultural sites."),
2: ("NEPAL · DISASTER", "Nepal declares 3,915 missing dead",
    "August glacial-flood toll reaches 5,366 dead, 1,370 still missing, 33,000 affected; rebuild $4.77bn.",
    "Reuters · AP", "OFFICIAL", "Why it matters: one of Asia's deadliest climate disasters."),
3: ("IRAN · ENERGY", "Hormuz tanker mine claim disputed",
    "IRGC claims it mined the strait and a tanker exploded; US officials deny any ship was hit, main lane clear. Oil -2.6% to $84.72.",
    "Reuters", "CLAIM", "Why it matters: a fifth of world oil sails through Hormuz."),
4: ("CHINA · NORTH KOREA", "Kim ends rare China state visit",
    "Kim Jong Un heads home by armoured train after tea with Xi Jinping in Tianjin.",
    "Yonhap · Reuters", "REPORTED", ""),
5: ("MARKETS · CRYPTO", "Bitcoin plunges 14% in a day",
    "Crypto value below $2 trillion; NSA warns AI + quantum could crack encryption.",
    "Reuters · BBC", "CONFIRMED", ""),
6: ("SOUTH KOREA · COURTS", "Kim Keon Hee 5-year sentence upheld",
    "Supreme Court confirms the term on Thursday; her total sentence stands at 9 years.",
    "Reuters · AP", "CONFIRMED", ""),
7: ("SPACE · SCIENCE", "Europa Clipper swings past Earth",
    "20:14 UTC flyby, about 3,200 km over the Atlantic west of Africa, stealing speed for Jupiter.",
    "NASA JPL · BBC", "TODAY", ""),
8: ("GLOBAL · CLIMATE", "Strongest El Nino since 1950: WMO",
    "WMO says the event is under way and lasts to March, with heat and flood risk worldwide.",
    "Reuters · UN", "OFFICIAL", ""),
9: ("GAZA · AID", "Winter storm floods 20,000+ tents",
    "4,902 families at 67 sites; five children drowned in Khan Younis; 1.4 million people live in tents.",
    "UN OCHA · CARE", "REPORTED", ""),
10: ("INDIA · POLITICS", "India passes 850-seat delimitation",
     "Parliament votes 177-65; 33% women's quota set for the 2029 election.",
     "BusinessLine · ANI", "CONFIRMED", ""),
11: ("EUROPE · DEFENCE", "Denmark joins French nuclear umbrella",
     "Frederiksen + Macron sign in Paris; no French weapons in Denmark, Paris in control.",
     "Reuters · Elysee", "OFFICIAL", ""),
12: ("BRITAIN · CYBER", "UK bans ransom payments by hospitals",
     "Public bodies + critical infrastructure may not pay hackers; big firms report in 72h.",
     "Reuters · BBC", "OFFICIAL", ""),
13: ("SAUDI ARABIA · SYRIA", "Syrian navy chief dies at Saudi base",
     "Called a training accident, joint probe opened; Syrian sources blame Houthi strike, 4 hurt in Riyadh.",
     "AP · Reuters", "REPORTED", ""),
}
BADGE_COL = {"CONFIRMED": TEAL, "OFFICIAL": NAVY, "REPORTED": GOLD, "CLAIM": RED, "TODAY": (120, 60, 160)}

def scene(cid, x, y, w, h):
    """Flat-vector scene strip, one motif per lead story."""
    d.rectangle([x, y, x + w, y + h], fill=SKY if cid not in (5, 7) else NAVY)
    cx, cy = x + w // 2, y + h // 2
    if cid == 1:
        d.rectangle([cx - 52, y + 14, cx + 52, y + h], fill=(210, 200, 180))
        for i in range(4): d.rectangle([cx - 44 + i * 24, y + h - 16, cx - 30 + i * 24, y + h - 3], fill=NAVY)
        d.polygon([(cx - 52, y + 14), (cx, y + 4), (cx + 52, y + 14)], fill=RED)
        d.line([x + 8, y + 4, cx - 6, y + 12], fill=INK, width=3)
        for dx in (-18, 0, 18): d.ellipse([cx + dx - 9, y + 2, cx + dx + 9, y + 16], fill=(120, 120, 125))
    elif cid == 2:
        d.polygon([(x + 6, y + h), (cx - 30, y + 4), (cx + 6, y + h)], fill=(110, 130, 150))
        d.polygon([(cx - 44, y + 22), (cx - 30, y + 4), (cx - 16, y + 22)], fill=WHITE)
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(70, 140, 190))
        d.polygon([(cx + 22, y + h - 4), (cx + 40, y + h - 24), (cx + 58, y + h - 4)], fill=RED)
    elif cid == 3:
        d.rectangle([x, y + h - 13, x + w, y + h], fill=(40, 110, 160))
        d.polygon([(cx - 58, y + h - 14), (cx + 58, y + h - 14), (cx + 44, y + h - 26), (cx - 44, y + h - 26)], fill=(60, 60, 66))
        d.rectangle([cx - 40, y + 8, cx + 30, y + h - 26], fill=RED)
        d.ellipse([cx + 62, y + h - 22, cx + 78, y + h - 6], fill=INK)
        for a in range(0, 360, 60):
            d.line([cx + 70, y + h - 14, cx + 70 + 11 * math.cos(math.radians(a)), y + h - 14 + 11 * math.sin(math.radians(a))], fill=INK, width=2)
    elif cid == 4:
        d.rectangle([x, y + h - 8, x + w, y + h - 5], fill=INK)
        for i in range(3):
            bx = cx - 66 + i * 46
            d.rectangle([bx, y + 12, bx + 42, y + h - 8], fill=(52, 84, 52))
            for j in range(3): d.rectangle([bx + 5 + j * 13, y + 17, bx + 13 + j * 13, y + 26], fill=(255, 214, 120))
    elif cid == 5:
        d.ellipse([cx - 62, cy - 17, cx - 28, cy + 17], fill=GOLD, outline=INK, width=2)
        d.text((cx - 54, cy - 14), "B", font=F(SERIF_B, 26), fill=INK)
        pts = [(cx - 14, y + 6), (cx + 8, y + 12), (cx + 24, y + 9), (cx + 46, y + h - 8), (cx + 66, y + h - 4)]
        d.line(pts, fill=RED, width=4)
        d.polygon([(cx + 66, y + h - 4), (cx + 54, y + h - 6), (cx + 62, y + h - 14)], fill=RED)
    elif cid == 6:
        d.polygon([(cx - 56, y + 16), (cx, y + 3), (cx + 56, y + 16)], fill=NAVY)
        for i in range(5): d.rectangle([cx - 48 + i * 22, y + 18, cx - 40 + i * 22, y + h - 6], fill=PAPER)
        d.rectangle([cx - 58, y + h - 6, cx + 58, y + h - 2], fill=NAVY)
        d.line([cx + 34, y + h - 20, cx + 52, y + h - 30], fill=(120, 80, 40), width=4)
        d.rectangle([cx + 46, y + h - 36, cx + 60, y + h - 26], fill=(120, 80, 40))
    elif cid == 7:
        d.ellipse([x + 12, y + h - 30, x + 46, y + h + 4], fill=(70, 140, 200))
        d.arc([x + 4, y - 6, x + w - 30, y + h + 16], 300, 80, fill=(255, 214, 120), width=3)
        d.rectangle([cx + 6, cy - 6, cx + 34, cy + 6], fill=WHITE)
        d.rectangle([cx - 26, cy - 3, cx + 4, cy + 3], fill=(90, 130, 200))
        d.rectangle([cx + 36, cy - 3, cx + 66, cy + 3], fill=(90, 130, 200))
    elif cid == 8:
        d.ellipse([x + 16, y + 4, x + 50, y + 38], fill=GOLD, outline=RED, width=2)
        for r in range(3):
            yy = y + h - 20 + r * 7
            pts = [(x + 60 + i * 8, yy + 3 * math.sin(i / 2.2 + r)) for i in range(16)]
            d.line(pts, fill=(40, 110, 170), width=3)
    elif cid == 9:
        d.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 140, 180))
        for i in range(4):
            bx = x + 14 + i * ((w - 28) // 4)
            d.polygon([(bx, y + h - 8), (bx + 20, y + 8), (bx + 40, y + h - 8)], fill=PAPER if i % 2 else SAND)
            d.polygon([(bx + 15, y + h - 8), (bx + 20, y + h - 20), (bx + 25, y + h - 8)], fill=NAVY)
    elif cid == 10:
        d.arc([cx - 34, y, cx + 34, y + 30], 180, 360, fill=(190, 120, 80))
        d.rectangle([cx - 58, y + 15, cx + 58, y + h - 2], fill=(220, 190, 160))
        for i in range(6): d.rectangle([cx - 50 + i * 18, y + 18, cx - 42 + i * 18, y + h - 4], fill=NAVY)
        d.line([cx, y + 2, cx, y - 2], fill=INK, width=2)
    elif cid == 11:
        d.arc([cx - 62, y - 8, cx + 62, y + 52], 180, 360, fill=NAVY)
        d.line([cx, y + 22, cx, y + h - 8], fill=NAVY, width=4)
        d.arc([cx, y + h - 18, cx + 16, y + h - 2], 0, 180, fill=NAVY, width=4)
        d.ellipse([cx - 34, y + h - 14, cx - 20, y + h - 2], fill=TEAL)
        d.ellipse([cx + 22, y + h - 16, cx + 40, y + h - 2], fill=RED)
    elif cid == 12:
        d.polygon([(cx - 26, y + 4), (cx + 26, y + 4), (cx + 26, cy + 4), (cx, y + h - 3), (cx - 26, cy + 4)], fill=NAVY)
        d.rectangle([cx - 11, cy - 2, cx + 11, cy + 14], fill=GOLD)
        d.arc([cx - 9, cy - 16, cx + 9, cy + 2], 180, 360, fill=GOLD, width=4)
        d.ellipse([cx - 3, cy + 3, cx + 3, cy + 9], fill=INK)
    elif cid == 13:
        d.rectangle([x, y + h - 11, x + w, y + h], fill=(40, 110, 160))
        d.polygon([(cx - 62, y + h - 12), (cx + 62, y + h - 12), (cx + 46, y + h - 24), (cx - 46, y + h - 24)], fill=(90, 100, 110))
        d.rectangle([cx - 16, y + 6, cx + 18, y + h - 24], fill=(120, 130, 140))
        d.line([cx + 2, y + 6, cx + 2, y + 1], fill=INK, width=3)
        d.arc([x + w - 34, y + 6, x + w - 12, y + 28], 20, 160, fill=INK, width=3)
        d.line([x + w - 23, y + 4, x + w - 23, y + 24], fill=INK, width=3)

def card(cid, x, y, w, h, big=False):
    kick, head, body, src, badge, why = CARDS[cid]
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=(190, 175, 140), width=1)
    d.rectangle([x, y, x + w, y + 4], fill=RED if cid in (1, 2, 3) else TEAL)
    sh = 46 if big else 30
    scene(cid, x + 6, y + 8, w - 12, sh)
    d.ellipse([x + 8, y + 10, x + 34, y + 36], fill=RED if cid in (1, 2, 3) else NAVY)
    t = str(cid); fnum = F(SANS_B, 16)
    d.text((x + 21 - d.textlength(t, font=fnum) / 2, y + 14), t, font=fnum, fill=WHITE)
    cy = y + 12 + sh
    d.text((x + 8, cy), kick, font=F(SANS_B, 11), fill=RED); cy += 15
    cy = text_block(x + 8, cy, head, F(SERIF_B, 16 if big else 13), w - 16, leading=18 if big else 15, max_lines=3 if big else 2)
    cy = text_block(x + 8, cy + 1, body, F(SANS, 12 if big else 11), w - 16, fill=(52, 52, 56),
                    leading=14 if big else 13, max_lines=6 if big else 4)
    if why:
        cy = text_block(x + 8, cy + 2, why, F(SANS_B, 11), w - 16, fill=NAVY, leading=13, max_lines=2)
    bf = F(SANS_B, 10); bw = d.textlength(badge, font=bf) + 10
    d.rectangle([x + w - bw - 6, y + h - 20, x + w - 6, y + h - 5], fill=BADGE_COL[badge])
    d.text((x + w - bw - 1, y + h - 18), badge, font=bf, fill=WHITE)
    d.text((x + 8, y + h - 18), src, font=F(SANS, 10), fill=GREY)

# b65 card order: leads 2-1-3, then two shuffled rows of five
gap = 8; x0 = 10; usable = W - 20
lw = (usable - 2 * gap) // 3
for i, cid in enumerate([2, 1, 3]):
    card(cid, x0 + i * (lw + gap), 210, lw, 198, big=True)
sw = (usable - 4 * gap) // 5
for i, cid in enumerate([7, 5, 9, 4, 11]):
    card(cid, x0 + i * (sw + gap), 414, sw, 156)
for i, cid in enumerate([13, 6, 10, 8, 12]):
    card(cid, x0 + i * (sw + gap), 576, sw, 156)

# ---------- bottom band: dot map left, ALSO right, DATE CHECK under map ----------
by = 738
d.rectangle([0, by - 4, W, by], fill=NAVY)
# coarse continent polygons in lon/lat
LAND = [
 [(-168,66),(-140,70),(-125,72),(-110,68),(-95,69),(-85,66),(-80,73),(-75,62),(-65,60),(-55,52),(-65,45),(-70,42),(-74,40),(-76,35),(-80,32),(-81,26),(-84,30),(-89,30),(-94,29),(-97,26),(-97,16),(-92,15),(-87,13),(-83,9),(-79,9),(-77,7),(-83,15),(-87,21),(-90,21),(-97,16),(-105,20),(-110,24),(-114,30),(-117,33),(-122,37),(-124,46),(-130,55),(-150,60),(-165,60)],
 [(-79,9),(-72,12),(-64,10),(-52,5),(-44,-3),(-35,-8),(-39,-13),(-41,-23),(-48,-26),(-52,-33),(-58,-39),(-65,-41),(-65,-45),(-68,-50),(-69,-54),(-71,-54),(-74,-50),(-73,-44),(-73,-37),(-71,-30),(-70,-20),(-70,-18),(-75,-15),(-79,-8),(-80,-4),(-80,1),(-77,4)],
 [(-17,15),(-10,31),(0,36),(10,37),(20,32),(30,31),(33,28),(35,24),(38,22),(40,15),(43,12),(48,11),(51,12),(48,5),(42,-2),(40,-10),(36,-20),(33,-26),(28,-33),(20,-35),(17,-32),(15,-27),(12,-18),(13,-12),(9,-1),(9,4),(-8,4),(-13,8),(-17,12)],
 [(-9,43),(-2,49),(0,51),(5,53),(8,55),(8,57),(18,56),(21,60),(25,66),(30,70),(45,68),(60,69),(75,72),(95,76),(110,74),(130,72),(150,70),(170,67),(178,66),(162,60),(156,52),(142,50),(140,40),(129,38),(122,38),(120,32),(122,28),(114,22),(108,16),(106,9),(103,2),(100,6),(98,10),(94,17),(91,22),(88,22),(85,19),(80,15),(77,8),(73,16),(68,23),(61,25),(57,26),(52,26),(50,29),(48,30),(44,29),(42,20),(40,15),(43,12),(39,21),(35,28),(36,36),(30,36),(27,37),(23,36),(19,40),(15,38),(12,44),(7,44),(3,43),(0,39),(-2,37),(-6,36),(-9,37),(-9,43)],
 [(113,-22),(114,-28),(115,-34),(118,-35),(124,-33),(130,-32),(136,-35),(140,-38),(145,-38),(150,-37),(153,-30),(153,-25),(150,-22),(146,-19),(143,-15),(142,-11),(140,-17),(136,-15),(135,-12),(132,-11),(126,-14),(122,-17),(118,-20),(113,-22)],
]
def in_poly(lon, lat, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

mx, my, mw, mh = 10, by + 8, 330, 172
d.rectangle([mx, my, mx + mw, my + mh], fill=(226, 232, 238), outline=NAVY, width=1)
d.text((mx + 8, my + 4), "WHERE IT HAPPENED", font=F(SANS_B, 12), fill=NAVY)
for gy in range(24):
    lat = 78 - gy * 6.2
    for gx in range(58):
        lon = -172 + gx * 6.1
        if any(in_poly(lon, lat, p) for p in LAND):
            px = mx + 8 + gx * (mw - 16) / 57; py = my + 24 + gy * (mh - 32) / 23
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(96, 130, 110))
PINS = {1:(30,50),2:(84,28),3:(56,26),4:(124,40),5:(-98,39),6:(127,37),7:(-25,-8),
        8:(-158,2),9:(34,31),10:(78,21),11:(10,56),12:(-2,54),13:(45,24)}
for cid, (lon, lat) in PINS.items():
    px = mx + 8 + (lon + 172) / 6.1 * (mw - 16) / 57
    py = my + 24 + (78 - lat) / 6.2 * (mh - 32) / 23
    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
    t = str(cid); fp = F(SANS_B, 10)
    d.text((px - d.textlength(t, font=fp) / 2, py - 6), t, font=fp, fill=WHITE)
# timeline under map
ty = my + mh + 6
d.text((mx, ty), "TIMELINE 02:21 Mackay · daytime Kyiv · 20:14 Clipper", font=F(SANS_B, 10), fill=NAVY)
# coverage bar
regions = [("EUROPE", 9), ("ASIA", 10), ("MIDEAST", 6), ("AMERICAS", 7), ("AFRICA", 2), ("OCEANIA", 2), ("GLOBAL", 5)]
cy2 = ty + 18; cx2 = mx
for name, n in regions:
    wdt = int(n / 41 * mw)
    d.rectangle([cx2, cy2, cx2 + wdt, cy2 + 14], fill=TEAL if name != "GLOBAL" else GOLD)
    cx2 += wdt
d.text((mx, cy2 + 16), "Europe 9 · Asia 10 · MidEast 6 · Americas 7 · rest 9 = 41", font=F(SANS, 10), fill=GREY)

ALSO = [
 "14 El Salvador forces move on gangs — France 24",
 "15 Pope condemns West Bank church arson — AP",
 "16 Nvidia's Huang grilled by Senate on AI chips — AP",
 "17 Gaza force: Morocco, Kosovo, Albania — Reuters",
 "18 Vatican blames Church over abuse victims — Reuters",
 "19 Yamal out until 2027, hamstring injury — Reuters",
 "20 Nobel peace chair removed, first in 125 yrs — BBC",
 "21 Sudan: 19m acutely hungry, UN warns — UN",
 "22 Japan rejects China East China Sea claim — SCMP",
 "23 Eisenkot coalition talks snag on two rabbis — AP",
 "24 Brent settles at $95.53 — Markets",
 "25 Sri Lanka flood toll reaches 355 — Wires",
 "26 Chess: Gukesh-Sindarov 4.5-2.5 — Chess Wires",
 "27 Fort Hood execution path cleared — AP",
 "28 Mackay M5.3 quake, 02:21 UTC — 9 News",
 "29 Haaland 100th home goal; Arsenal 1-1 — Reuters",
 "30 Doncic triple-double, 45 pts; Lakers 129-123 — FLM",
 "31 Hyland 0.6s buzzer-beater, Wolves rally 24 — FLM",
 "32 Snooker: Trump 6-2, Wu 6-5 Ding — Sportradar",
 "33 Knight Riders chase 155, beat Giants — Sportradar",
 "34 Dow +322, seventh straight rise — Reuters",
 "35 Gold +1.6% to $3,662/oz — Reuters",
 "36 Sensex -263, third session, before RBI — Hindu BL",
 "37 Safran buys control of Theon, EUR3.9bn — Reuters",
 "38 Hershey buys BUILT Brands for $2.8bn — Reuters",
 "39 Tech Mahindra: Gemini AI for 50,000 staff — PRN",
 "40 Brain ageing protein + APOE — Mayo · Neuron",
 "41 Colorado blizzard warning, 5-10in on I-25 — NWS",
]
ax = 352
d.text((ax, by + 6), "ALSO TODAY — 28 MORE STORIES (14-41)", font=F(SANS_B, 14), fill=NAVY)
d.rectangle([ax, by + 26, 1014, by + 29], fill=RED)
fa = F(SANS, 11)
for i, line in enumerate(ALSO):
    col, row = divmod(i, 14)
    lx = ax + col * 334; ly = by + 34 + row * 15
    assert d.textlength(line, font=fa) <= 330, line
    num, rest = line.split(" ", 1)
    d.text((lx, ly), num, font=F(SANS_B, 12), fill=RED)
    d.text((lx + 26, ly), rest, font=fa, fill=INK)
# DATE CHECK red box, bottom right
dy = by + 34 + 14 * 15 + 2
d.rectangle([ax, dy, 1014, 1020], fill=(252, 238, 232), outline=RED, width=2)
text_block(ax + 8, dy + 4,
           "DATE CHECK — NOT 3 DEC, LEFT OUT: Mauritania boat 30 Nov · Copernicus +2.05C 2 Dec · Spotify Wrapped 2 Dec · "
           "Buffett 96, Caine 93 (1 Dec) · Kim Beijing arrival 1 Dec · FAO prices 2 Dec",
           F(SANS_B, 11), 646, fill=RED, leading=14, max_lines=2)
d.text((10, 1004), "Sources on every story · CLAIM labelled", font=F(SANS, 10), fill=GREY)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, os.path.getsize(out))
