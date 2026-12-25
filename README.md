# PolyDash

Pygame ile yazılmış, hızlı tempolu bir uzay arenası hayatta kalma oyunu. Engellerden kaç, yeşil parçaları topla, seviyeyi geç. Oyunun asıl teknik kısmı, çarpışma algılamayı **Separating Axis Theorem (SAT)** ile sıfırdan yazmak.

![Oynanış](images/polydash_play.png)

## Oyun

Oyuncu, ekranda sürekli hareket eden poligon şeklindeki engellerin arasında dolaşır. Her seviyede ekrandaki tüm yeşil parçaları toplayınca bir üst seviyeye geçilir. Seviye arttıkça daha fazla ve daha hızlı engel gelir.

| Tuş | İşlevi |
|---|---|
| `W` `A` `S` `D` | Hareket |
| `SPACE` | Dash (kısa süreli hız + dokunulmazlık) |
| `ENTER` | Başla / yeniden başlat |

**Mekanikler**

- **3 can.** Engele çarpınca bir can gider, oyuncu merkeze döner ve kısa süre dokunulmaz olur.
- **Dash barı.** Dash tüm barı harcar. Her yeşil parça barın üçte birini doldurur, yani yeniden dash atmak için 3 parça toplamak gerekir; bu da risk alıp parça toplamayı teşvik eder.
- **Meteor (seviye 3+).** Ekran dışından oyuncunun o anki konumuna doğru bir meteor yollanır. Meteor girmeden önce kenarda bir uyarı belirir, böylece tepki vermek için süre kalır.
- **Prosedürel engeller.** Yıldız, altıgen, asteroit, hilal ve meteor şekilleri `random` ile her seferinde farklı üretilir.
- **Görsel efektler.** Dash izi, parça toplayınca saçılan parçacıklar, kayan yıldız arka planı.

## Teknik not: SAT çarpışma algılama

İki poligon arasında onları ayıran bir eksen bulunabiliyorsa çarpışma yoktur. Kodda bu şöyle işliyor:

1. `kenar_normalleri()` iki poligonun her kenarından bir test ekseni çıkarır.
2. `izduser()` iki şekli de bu eksene izdüşürür ve `(min, max)` aralığını verir.
3. Herhangi bir eksende aralıklar ayrıksa `sat_carpisma()` `None` döner. Hiçbir eksen ayıramazsa çarpışma vardır ve en az örtüşen eksen ile örtüşme miktarı döner; `carp()` bunu şekilleri birbirinden itmek için kullanır.

**Bilinen sınırlama:** SAT matematiksel olarak sadece konveks şekillerde doğrudur. Yıldız ve hilal gibi konkav şekiller bu oyunda dışbükey kabukları gibi davranır, yani oyuncu yıldızın iç boşluğuna girdiğinde de çarpışma algılanabilir. İdeal çözüm konkav şekli konveks parçalara (üçgenlere) ayırıp her parçayı ayrı test etmektir; proje kapsamı için bu yapılmadı. Bu da yapılacaklar listesinde.

## Çalıştırma

Python 3.8+ ve pygame gerekir.

```bash
git clone https://github.com/ridvan-ozturk/PolyDash-Game.git
cd PolyDash-Game
python -m pip install -r requirements.txt
python PolyDash.py
```

## Dosyalar

| Yol | Açıklama |
|---|---|
| `PolyDash.py` | Oyunun güncel sürümü |
| `PolyDash_Rapor.pdf` | Proje raporu (SAT, meteor sistemi, karşılaşılan zorluklar) |
| `v1-vize-surumu/` | Vize teslimindeki ilk sürüm ve raporu. Güncel sürümde seviye başına engel sayısı artıyor, vizede sabit 1 engel var |

## Geliştirme fikirleri

- [ ] Konkav şekiller için konveks ayrıştırma (convex decomposition)
- [ ] En yüksek skorun dosyaya kaydedilmesi
- [ ] Ses efektleri
- [ ] Oyun içi menüde kontrol ekranı

## Ders

Programlamaya Giriş, Bursa Uludağ Üniversitesi TBMYO, Robotik ve Yapay Zeka (Kasım 2025).
