# PolyDash

Programlamaya Giriş dersinde Python ve Pygame ile yaptığım bir uzay oyunu. Amaç, hareket eden engellere çarpmadan yeşil parçaların hepsini toplamak.

Vizede teslim ettiğim sürümde her seviyede tek bir engel vardı. Daha sonra seviye ilerledikçe engel sayısını ve hızını artırdım. İki sürümü karşılaştırmak istersen ilkini [v1-vize-surumu](v1-vize-surumu/) klasörüne koydum.

![Oynanış](images/polydash_play.png)

## Nasıl oynanıyor?

| Tuş | İşlevi |
|---|---|
| `W` `A` `S` `D` | Hareket |
| `SPACE` | Dash (kısa süreli hız + dokunulmazlık) |
| `ENTER` | Başla / yeniden başlat |

Üç canın var. Bir engele çarptığında bir can kaybedip ekranın ortasına dönüyorsun. Kısa bir süre de dokunulmaz oluyorsun.

Hareket ederken boşluk tuşuna basarsan hızlanıp engellerin arasından geçebilirsin. Bu hareket tüm enerji çubuğunu tüketiyor. Tekrar kullanmak için üç yeşil parça toplaman gerekiyor.

Üçüncü seviyeden itibaren ekranın kenarında kırmızı bir işaret de çıkıyor. Meteor o yönden, uyarı çıktığı anda bulunduğun noktaya doğru geliyor.

## Çarpışmayı nasıl hesapladım?

Engeller döndüğü için şekillerin köşe noktalarını kullanarak çarpışmayı hesaplamak istedim. Bunun için **Ayıran Eksen Teoremi’ni (SAT)** uyguladım.

1. `kenar_normalleri()` ile iki çokgenin kenarlarına dik eksenleri buluyorum.
2. `izduser()` ile her iki şeklin aynı eksen üzerinde kapladığı aralığı hesaplıyorum.
3. Tek bir eksende bile aralıklar birbirinden ayrıysa `sat_carpisma()` çarpışma olmadığını bildiriyor. Aksi durumda `carp()` en az örtüşme olan ekseni kullanarak şekilleri birbirinden ayırıyor.

**Henüz çözemediğim bir durum var.** Bazen yıldızın iki kolu arasından geçerken boşlukta olsan bile oyun çarptığını sayıyor. Kullandığım yöntem dışbükey çokgenlerde çalışıyor. Yıldız ve hilal gibi içbükey şekilleri daha küçük dışbükey parçalara ayırıp her birini ayrı ayrı kontrol etmeyi denemek istiyorum.

## Çalıştırma

Python 3.8+ ve pygame gerekir.

```bash
git clone https://github.com/ridvan-ozturk/PolyDash-Game.git
cd PolyDash-Game
python -m pip install -r requirements.txt
python PolyDash.py
```

## Kod ve rapor

[Güncel oyun kodu](PolyDash.py) · [Proje raporu](PolyDash_Rapor.pdf) · [Vize sürümü](v1-vize-surumu/)

İleride en yüksek skoru bir dosyada saklamak, ses efektleri eklemek ve tuşları oyun menüsünde göstermek istiyorum.

## Ders

Programlamaya Giriş, Bursa Uludağ Üniversitesi TBMYO, Robotik ve Yapay Zekâ (Kasım 2025).
