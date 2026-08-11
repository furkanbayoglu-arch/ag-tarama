# Ağ Envanteri — 4B Plaza Enterprise

**Kurumsal ağınızda bağlı olan tüm cihazları anlık olarak listeler.**

⚠️ **UYARI:** Bu tool yalnızca **kendi kurumsal ağınızda** kullanılmalıdır. Başkasının ağını izinsiz taramak yasal sorun doğurabilir.

---

## Özellikleri

✅ Tüm bağlı cihazları (IP, MAC, üretici bilgisi) gösterir  
✅ Her çalıştırıldığında anlık rapor üretir  
✅ 7 ayrı ağı (yemekhane, cafe, depo, vb.) tarayabilir  
✅ Zaman damgalı raporlar kaydeder (`ag_raporlari/` klasörü)  

---

## Kurulum (macOS)

```bash
# Homebrew ile nmap kurun (tek sefer)
brew install nmap

# Script'i klonlayın
git clone https://github.com/furkanbayoglu-arch/ag-tarama.git
cd ag-tarama
```

---

## Kullanım

### **Seçenek 1: Şu an bağlı olduğunuz ağı otomatik tara**

```bash
sudo python3 ag_tarama.py
```

### **Seçenek 2: Belirli ağları tara (7 ağınız için)**

```bash
# Tek ağ
sudo python3 ag_tarama.py 192.168.10.0/24

# Birden fazla ağ (Router arası geçiş varsa)
sudo python3 ag_tarama.py 192.168.10.0/24 192.168.20.0/24 192.168.30.0/24
```

---

## Kendi Ağ Adresini Bulma

```bash
# Bağlı olduğunuz ağdaki IP'nizi gösterir
ipconfig getifaddr en0

# Örnek: 192.168.10.45 
# → Ağ adresi: 192.168.10.0/24
```

---

## Çıktı Örneği

```
🔍 Taranıyor: 192.168.10.0/24 (biraz sürebilir...)
   ✓ 23 cihaz bulundu
| IP             | MAC               | Üretici      | İsim       |
|----------------+-------------------+--------------+------------|
| 192.168.10.1   | aa:bb:cc:dd:ee:ff | Apple        | -          |
| 192.168.10.15  | 11:22:33:44:55:66 | Samsung      | printer    |
| 192.168.10.25  | 77:88:99:aa:bb:cc | TP-Link      | wifi       |
```

📄 **Rapor:** `ag_raporlari/ag_raporu_20260811_143022.md`

---

## ⚠️ Önemli Notlar

1. **sudo gerekli** — MAC adresi ve üretici bilgisi için
2. **VLAN'lar ayrıysa** — Mac'i sırayla her ağa bağlayıp çalıştırın
3. **Sadece erişebildiği ağları tarar** — 7 ağınızı tamamını taramak için hepsi erişilebilir olmalı ya da sırayla bağlanmalı

---

## Şifre Yönetimi

Bu tarama sonrası, büyük ağlardaki şifre paylaşım sorununu çözmek için:

- **WPA2/WPA3-Enterprise (802.1X)** — her kişiye ayrı kimlik bilgisi
- **Misafir VLAN** — ayrı ağ oluştur
- **Network Access Control (NAC)** — bağlanmadan önce cihaz kontrol

---

## Lisans

MIT — Kendi kurumsal ağınızda kullanımı için.

---

## Yardım

```bash
python3 ag_tarama.py --help
# veya
head -32 ag_tarama.py | grep -A 20 '"""'
```

**Sorular?** Kurumsal ağ yöneticisine sorun veya script'i geliştiren takıma ulaş.
