import tkinter as tk
from tkinter import font as tkfont, messagebox
import threading

BG = "#0d1117"
CARD = "#161b22"
ACCENT = "#58a6ff"
FG = "#c9d1d9"
GREEN = "#3fb950"


class SongLyrics(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Song Lyrics Extractor")
        self.geometry("640x620")
        self.resizable(True, True)
        self.configure(bg=BG)
        self._build()

    def _build(self):
        tk.Label(self, text="🎵  Song Lyrics Extractor", bg=BG, fg=FG,
                 font=tkfont.Font(family="Helvetica", size=22, weight="bold")).pack(pady=(24,6))

        card = tk.Frame(self, bg=CARD, padx=20, pady=16)
        card.pack(padx=20, pady=8, fill="x")

        # Artist + Title
        row1 = tk.Frame(card, bg=CARD)
        row1.pack(fill="x")
        ef = tkfont.Font(family="Helvetica", size=13)
        lf = tkfont.Font(family="Helvetica", size=11)

        for label, attr in [("Artist:", "artist_var"), ("Song Title:", "title_var")]:
            f = tk.Frame(row1, bg=CARD)
            f.pack(side="left", padx=10, expand=True, fill="x")
            tk.Label(f, text=label, bg=CARD, fg="#64748b", font=lf).pack(anchor="w")
            var = tk.StringVar()
            setattr(self, attr, var)
            tk.Entry(f, textvariable=var, font=ef, bg="#0d1117", fg=FG,
                     insertbackground=FG, relief="flat", width=24).pack(fill="x", ipady=6, pady=(4,0))

        self.artist_var.set("Ed Sheeran")
        self.title_var.set("Shape of You")

        tk.Button(card, text="🔍  Search Lyrics", command=self._search,
                  bg=ACCENT, fg="#0d1117", relief="flat",
                  font=tkfont.Font(family="Helvetica", size=13, weight="bold"),
                  padx=24, pady=8, cursor="hand2").pack(pady=(14,0))

        # Info bar
        self.info_lbl = tk.Label(self, text="", bg=BG, fg="#64748b",
                                 font=tkfont.Font(family="Helvetica", size=11))
        self.info_lbl.pack(pady=6)

        # Lyrics area
        lyr_f = tk.Frame(self, bg=CARD)
        lyr_f.pack(padx=20, pady=4, fill="both", expand=True)
        vsb = tk.Scrollbar(lyr_f)
        vsb.pack(side="right", fill="y")
        self.lyrics_txt = tk.Text(lyr_f, font=tkfont.Font(family="Helvetica", size=13),
                                  bg=CARD, fg=FG, relief="flat", padx=16, pady=14,
                                  wrap="word", yscrollcommand=vsb.set)
        self.lyrics_txt.pack(fill="both", expand=True)
        vsb.config(command=self.lyrics_txt.yview)

        self.lyrics_txt.insert("end", "Search for any song to see its lyrics here.\n\nPowered by lyrics.ovh API (free, no key required).")
        self.lyrics_txt.config(state="disabled")

        # Bottom buttons
        btn_f = tk.Frame(self, bg=BG)
        btn_f.pack(pady=12)
        tk.Button(btn_f, text="📋  Copy Lyrics", command=self._copy,
                  bg="#374151", fg=FG, relief="flat",
                  font=tkfont.Font(family="Helvetica", size=12),
                  padx=16, pady=8, cursor="hand2").pack(side="left", padx=8)
        tk.Button(btn_f, text="🗑 Clear", command=self._clear,
                  bg="#21262d", fg=FG, relief="flat",
                  font=tkfont.Font(family="Helvetica", size=12),
                  padx=16, pady=8, cursor="hand2").pack(side="left", padx=8)

    def _search(self):
        artist = self.artist_var.get().strip()
        title  = self.title_var.get().strip()
        if not artist or not title:
            messagebox.showwarning("Missing", "Enter artist and song title")
            return
        self.info_lbl.config(text="Searching...", fg=ACCENT)
        self.lyrics_txt.config(state="normal")
        self.lyrics_txt.delete("1.0", "end")
        self.lyrics_txt.insert("end", "Loading...")
        self.lyrics_txt.config(state="disabled")
        threading.Thread(target=self._fetch, args=(artist, title), daemon=True).start()

    def _fetch(self, artist, title):
        try:
            import urllib.request, json, urllib.parse
            artist_enc = urllib.parse.quote(artist)
            title_enc  = urllib.parse.quote(title)
            url = f"https://api.lyrics.ovh/v1/{artist_enc}/{title_enc}"
            with urllib.request.urlopen(url, timeout=10) as r:
                data = json.loads(r.read())
            lyrics = data.get("lyrics", "Lyrics not found.")
            self.info_lbl.config(text=f"🎵  {artist} — {title}", fg=GREEN)
        except Exception as e:
            lyrics = f"Could not fetch lyrics.\n\nError: {e}\n\nTry checking the artist and song name."
            self.info_lbl.config(text="❌ Not found", fg="#ef4444")

        self.lyrics_txt.config(state="normal")
        self.lyrics_txt.delete("1.0", "end")
        self.lyrics_txt.insert("end", lyrics)
        self.lyrics_txt.config(state="disabled")

    def _copy(self):
        text = self.lyrics_txt.get("1.0", "end").strip()
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)

    def _clear(self):
        self.artist_var.set("")
        self.title_var.set("")
        self.info_lbl.config(text="")
        self.lyrics_txt.config(state="normal")
        self.lyrics_txt.delete("1.0", "end")
        self.lyrics_txt.config(state="disabled")


if __name__ == "__main__":
    SongLyrics().mainloop()
