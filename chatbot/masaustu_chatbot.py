import json
import os
from difflib import SequenceMatcher
import unicodedata
import tkinter as tk
from tkinter import messagebox, simpledialog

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

class ChatbotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Chatbot Uygulaması")
        self.root.geometry("500x400")

        # Chat history
        self.chat_history = tk.Text(root, height=15, width=60, state=tk.DISABLED)
        self.chat_history.pack(pady=10)

        # Input frame
        input_frame = tk.Frame(root)
        input_frame.pack(pady=5)

        self.input_entry = tk.Entry(input_frame, width=40)
        self.input_entry.pack(side=tk.LEFT, padx=5)
        self.input_entry.bind("<Return>", self.send_message)

        self.send_button = tk.Button(input_frame, text="Gönder", command=self.send_message)
        self.send_button.pack(side=tk.LEFT)

        # Buttons frame
        button_frame = tk.Frame(root)
        button_frame.pack(pady=5)

        self.duzelt_button = tk.Button(button_frame, text="Düzelt", command=self.duzelt)
        self.duzelt_button.pack(side=tk.LEFT, padx=5)

        self.exit_button = tk.Button(button_frame, text="Çık", command=self.exit_app)
        self.exit_button.pack(side=tk.LEFT)

        self.add_to_history("Chatbot: Merhaba! Sorularınızı yazın. Çıkmak için 'çık' yazın veya Çık butonuna basın.")

    def add_to_history(self, message):
        self.chat_history.config(state=tk.NORMAL)
        self.chat_history.insert(tk.END, message + "\n")
        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.see(tk.END)

    def send_message(self, event=None):
        soru = self.input_entry.get().lower().strip()
        self.input_entry.delete(0, tk.END)

        if not soru:
            return

        self.add_to_history(f"Sen: {soru}")

        if soru == "çık":
            self.add_to_history("Chatbot: Görüşmek üzere 👋")
            self.root.after(1000, self.root.quit)
            return

        if soru == "düzelt":
            self.duzelt()
            return

        yakin = self.en_yakin_soru(soru, cevaplar, threshold=0.6)

        if yakin:
            self.add_to_history(f"Chatbot: {cevaplar[yakin]}")
        else:
            self.add_to_history("Chatbot: Bu soruya cevabım yok.")
            yeni_cevap = simpledialog.askstring("Yeni Cevap", "Bunun cevabını öğretmek ister misin? (cevabı yaz):")
            if yeni_cevap:
                cevaplar[soru] = yeni_cevap
                with open("cevaplar.json", "w", encoding="utf-8") as file:
                    json.dump(cevaplar, file, ensure_ascii=False, indent=4)
                with open("chatbot_verileri.txt", "a", encoding="utf-8") as log_file:
                    log_file.write(f"Soru: {soru}\nCevap: {yeni_cevap}\n\n")
                self.add_to_history("Chatbot: Yeni cevap kaydedildi!")

    def duzelt(self):
        duzelt_soru = simpledialog.askstring("Düzelt", "Hangi soruyu düzeltmek istiyorsunuz?")
        if duzelt_soru:
            duzelt_soru = duzelt_soru.lower()
            if duzelt_soru in cevaplar:
                yeni_cevap = simpledialog.askstring("Yeni Cevap", f"'{duzelt_soru}' için yeni cevabı yazın:")
                if yeni_cevap:
                    cevaplar[duzelt_soru] = yeni_cevap
                    with open("cevaplar.json", "w", encoding="utf-8") as file:
                        json.dump(cevaplar, file, ensure_ascii=False, indent=4)
                    self.add_to_history("Chatbot: Cevap düzeltildi!")
            else:
                messagebox.showinfo("Hata", "Bu soru kayıtlı değil.")

    def exit_app(self):
        self.add_to_history("Chatbot: Görüşmek üzere 👋")
        self.root.quit()

    def en_yakin_soru(self, soru, cevaplar, threshold=0.7):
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

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatbotApp(root)
    root.mainloop()