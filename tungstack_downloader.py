import customtkinter as ctk
from tkinter import filedialog
import yt_dlp
import threading
import os
import webbrowser

# Thiết lập giao diện
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# === BẢNG MÀU TUNGSTACK (GitHub Dark style) ===
C = {
    "bg":          "#0d1117",
    "card":        "#161b22",
    "input":       "#0d1117",
    "accent":      "#58a6ff",
    "accent_h":    "#388bfd",
    "green":       "#3fb950",
    "green_h":     "#2ea043",
    "yellow":      "#d29922",
    "red":         "#f85149",
    "text":        "#e6edf3",
    "text2":       "#8b949e",
    "muted":       "#484f58",
    "border":      "#30363d",
    "term_bg":     "#010409",
    "term_text":   "#7ee787",
}


class TextBoxLogger:
    def __init__(self, textbox):
        self.textbox = textbox

    def write_log(self, msg):
        self.textbox.insert("end", msg + "\n")
        self.textbox.see("end")

    def debug(self, msg):
        self.write_log(msg)

    def warning(self, msg):
        self.write_log(f"⚠ [CẢNH BÁO] {msg}")

    def error(self, msg):
        self.write_log(f"✖ [LỖI] {msg}")


class TungStackDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("TungStack Bilibili Downloader v2.0")
        self.geometry("1000x750")
        self.resizable(True, True)
        self.configure(fg_color=C["bg"])

        # ── HEADER ──────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=C["card"], corner_radius=12,
                              border_width=1, border_color=C["border"])
        header.pack(fill="x", padx=20, pady=(15, 10))

        h_inner = ctk.CTkFrame(header, fg_color="transparent")
        h_inner.pack(fill="x", padx=20, pady=14)

        # Logo bên trái
        logo_f = ctk.CTkFrame(h_inner, fg_color="transparent")
        logo_f.pack(side="left")

        ctk.CTkLabel(logo_f, text="⚡", font=("Segoe UI Emoji", 30)).pack(side="left", padx=(0, 8))

        title_f = ctk.CTkFrame(logo_f, fg_color="transparent")
        title_f.pack(side="left")
        ctk.CTkLabel(title_f, text="TungStack", font=("Segoe UI", 24, "bold"),
                     text_color=C["accent"]).pack(anchor="w")
        ctk.CTkLabel(title_f, text="Bilibili Downloader v2.0", font=("Segoe UI", 11),
                     text_color=C["text2"]).pack(anchor="w")

        # Info bên phải
        info_f = ctk.CTkFrame(h_inner, fg_color="transparent")
        info_f.pack(side="right")
        ctk.CTkLabel(info_f, text="by TungStack  •  Open Source",
                     font=("Segoe UI", 11), text_color=C["text2"]).pack(anchor="e")

        social_f = ctk.CTkFrame(info_f, fg_color="transparent")
        social_f.pack(anchor="e", pady=(6, 0))

        for txt, url in [("⭐ GitHub", "https://github.com/tungstack"),
                         ("🌐 Website", "https://tungstack.dev")]:
            ctk.CTkButton(
                social_f, text=txt, width=90, height=26, corner_radius=6,
                fg_color=C["bg"], hover_color=C["border"],
                border_width=1, border_color=C["border"],
                font=("Segoe UI", 11), text_color=C["text"],
                command=lambda u=url: webbrowser.open(u)
            ).pack(side="left", padx=(0, 6))

        # ── BODY ────────────────────────────────────────
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        # Config card
        cfg = ctk.CTkFrame(body, fg_color=C["card"], corner_radius=12,
                           border_width=1, border_color=C["border"])
        cfg.pack(fill="x", pady=(0, 10))
        cfg_in = ctk.CTkFrame(cfg, fg_color="transparent")
        cfg_in.pack(fill="x", padx=24, pady=18)

        # URL
        self._label(cfg_in, "🔗  Video URL")
        self.url_var = ctk.StringVar()
        self._entry(cfg_in, self.url_var, "https://www.bilibili.com/video/BVxxxxxx").pack(fill="x", pady=(0, 14))

        # Save path
        self._label(cfg_in, "📂  Thư mục lưu")
        save_row = ctk.CTkFrame(cfg_in, fg_color="transparent")
        save_row.pack(fill="x", pady=(0, 14))
        self.save_var = ctk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
        self._entry(save_row, self.save_var).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(save_row, text="Chọn...", width=90, height=40, corner_radius=8,
                      fg_color=C["border"], hover_color=C["muted"],
                      font=("Segoe UI", 12, "bold"), text_color=C["text"],
                      command=self.browse_folder).pack(side="right")

        # Proxy
        self._label(cfg_in, "🛡️  Proxy (tuỳ chọn)")
        proxy_row = ctk.CTkFrame(cfg_in, fg_color="transparent")
        proxy_row.pack(fill="x")
        self.proxy_var = ctk.StringVar()
        self._entry(proxy_row, self.proxy_var, "http://user:pass@ip:port").pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(proxy_row, text="💾 Lưu", width=80, height=40, corner_radius=8,
                      fg_color=C["yellow"], hover_color="#b8860b",
                      font=("Segoe UI", 12, "bold"), text_color="#000",
                      command=self.save_proxy_config).pack(side="right")

        # Download button
        self.btn_dl = ctk.CTkButton(
            body, text="⚡  BẮT ĐẦU TẢI", height=50, corner_radius=10,
            fg_color=C["green"], hover_color=C["green_h"],
            font=("Segoe UI", 15, "bold"), text_color="#fff",
            command=self.start_download_thread
        )
        self.btn_dl.pack(fill="x", pady=(0, 10))

        # Terminal card
        term_card = ctk.CTkFrame(body, fg_color=C["card"], corner_radius=12,
                                 border_width=1, border_color=C["border"])
        term_card.pack(fill="both", expand=True)

        term_hdr = ctk.CTkFrame(term_card, fg_color="transparent")
        term_hdr.pack(fill="x", padx=16, pady=(10, 0))

        for c in [C["red"], C["yellow"], C["green"]]:
            ctk.CTkFrame(term_hdr, width=12, height=12, corner_radius=6, fg_color=c).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(term_hdr, text="Terminal", font=("Segoe UI", 11),
                     text_color=C["muted"]).pack(side="left", padx=(8, 0))
        ctk.CTkButton(term_hdr, text="🗑 Xoá", width=60, height=24, corner_radius=6,
                      fg_color="transparent", hover_color=C["border"],
                      font=("Segoe UI", 10), text_color=C["text2"],
                      command=self.clear_terminal).pack(side="right")

        self.terminal = ctk.CTkTextbox(
            term_card, fg_color=C["term_bg"], text_color=C["term_text"],
            font=("JetBrains Mono", 11), corner_radius=0,
            scrollbar_button_color=C["border"]
        )
        self.terminal.pack(fill="both", expand=True, padx=12, pady=(6, 12))
        self.terminal.insert("0.0", "tungstack@dl:~$ Sẵn sàng. Dán link video và bấm tải!\n")

        self.load_proxy_config()

    # ── WIDGET HELPERS ──
    def _label(self, parent, text):
        ctk.CTkLabel(parent, text=text, font=("Segoe UI", 12, "bold"),
                     text_color=C["text"]).pack(anchor="w", pady=(0, 4))

    def _entry(self, parent, var, placeholder=""):
        return ctk.CTkEntry(
            parent, textvariable=var, height=40, corner_radius=8,
            fg_color=C["input"], border_color=C["border"], border_width=1,
            text_color=C["text"], placeholder_text=placeholder,
            placeholder_text_color=C["muted"], font=("Segoe UI", 12)
        )

    # ── ACTIONS ──
    def clear_terminal(self):
        self.terminal.delete("0.0", "end")
        self.terminal.insert("0.0", "tungstack@dl:~$ Terminal cleared.\n")

    def browse_folder(self):
        f = filedialog.askdirectory()
        if f:
            self.save_var.set(f)

    def load_proxy_config(self):
        cfg = "tungstack_proxy.txt"
        if os.path.exists(cfg):
            try:
                with open(cfg, "r", encoding="utf-8") as f:
                    p = f.read().strip()
                    self.proxy_var.set(p)
                    self.terminal.insert("end", f"[CONFIG] Proxy loaded: {p}\n")
                    self.terminal.see("end")
            except Exception:
                pass

    def save_proxy_config(self):
        p = self.proxy_var.get().strip()
        try:
            with open("tungstack_proxy.txt", "w", encoding="utf-8") as f:
                f.write(p)
            msg = "Đã xoá proxy → mạng mặc định." if not p else f"Đã lưu proxy: {p}"
            self.terminal.insert("end", f"\n[CONFIG] {msg}\n")
            self.terminal.see("end")
        except Exception as e:
            self.terminal.insert("end", f"\n✖ [LỖI]: {e}\n")
            self.terminal.see("end")

    def download_video(self, url, save_path, proxy_ip):
        logger = TextBoxLogger(self.terminal)
        opts = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
            'quiet': False,
            'logger': logger,
            'external_downloader': 'aria2c',
            'external_downloader_args': ['-x', '8', '-s', '8', '-k', '1M'],
        }
        if proxy_ip:
            opts['proxy'] = proxy_ip
            logger.write_log(f"\n🛡️ Proxy: {proxy_ip}")
        else:
            logger.write_log("\n🌐 Không proxy — mạng mặc định.")

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            logger.write_log("\n✅ Tải xong!")
        except Exception as e:
            logger.write_log(f"\n✖ [LỖI]: {e}")
        finally:
            self.btn_dl.configure(state="normal", text="⚡  BẮT ĐẦU TẢI", fg_color=C["green"])

    def start_download_thread(self):
        url = self.url_var.get().strip()
        save_path = self.save_var.get().strip()
        proxy_ip = self.proxy_var.get().strip()

        if not url:
            self.terminal.insert("end", "\n⚠ Chưa nhập link video!\n")
            self.terminal.see("end")
            return

        self.btn_dl.configure(state="disabled", text="⏳  ĐANG TẢI...", fg_color=C["red"])
        self.terminal.insert("end", "\n" + "─" * 50 + "\n🚀 Bắt đầu tải...\n")
        self.terminal.see("end")

        threading.Thread(target=self.download_video, args=(url, save_path, proxy_ip), daemon=True).start()


if __name__ == "__main__":
    TungStackDownloader().mainloop()
