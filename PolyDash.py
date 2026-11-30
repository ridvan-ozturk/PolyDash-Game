import math, random, sys, pygame
from pygame.math import Vector2 as Vec

pygame.init()  #Tüm modülleri çalıştırır
Genişlik, Yükseklik = 1000, 700
ekran = pygame.display.set_mode((Genişlik, Yükseklik))
pygame.display.set_caption("Polydash")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 22)

# ====================== SAT ÇARPIŞMA ======================

def saat_yonu_duzelt(verts):
    alan = 0
    for i in range(len(verts)):
        x1, y1 = verts[i]
        x2, y2 = verts[(i+1) % len(verts)]
        alan += x1*y2 - x2*y1
    if alan < 0:
        verts.reverse()
    return verts

def kenar_normalleri(verts):
    norm = []
    for i in range(len(verts)):
        e = verts[(i+1) % len(verts)] - verts[i]
        if e.length_squared() > 1e-9:
            norm.append(Vec(-e.y, e.x).normalize())
    return norm

def izduser(verts, eksen):
    nok = [v.dot(eksen) for v in verts]
    return min(nok), max(nok)

def sat_carpisma(A, B):
    min_ol, eniyi = float("inf"), None
    for verts in (A, B):
        for eksen in kenar_normalleri(verts):
            minA, maxA = izduser(A, eksen)
            minB, maxB = izduser(B, eksen)
            if maxA < minB or maxB < minA:
                return None
            ort = min(maxA, maxB) - max(minA, minB)
            if ort < min_ol:
                min_ol, eniyi = ort, eksen

    if eniyi is None:
        return None

    cA = sum(A, Vec()) / len(A)
    cB = sum(B, Vec()) / len(B)
    if (cA - cB).dot(eniyi) < 0:
        eniyi = -eniyi

    return eniyi, min_ol


# ================ ŞEKİLLER =================

# --- FIX: sekil_yildiz içindeki randint hatası düzeltildi
def sekil_yildiz():
    n = random.randint(5, 8)
    r1 = random.randint(30, 60)   # iç yarıçap
    r2 = random.randint(50, 90)   # dış yarıçap
    v, bas = [], random.random() * math.tau
    for i in range(2*n):
        r = r1 if i % 2 == 0 else r2
        a = bas + i * math.pi/n
        v.append(Vec(math.cos(a)*r, math.sin(a)*r))
    return saat_yonu_duzelt(v)

def sekil_altiGenişlik():
    r = random.randint(25, 45)
    return saat_yonu_duzelt([Vec(math.cos(i*math.pi/3)*r, math.sin(i*math.pi/3)*r) for i in range(6)])

def sekil_asteroit():
    n = random.randint(7, 10)
    v = []
    for i in range(n):
        a = i * 2*math.pi/n
        r = random.randint(25,45)*(0.7+random.random()*0.4)
        v.append(Vec(math.cos(a)*r, math.sin(a)*r))
    return saat_yonu_duzelt(v)

def sekil_hilal():
    v, R = [], random.randint(35, 55)
    r = R * random.uniform(0.45, 0.75)
    for i in range(18):
        a = math.pi*1.1 + (i/17)*math.pi*-0.9
        v.append(Vec(math.cos(a)*R, math.sin(a)*R))
    for i in range(18):
        a = math.pi*0.2 + (i/17)*math.pi*0.9
        v.append(Vec(math.cos(a)*r + R*0.35, math.sin(a)*r))
    return saat_yonu_duzelt(v)

def sekil_buYükseklik_meteor():
    n = random.randint(11, 15)
    R = random.randint(55, 75)
    v = []
    for i in range(n):
        a = i * 2*math.pi/n
        r = R*(0.75 + random.random()*0.35)
        v.append(Vec(math.cos(a)*r, math.sin(a)*r))
    return saat_yonu_duzelt(v)


# =================== POLİGON SINIFI ===================

class Poligon:
    def __init__(self, verts, pos, renk):
        self.lokal = verts
        self.pos = Vec(pos)
        self.hiz = Vec()
        self.aci = 0
        self.donus_hiz = 0
        self.hedef_aci = 0
        self.renk = renk

    def dunya(self):
        ca, sa = math.cos(self.aci), math.sin(self.aci)
        return [Vec(self.pos.x + p.x*ca - p.y*sa,
                    self.pos.y + p.x*sa + p.y*ca)
                for p in self.lokal]

    def guncelle(self, dt):
        self.pos += self.hiz * dt
        fark = (self.hedef_aci - self.aci + math.pi)%(2*math.pi)-math.pi
        self.aci += fark * 8 * dt + self.donus_hiz * dt

    def ciz(self, dolu=False):
        if dolu:
            pygame.draw.polygon(ekran, self.renk, self.dunya())
        pygame.draw.polygon(ekran, (255,255,255), self.dunya(), 2)


# =================== YILDIZ ARKAPLAN ===================

yildizlar = [(random.randint(0,Genişlik), random.randint(0,Yükseklik), random.randint(1,3))
             for _ in range(130)]

def yildiz_arkaplan(dt):
    for i,(x,y,r) in enumerate(yildizlar):
        y += r*10*dt
        if y > Yükseklik: y = 0
        yildizlar[i] = (x,y,r)
        col = random.randint(200,255)
        pygame.draw.circle(ekran, (col,col,col), (x,y), r)


# =================== OYUNCU (Doğru Yer) ===================

oyuncu_sekil = saat_yonu_duzelt([
    Vec(0,-32), Vec(26,-4), Vec(18,20),
    Vec(0,10), Vec(-18,20), Vec(-26,-4)
])

oyuncu = Poligon(oyuncu_sekil, (Genişlik/2, Yükseklik/2), (180,180,180))


# ===================== ENGEL / PARÇA ====================
def engel_uret(level):
    tipler = [sekil_yildiz, sekil_altiGenişlik, sekil_asteroit, sekil_hilal]
    eng = []
    # Seviye arttıkça düşman sayısı artsın (Örn: Seviye 1'de 2 engel, Seviye 2'de 3 engel)
    for _ in range(1 + level): 
        sek = random.choice(tipler)()
        p = Poligon(sek, (random.randint(80,Genişlik-80), random.randint(80,Yükseklik-80)), (255,230,120))
        h = 70 + 25*level
        p.hiz = Vec(random.uniform(-h,h), random.uniform(-h,h))
        p.donus_hiz = random.uniform(-1.5,1.5)
        eng.append(p)
    return eng

def parca_uret(level):
    par = []
    for _ in range(3+level):
        v = saat_yonu_duzelt([Vec(math.cos(i*1.25)*8, math.sin(i*1.25)*8) for i in range(5)])
        par.append(Poligon(v, (random.randint(50,Genişlik-50), random.randint(50,Yükseklik-50)), (80,255,80)))
    return par


# ====================== METEOR ======================

def meteor_yarat(level, hedef):
    kenar = random.choice(["sol","sag","ust","alt"])
    M = 60
    if kenar == "sol":  bas = Vec(-M, random.uniform(60,Yükseklik-60))
    if kenar == "sag":  bas = Vec(Genişlik+M, random.uniform(60,Yükseklik-60))
    if kenar == "ust":  bas = Vec(random.uniform(60,Genişlik-60), -M)
    if kenar == "alt":  bas = Vec(random.uniform(60,Genişlik-60), Yükseklik+M)

    sek = sekil_buYükseklik_meteor()
    p = Poligon(sek, bas, (210,170,140))

    yon = (hedef - bas)
    if yon.length_squared() == 0: yon = Vec(1,0)
    yon = yon.normalize()

    p.hiz = yon * (280 + level*20)
    p.donus_hiz = random.uniform(-0.8, 0.8)

    return {"poly": p, "durum": "uyari", "sure": 0.8, "kenar": kenar}


# ====================== ÇARPIŞMA ======================

def carp(a, b):
    r = sat_carpisma(a.dunya(), b.dunya())
    if not r: return False
    eksen, der = r
    a.pos += eksen * (der * 0.5)
    b.pos -= eksen * (der * 0.5)
    return True


# =================== GLOBAL DEĞİŞKENLER ===================

durum = "menu"
seviye = 1
can = 3
puan = 0
dokunmaz = 1
dash = 1
dash_maliyet = 1
dash_kazan = 1/3

izler = []
parcaciklar = []

engeller = engel_uret(seviye)
parcalar = parca_uret(seviye)

meteor = None
meteor_bekleme = 0

# ======================= ANA DÖNGÜ =======================

calis = True
while calis:
    dt = clock.tick(60)/1000
    tus = pygame.key.get_pressed()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            calis = False

    # ============ MENÜ ============
    if durum == "menu":
        ekran.fill((5,8,20))
        yildiz_arkaplan(dt)
        ekran.blit(font.render("POLYDASH",1,(255,255,255)), (Genişlik/2-60, Yükseklik/2-60))
        ekran.blit(font.render("ENTER - Başla",1,(255,255,255)), (Genişlik/2-90, Yükseklik/2))

        if tus[pygame.K_RETURN]:
            seviye = 1; can = 3; puan = 0; dash = 1
            oyuncu.pos = Vec(Genişlik/2, Yükseklik/2); oyuncu.hiz = Vec()
            izler.clear(); parcaciklar.clear()
            engeller = engel_uret(seviye)
            parcalar = parca_uret(seviye)
            meteor = None; meteor_bekleme = 1.5
            durum = "oyun"

        pygame.display.flip()
        continue

    # ============ GAME OVER ============
    if durum == "bitis":
        ekran.fill((5,8,20))
        ekran.blit(font.render("OYUN BİTTİ",1,(255,255,255)), (Genişlik/2-70, Yükseklik/2-40))
        ekran.blit(font.render("ENTER - Yeniden Başlat",1,(255,255,255)), (Genişlik/2-140, Yükseklik/2+10))

        if tus[pygame.K_RETURN]:
            seviye = 1; can = 3; puan = 0; dash = 1
            oyuncu.pos = Vec(Genişlik/2,Yükseklik/2); oyuncu.hiz = Vec()
            izler.clear(); parcaciklar.clear()
            engeller = engel_uret(seviye)
            parcalar = parca_uret(seviye)
            meteor = None; meteor_bekleme=1.5
            durum = "oyun"

        pygame.display.flip()
        continue

    # ============ OYUN ============

    dokunmaz = max(0, dokunmaz - dt)
    meteor_bekleme = max(0, meteor_bekleme - dt)

    # yön
    hareket = Vec(tus[pygame.K_d]-tus[pygame.K_a], tus[pygame.K_s]-tus[pygame.K_w])
    if hareket.length_squared() > 0:
        oyuncu.hedef_aci = math.atan2(hareket.x, -hareket.y)

    # DASH
    if tus[pygame.K_SPACE] and dash >= dash_maliyet:
        if oyuncu.hiz.length() > 0:
            dash -= dash_maliyet
            dokunmaz = 0.4
            oyuncu.hiz = oyuncu.hiz.normalize()*900

    # hareket
    ivme = hareket.normalize()*200 if hareket.length_squared()>0 else Vec()
    oyuncu.hiz += (ivme - oyuncu.hiz) * min(1, 8*dt)
    oyuncu.guncelle(dt)

    # --- FIX: iz ekleme mantığı
    if oyuncu.hiz.length_squared() > 10000:
        izler.append([oyuncu.dunya(), 0.3])

    # --- FIX: sınırlar mantıksal düzeltme
    if oyuncu.pos.x < 20:
        oyuncu.pos.x = 20
        oyuncu.hiz.x = abs(oyuncu.hiz.x) * 0.7
    elif oyuncu.pos.x > Genişlik-20:
        oyuncu.pos.x = Genişlik-20
        oyuncu.hiz.x = -abs(oyuncu.hiz.x) * 0.7

    if oyuncu.pos.y < 20:
        oyuncu.pos.y = 20
        oyuncu.hiz.y = abs(oyuncu.hiz.y) * 0.7
    elif oyuncu.pos.y > Yükseklik-20:
        oyuncu.pos.y = Yükseklik-20
        oyuncu.hiz.y = -abs(oyuncu.hiz.y) * 0.7

    # izleri azalt
    for g in izler[:]:
        g[1] -= dt
        if g[1] <= 0:
            izler.remove(g)

    # engeller
    for e in engeller:
        e.guncelle(dt)
        # --- FIX: engel sınırları
        if e.pos.x < 30:
            e.pos.x = 30
            e.hiz.x = abs(e.hiz.x)
        elif e.pos.x > Genişlik-30:
            e.pos.x = Genişlik-30
            e.hiz.x = -abs(e.hiz.x)

        if e.pos.y < 30:
            e.pos.y = 30
            e.hiz.y = abs(e.hiz.y)
        elif e.pos.y > Yükseklik-30:
            e.pos.y = Yükseklik-30
            e.hiz.y = -abs(e.hiz.y)

    # engel-engel çarpışma
    for i in range(len(engeller)):
        for j in range(i+1, len(engeller)):
            a, b = engeller[i], engeller[j]
            if carp(a, b):
                n = (b.pos - a.pos).normalize()
                va, vb = a.hiz.dot(n), b.hiz.dot(n)
                if va > 0: a.hiz -= n*(va*1.8)
                if vb > 0: b.hiz -= n*(vb*1.8)

    # oyuncu–engel çarpışma
    for e in engeller:
        if carp(oyuncu, e) and dokunmaz == 0:
            can -= 1
            dokunmaz = 1
            oyuncu.pos = Vec(Genişlik/2, Yükseklik/2); oyuncu.hiz = Vec()

    # METEOR
    if seviye >= 3:
        if meteor is None and meteor_bekleme == 0:
            meteor = meteor_yarat(seviye, oyuncu.pos)

    if meteor:
        meteor["sure"] -= dt
        mpoly = meteor["poly"]

        if meteor["durum"] == "uyari":
            if meteor["sure"] <= 0:
                meteor["durum"] = "geliyor"

        elif meteor["durum"] == "geliyor":
            mpoly.guncelle(dt)

            if dokunmaz == 0 and carp(oyuncu, mpoly):
                can -= 1
                dokunmaz = 1
                oyuncu.pos = Vec(Genişlik/2,Yükseklik/2); oyuncu.hiz = Vec()
                meteor = None; meteor_bekleme = 2

            if (mpoly.pos.x < -150 or mpoly.pos.x > Genişlik+150 or
                mpoly.pos.y < -150 or mpoly.pos.y > Yükseklik+150):
                meteor = None
                meteor_bekleme = 1.5

    # PARÇALAR
    for p in parcalar[:]:
        if carp(oyuncu, p):
            parcalar.remove(p)
            puan += 1
            dash = min(1, dash + dash_kazan)

            for _ in range(12):
                aci = random.random()*math.tau
                hiz = Vec(math.cos(aci), math.sin(aci)) * random.randint(80,140)
                parcaciklar.append([Vec(p.pos), hiz, random.uniform(0.3,0.5)])

    # partikül hareket
    for pr in parcaciklar[:]:
        pr[0] += pr[1] * dt
        pr[2] -= dt
        if pr[2] <= 0:
            parcaciklar.remove(pr)

    # LEVEL UP
    if not parcalar:
        seviye += 1
        oyuncu.pos = Vec(Genişlik/2,Yükseklik/2); oyuncu.hiz = Vec()
        dokunmaz = 1
        engeller = engel_uret(seviye)
        parcalar = parca_uret(seviye)

    # ==================== ÇİZİM ====================

    ekran.fill((5,8,20))
    yildiz_arkaplan(dt)

    # izler
    for verts, yas in izler:
        a = int(255 * (yas/0.3))
        surf = pygame.Surface((Genişlik,Yükseklik), pygame.SRCALPHA)
        pygame.draw.polygon(surf, (255,255,255,a), verts, 2)
        ekran.blit(surf, (0,0))

    # partiküller
    for pos, v, yas in parcaciklar:
        pygame.draw.circle(ekran, (200,220,255), (int(pos.x), int(pos.y)), 3)

    # engeller
    for e in engeller:
        e.ciz()

    # parçalar
    for p in parcalar:
        pygame.draw.polygon(ekran, p.renk, p.dunya())
        pygame.draw.polygon(ekran, (255,255,255), p.dunya(), 1)

    # meteor
    if meteor:
        if meteor["durum"] == "geliyor":
            meteor["poly"].ciz(dolu=False)
        else:
            ken = meteor["kenar"]
            px, py = meteor["poly"].pos
            renk = (255,80,80)
            if ken == "sol":   pts = [(30,py-20),(30,py+20),(55,py)]
            if ken == "sag":   pts = [(Genişlik-30,py-20),(Genişlik-30,py+20),(Genişlik-55,py)]
            if ken == "ust":   pts = [(px-20,30),(px+20,30),(px,55)]
            if ken == "alt":   pts = [(px-20,Yükseklik-30),(px+20,Yükseklik-30),(px,Yükseklik-55)]
            pygame.draw.polygon(ekran, renk, pts)

    # oyuncu
    oyuncu.ciz(dolu=True)

    # can
    for i in range(can):
        pygame.draw.circle(ekran, (255,70,70), (30+i*30,30), 10)

    # skor
    ekran.blit(font.render(f"Puan:{puan} Lv:{seviye}",1,(255,255,255)), (260,18))

    # DASH BAR
    pygame.draw.rect(ekran,(50,50,50),(20,60,120,10))
    pygame.draw.rect(ekran,(0,150,255),(20,60,120*dash,10))

    if can <= 0:
        durum = "bitis"

    pygame.display.flip()

pygame.quit()
sys.exit()
