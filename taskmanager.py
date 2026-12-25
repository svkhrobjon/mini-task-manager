"""Mini Task Manager: Windows Task Manager'ga o'xshash oddiy dastur."""
import tkinter as tk
from tkinter import ttk, messagebox

import psutil

YANGILASH_MS = 2000  # har 2 soniyada yangilanadi


class TaskManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Task Manager")
        self.geometry("700x500")
        self.jarayonlar = {}  # PID -> psutil.Process

        # Yuqori qator: umumiy CPU va RAM
        self.yuklama = ttk.Label(self, font=("Segoe UI", 13, "bold"))
        self.yuklama.pack(anchor="w", padx=10, pady=8)

        # Pastdagi tugma (jadvaldan oldin joylanadi, doim ko'rinib turadi)
        ttk.Button(self, text="Jarayonni tugatish",
                   command=self.tugatish).pack(side="bottom", anchor="e", padx=10, pady=8)

        # Jadval va aylantirish chizig'i
        ramka = ttk.Frame(self)
        ramka.pack(fill="both", expand=True, padx=10)
        ustunlar = ("pid", "nom", "cpu", "ram")
        self.jadval = ttk.Treeview(ramka, columns=ustunlar, show="headings",
                                   selectmode="browse")
        for ustun, sarlavha, eni in zip(ustunlar,
                                        ("PID", "Nomi", "CPU %", "Xotira (MB)"),
                                        (80, 320, 90, 120)):
            self.jadval.heading(ustun, text=sarlavha)
            self.jadval.column(ustun, width=eni, anchor="w" if ustun == "nom" else "e")
        aylantirgich = ttk.Scrollbar(ramka, orient="vertical", command=self.jadval.yview)
        self.jadval.configure(yscrollcommand=aylantirgich.set)
        self.jadval.pack(side="left", fill="both", expand=True)
        aylantirgich.pack(side="right", fill="y")

        psutil.cpu_percent()  # birinchi o'lchov (boshlang'ich nuqta)
        self.yangilash()

    def malumot_yigish(self):
        """Jarayonlar ro'yxatini xotira bo'yicha kamayish tartibida qaytaradi."""
        qatorlar, self.jarayonlar = [], {}
        yadrolar = psutil.cpu_count() or 1
        for p in psutil.process_iter():
            if p.pid == 0:  # System Idle Process kerak emas
                continue
            try:
                nom = p.name()
                # Yadrolar soniga bo'lamiz, Task Manager'dagidek 0-100% bo'lsin
                cpu = p.cpu_percent() / yadrolar
                ram = p.memory_info().rss / 1024 ** 2
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue  # yopilgan yoki ruxsat yo'q: o'tkazib yuboramiz
            self.jarayonlar[p.pid] = p
            qatorlar.append((p.pid, nom, cpu, ram))
        return sorted(qatorlar, key=lambda q: q[3], reverse=True)

    def jadvalni_chizish(self, qatorlar):
        """Qatorlarni o'chirmasdan yangilaydi, shunda tanlov yo'qolmaydi."""
        yangi = {str(q[0]) for q in qatorlar}
        for iid in self.jadval.get_children():
            if iid not in yangi:
                self.jadval.delete(iid)
        for orin, (pid, nom, cpu, ram) in enumerate(qatorlar):
            qiymat = (pid, nom, f"{cpu:.1f}", f"{ram:.1f}")
            if self.jadval.exists(str(pid)):
                self.jadval.item(str(pid), values=qiymat)
                self.jadval.move(str(pid), "", orin)
            else:
                self.jadval.insert("", orin, iid=str(pid), values=qiymat)

    def yangilash(self):
        self.yuklama.config(text=f"CPU: {psutil.cpu_percent():.1f}%     "
                                 f"RAM: {psutil.virtual_memory().percent:.1f}%")
        self.jadvalni_chizish(self.malumot_yigish())
        self.after(YANGILASH_MS, self.yangilash)

    def tugatish(self):
        tanlov = self.jadval.selection()
        if not tanlov:
            messagebox.showinfo("Diqqat", "Avval jarayonni tanlang.")
            return
        jarayon = self.jarayonlar.get(int(tanlov[0]))
        nom = self.jadval.set(tanlov[0], "nom")
        if jarayon is None or not messagebox.askyesno(
                "Tasdiqlash", f"{nom} (PID {tanlov[0]}) tugatilsinmi?"):
            return
        try:
            jarayon.terminate()
        except psutil.NoSuchProcess:
            messagebox.showinfo("Ma'lumot", "Jarayon allaqachon yopilgan.")
        except psutil.AccessDenied:
            messagebox.showerror("Xato", "Bu jarayonni tugatishga ruxsat yo'q.")


if __name__ == "__main__":
    TaskManager().mainloop()
