
import json
import os
from difflib import SequenceMatcher
import unicodedata

def normalize_turkish(text):
    # Türkçe karakterleri ASCII'ye normalize et
    return unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')

# JSON dosyası yoksa boş bir dict oluştur
if not os.path.exists("cevaplar.json"):
    with open("cevaplar.json", "w", encoding="utf-8") as file:
        json.dump({}, file, ensure_ascii=False, indent=4)

# JSON dosyasını oku
with open("cevaplar.json", "r", encoding="utf-8") as file:
    cevaplar = json.load(file)

print("Chatbot hazır! Çıkmak için 'çık' yazabilirsin.")

def en_yakin_soru(soru, cevaplar, threshold=0.7):
    en_yakin = None
    max_oran = 0
    soru_norm = normalize_turkish(soru.lower())
    for kayit in cevaplar.keys():
        kayit_norm = normalize_turkish(kayit.lower())
        oran = SequenceMatcher(None, soru_norm, kayit_norm).ratio()
        if oran > max_oran:
            max_oran = oran
            en_yakin = kayit
    if max_oran >= threshold:
        return en_yakin
    return None

# Sonsuz döngü
while True:
    soru = input("Sen: ").lower()
    
    # Çıkış kontrolünü en başta yapıyoruz
    if soru == "çık":
        print("Chatbot: Görüşmek üzere 👋")
        break
    
    # Düzeltme modu
    if soru == "düzelt":
        duzelt_soru = input("Hangi soruyu düzeltmek istiyorsunuz? ").lower()
        if duzelt_soru in cevaplar:
            yeni_cevap = input(f"'{duzelt_soru}' için yeni cevabı yazın: ")
            cevaplar[duzelt_soru] = yeni_cevap
            # JSON dosyasına kaydet
            with open("cevaplar.json", "w", encoding="utf-8") as file:
                json.dump(cevaplar, file, ensure_ascii=False, indent=4)
            print("Chatbot: Cevap düzeltildi!")
        else:
            print("Chatbot: Bu soru kayıtlı değil.")
        continue
    
    yakin = en_yakin_soru(soru, cevaplar, threshold=0.6)
    
    if yakin:
        print("Chatbot:", cevaplar[yakin])
    else:
        print("Chatbot: Bu soruya cevabım yok.")
        yeni_cevap = input("Bunun cevabını öğretmek ister misin? (cevabı yaz): ")
        
        # Yeni cevabı ekle
        cevaplar[soru] = yeni_cevap
        
        # JSON dosyasına kaydet
        with open("cevaplar.json", "w", encoding="utf-8") as file:
            json.dump(cevaplar, file, ensure_ascii=False, indent=4)
        
        # Öğretim loguna ekle
        with open("chatbot_verileri.txt", "a", encoding="utf-8") as log_file:
            log_file.write(f"Soru: {soru}\nCevap: {yeni_cevap}\n\n")
        
        print("Chatbot: Yeni cevap kaydedildi!")

