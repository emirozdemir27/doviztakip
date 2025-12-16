import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import os

# Döviz kurları (1 USD, 1 EUR, 1 GBP kaç TRY)
def doviz_getir():
    # Her bir para birimi için TRY karşılığı ayrı ayrı çekelim
    kurlar = {}
    for para_birimi in ["USD", "EUR", "GBP"]:
        url = f"https://api.frankfurter.app/latest?from={para_birimi}&to=TRY"
        response = requests.get(url)
        if response.status_code != 200:
            print(f"{para_birimi} API'si çalışmıyor, kod:", response.status_code)
            continue
        data = response.json()
        kurlar[para_birimi] = data["rates"]["TRY"]
    return kurlar

# Bitcoin fiyatı CoinGecko API ile
def btc_getir():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    response = requests.get(url)
    if response.status_code != 200:
        print("Bitcoin API'si çalışmıyor, kod:", response.status_code)
        return None
    return response.json()

def guncel_fiyatlari_yazdir():
    doviz_kurlari = doviz_getir()
    btc_veri = btc_getir()

    print("\n💱 Güncel Kurlar (1 birim para birimi kaç TRY):\n")
    if doviz_kurlari:
        for kur, deger in doviz_kurlari.items():
            print(f"1 {kur} = {deger:.4f} TRY")
    else:
        print("Döviz verisi alınamadı.")

    if btc_veri:
        btc_fiyat = (btc_veri.get("bitcoin", {}).get("usd"))
        if btc_fiyat:
            formatted_btc = f"{int(btc_fiyat):,}".replace(",", ".")
            print(f"1 BTC : {formatted_btc} $")
        else:
            print("Bitcoin verisi alınamadı.")
    else:
        print("Bitcoin verisi alınamadı.")

if __name__ == "__main__":
    guncel_fiyatlari_yazdir()

def aylik_en_yuksek_en_dusuk(para_birimi):
    today = datetime.today()
    one_month_ago = today - timedelta(days=30)
    start = one_month_ago.strftime("%Y-%m-%d")
    end = today.strftime("%Y-%m-%d")

    url = f"https://api.frankfurter.app/{start}..{end}?from={para_birimi}&to=TRY"
    response = requests.get(url)

    if response.status_code != 200:
        print(f"{para_birimi} API hatası:", response.status_code)
        return None, None

    data = response.json()
    fiyatlar = [v["TRY"] for v in data.get("rates", {}).values()]
    if not fiyatlar:
        print(f"{para_birimi} için veri bulunamadı.")
        return None, None

    return min(fiyatlar), max(fiyatlar)

# Örnek kullanım:
for kur in ["USD", "EUR", "GBP"]:
    en_dusuk, en_yuksek = aylik_en_yuksek_en_dusuk(kur)
    if en_dusuk and en_yuksek:
        print(f"{kur} 1 aylık en düşük: {en_dusuk:.4f} TRY, en yüksek: {en_yuksek:.4f} TRY")


