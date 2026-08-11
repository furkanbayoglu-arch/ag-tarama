#!/usr/bin/env python3
"""
Ağ Envanteri — kendi kurumsal ağınızdaki bağlı cihazları anlık listeler.

Her cihaz için: IP, MAC, üretici (Apple/Samsung vb.), varsa isim gösterir.
Sonucu ekrana yazar ve zaman damgalı bir .md raporuna kaydeder.

────────────────────────────────────────────────────────────────────
KURULUM (macOS, tek sefer):
    brew install nmap
    # (brew yoksa: https://brew.sh adresinden Homebrew kurun)

KULLANIM:
    # 1) Şu an bağlı olduğunuz ağı otomatik bul ve tara:
    sudo python3 ag_tarama.py

    # 2) Belirli ağ(lar)ı tara (7 ayrı ağınız için):
    sudo python3 ag_tarama.py 192.168.10.0/24 192.168.20.0/24

sudo neden gerekli: MAC adresi ve üretici bilgisi ancak yönetici
haklarıyla (ARP) doğru okunur. sudo'suz da çalışır ama MAC eksik olur.
────────────────────────────────────────────────────────────────────

ÖNEMLİ — 7 AYRI AĞINIZ İÇİN:
Bu Mac yalnızca ERİŞEBİLDİĞİ ağları tarayabilir. Ağlarınız (yemekhane,
cafe, depo...) birbirinden yalıtılmış VLAN'larsa iki yol var:
  A) Mac'i sırayla her ağa bağlayıp scripti çalıştırın, VEYA
  B) Router/firewall bu ağlar arası yönlendirmeye izin veriyorsa,
     tüm subnet'leri argüman olarak verip tek seferde tarayın.
Subnet'lerini bilmiyorsanız, her ağa bağlıyken 'ipconfig getifaddr en0'
komutu size o ağdaki IP'nizi verir; ilk üç blok ağın adresidir.
"""

import datetime
import ipaddress
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CIKTI_KLASORU = Path("ag_raporlari")


def komut_var(ad: str) -> bool:
    return shutil.which(ad) is not None


def yerel_subnetler() -> list[str]:
    """macOS'ta aktif arayüzlerin subnet'lerini (CIDR) otomatik bulur."""
    subnetler = []
    try:
        ciktilar = subprocess.check_output(["ifconfig"], text=True)
    except Exception:
        return subnetler

    blok = ""
    for satir in ciktilar.splitlines():
        if satir and not satir.startswith((" ", "\t")):
            blok = satir.split(":")[0]
        m = re.search(r"inet (\d+\.\d+\.\d+\.\d+) netmask (0x[0-9a-f]+)", satir)
        if m and blok not in ("lo0",):
            ip = m.group(1)
            if ip.startswith("127."):
                continue
            maske_hex = int(m.group(2), 16)
            prefix = bin(maske_hex).count("1")
            ag = ipaddress.ip_network(f"{ip}/{prefix}", strict=False)
            subnetler.append(str(ag))
    return sorted(set(subnetler))


def tara(cidr: str) -> list[dict]:
    """nmap -sn ile ping/ARP taraması; cihaz listesi döner."""
    print(f"\n🔍 Taranıyor: {cidr} (biraz sürebilir...)")
    try:
        cikti = subprocess.check_output(
            ["nmap", "-sn", "-oX", "-", cidr],
            text=True, stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError as e:
        print(f"   ✗ nmap hatası: {e}")
        return []

    cihazlar = []
    kok = ET.fromstring(cikti)
    for host in kok.findall("host"):
        if host.find("status").get("state") != "up":
            continue
        ip = mac = uretici = isim = ""
        for adr in host.findall("address"):
            tur = adr.get("addrtype")
            if tur == "ipv4":
                ip = adr.get("addr")
            elif tur == "mac":
                mac = adr.get("addr")
                uretici = adr.get("vendor", "")
        hn = host.find("hostnames/hostname")
        if hn is not None:
            isim = hn.get("name", "")
        cihazlar.append({"ip": ip, "mac": mac, "uretici": uretici, "isim": isim})

    cihazlar.sort(key=lambda d: tuple(int(x) for x in d["ip"].split(".")) if d["ip"] else ())
    return cihazlar


def tablo_yaz(cihazlar: list[dict]) -> str:
    basliklar = ["IP", "MAC", "Üretici", "İsim"]
    satirlar = [[c["ip"], c["mac"] or "-", c["uretici"] or "-", c["isim"] or "-"] for c in cihazlar]
    genislik = [max(len(basliklar[i]), *(len(s[i]) for s in satirlar)) if satirlar else len(basliklar[i]) for i in range(4)]

    def cizgi(hucreler):
        return "| " + " | ".join(h.ljust(genislik[i]) for i, h in enumerate(hucreler)) + " |"

    parcalar = [cizgi(basliklar), "|" + "|".join("-" * (genislik[i] + 2) for i in range(4)) + "|"]
    parcalar += [cizgi(s) for s in satirlar]
    return "\n".join(parcalar)


def main() -> None:
    if not komut_var("nmap"):
        print("✗ nmap bulunamadı. Kurmak için:  brew install nmap")
        sys.exit(1)

    hedefler = sys.argv[1:] or yerel_subnetler()
    if not hedefler:
        print("✗ Taranacak ağ bulunamadı. Bir subnet verin, ör:")
        print("    sudo python3 ag_tarama.py 192.168.1.0/24")
        sys.exit(1)

    print(f"Taranacak ağ(lar): {', '.join(hedefler)}")
    zaman = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    CIKTI_KLASORU.mkdir(exist_ok=True)
    dosya = CIKTI_KLASORU / f"ag_raporu_{datetime.datetime.now():%Y%m%d_%H%M%S}.md"
    rapor = [f"# Ağ Envanteri — {zaman}\n"]
    toplam = 0

    for cidr in hedefler:
        cihazlar = tara(cidr)
        toplam += len(cihazlar)
        print(f"   ✓ {len(cihazlar)} cihaz bulundu")
        print(tablo_yaz(cihazlar))
        rapor.append(f"\n## {cidr} — {len(cihazlar)} cihaz\n\n{tablo_yaz(cihazlar)}\n")

    rapor.insert(1, f"\n**Toplam {toplam} cihaz** — {len(hedefler)} ağ tarandı.\n")
    dosya.write_text("\n".join(rapor), encoding="utf-8")
    print(f"\n📄 Rapor kaydedildi: {dosya}")


if __name__ == "__main__":
    main()
