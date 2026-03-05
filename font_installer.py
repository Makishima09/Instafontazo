#!/usr/bin/env python3
"""
Font Installer - Instala fuentes .otf (y .ttf) automáticamente
Arrastra los archivos a la ventana o usa el botón para seleccionarlos.
Compatible con Windows, macOS y Linux.
"""

import os
import sys
import shutil
import platform
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

# ── Detectar SO ────────────────────────────────────────────────────────────────
SYSTEM = platform.system()  # 'Windows', 'Darwin', 'Linux'


def get_font_dir() -> Path:
    """Devuelve el directorio de fuentes del usuario según el SO."""
    if SYSTEM == "Windows":
        return Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
    elif SYSTEM == "Darwin":
        return Path.home() / "Library" / "Fonts"
    else:  # Linux y derivados
        font_dir = Path.home() / ".local" / "share" / "fonts"
        font_dir.mkdir(parents=True, exist_ok=True)
        return font_dir


def install_font(font_path: Path) -> tuple[bool, str]:
    """
    Instala una fuente .otf o .ttf.
    Devuelve (éxito, mensaje).
    """
    if font_path.suffix.lower() not in (".otf", ".ttf"):
        return False, f"Formato no soportado: {font_path.suffix}"

    font_dir = get_font_dir()

    try:
        dest = font_dir / font_path.name

        if dest.exists():
            return False, f"Ya instalada: {font_path.name}"

        if SYSTEM == "Windows":
            # Copiar al directorio de fuentes del usuario
            shutil.copy2(font_path, dest)
            # Registrar en el registro de Windows
            import winreg
            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0,
                                winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, font_path.stem, 0, winreg.REG_SZ, str(dest))

        elif SYSTEM == "Darwin":
            shutil.copy2(font_path, dest)

        else:  # Linux
            shutil.copy2(font_path, dest)

        return True, f"✓ Instalada: {font_path.name}"

    except PermissionError:
        return False, f"Sin permisos: {font_path.name}"
    except Exception as e:
        return False, f"Error en {font_path.name}: {e}"


def refresh_font_cache():
    """Actualiza el caché de fuentes (solo Linux)."""
    if SYSTEM == "Linux":
        try:
            subprocess.run(["fc-cache", "-f", "-v"], capture_output=True, timeout=15)
        except Exception:
            pass


# ── GUI ────────────────────────────────────────────────────────────────────────

BG        = "#0f0f13"
PANEL     = "#1a1a22"
ACCENT    = "#7c5cfc"
ACCENT2   = "#b18aff"
SUCCESS   = "#3dd68c"
WARNING   = "#f5a623"
ERROR     = "#f5564a"
TEXT      = "#e8e6f0"
MUTED     = "#6b6880"
BORDER    = "#2a2a38"


class FontInstallerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Font Installer")
        self.geometry("560x620")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.pending: list[Path] = []

        self._build_ui()
        self._enable_drop()

    # ── Construcción UI ────────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=BG, pady=24)
        hdr.pack(fill="x", padx=28)

        tk.Label(hdr, text="FONT", font=("Courier", 28, "bold"),
                 fg=ACCENT, bg=BG).pack(side="left")
        tk.Label(hdr, text=" INSTALLER", font=("Courier", 28, "bold"),
                 fg=TEXT, bg=BG).pack(side="left")

        tk.Label(hdr, text=f"  ·  {SYSTEM}",
                 font=("Courier", 11), fg=MUTED, bg=BG).pack(side="left", pady=6)

        # Drop zone
        self.drop_frame = tk.Frame(
            self, bg=PANEL, bd=0,
            highlightbackground=BORDER, highlightthickness=2,
            cursor="hand2"
        )
        self.drop_frame.pack(fill="x", padx=28, pady=(0, 16))

        self.drop_label = tk.Label(
            self.drop_frame,
            text="⊕  Pulsa aquí para seleccionar tus .otf / .ttf",
            font=("Courier", 13),
            fg=MUTED, bg=PANEL,
            pady=36
        )
        self.drop_label.pack(fill="both")
        self.drop_frame.bind("<Button-1>", lambda _: self._pick_files())
        self.drop_label.bind("<Button-1>", lambda _: self._pick_files())

        # Lista de fuentes pendientes
        lbl_row = tk.Frame(self, bg=BG)
        lbl_row.pack(fill="x", padx=28)
        tk.Label(lbl_row, text="FUENTES EN COLA", font=("Courier", 9, "bold"),
                 fg=MUTED, bg=BG).pack(side="left")
        self.count_lbl = tk.Label(lbl_row, text="0", font=("Courier", 9, "bold"),
                                  fg=ACCENT2, bg=BG)
        self.count_lbl.pack(side="left", padx=6)

        list_frame = tk.Frame(self, bg=PANEL, bd=0,
                              highlightbackground=BORDER, highlightthickness=1)
        list_frame.pack(fill="both", expand=True, padx=28, pady=(4, 16))

        self.listbox = tk.Listbox(
            list_frame,
            bg=PANEL, fg=TEXT,
            selectbackground=ACCENT, selectforeground="white",
            font=("Courier", 10),
            bd=0, highlightthickness=0,
            activestyle="none",
            relief="flat"
        )
        scrollbar = tk.Scrollbar(list_frame, command=self.listbox.yview,
                                 bg=PANEL, troughcolor=PANEL,
                                 highlightthickness=0)
        self.listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.listbox.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        # Botones de acción
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", padx=28, pady=(0, 12))

        self.clear_btn = tk.Button(
            btn_row, text="Limpiar",
            command=self._clear_list,
            bg=PANEL, fg=MUTED,
            activebackground=BORDER, activeforeground=TEXT,
            font=("Courier", 11), bd=0, padx=18, pady=10,
            cursor="hand2", relief="flat"
        )
        self.clear_btn.pack(side="left", padx=(0, 8))

        self.install_btn = tk.Button(
            btn_row, text="▶  Instalar todo",
            command=self._install_all,
            bg=ACCENT, fg="white",
            activebackground=ACCENT2, activeforeground="white",
            font=("Courier", 12, "bold"), bd=0, padx=24, pady=10,
            cursor="hand2", relief="flat"
        )
        self.install_btn.pack(side="right")

        # Log de resultados
        tk.Label(self, text="REGISTRO", font=("Courier", 9, "bold"),
                 fg=MUTED, bg=BG).pack(anchor="w", padx=28)

        log_frame = tk.Frame(self, bg="#0a0a10", bd=0,
                             highlightbackground=BORDER, highlightthickness=1)
        log_frame.pack(fill="x", padx=28, pady=(4, 24))

        self.log_text = tk.Text(
            log_frame, bg="#0a0a10", fg=SUCCESS,
            font=("Courier", 9), bd=0, highlightthickness=0,
            height=5, state="disabled", wrap="word"
        )
        self.log_text.pack(fill="both", padx=8, pady=8)

        self._log(f"Sistema: {SYSTEM} · Directorio: {get_font_dir()}")

    # ── Drag & Drop ────────────────────────────────────────────────────────────

    def _enable_drop(self):
        """Activa drag & drop con tkinterdnd2 si está disponible."""
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
            # Si ya es TkinterDnD, registrar; si no, usar el workaround
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind("<<Drop>>", self._on_drop)
            self.drop_label.drop_target_register(DND_FILES)
            self.drop_label.dnd_bind("<<Drop>>", self._on_drop)
            self._log("Drag & Drop activado ✓")
        except Exception:
            self._log("Drag & Drop no disponible — usa el botón para seleccionar archivos.")

    def _on_drop(self, event):
        """Parsea los paths del evento de drop."""
        raw = event.data
        # tkinterdnd2 puede devolver paths entre llaves en Windows
        paths = self.tk.splitlist(raw)
        fonts = [Path(p) for p in paths if Path(p).suffix.lower() in (".otf", ".ttf")]
        if fonts:
            self._add_fonts(fonts)
        else:
            self._log("⚠ Ningún .otf/.ttf encontrado en los archivos soltados.")

    # ── Selección manual ───────────────────────────────────────────────────────

    def _pick_files(self):
        paths = filedialog.askopenfilenames(
            title="Selecciona fuentes",
            filetypes=[("Fuentes", "*.otf *.ttf"), ("Todos", "*.*")]
        )
        fonts = [Path(p) for p in paths]
        if fonts:
            self._add_fonts(fonts)

    # ── Gestión de lista ───────────────────────────────────────────────────────

    def _add_fonts(self, fonts: list[Path]):
        added = 0
        for f in fonts:
            if f not in self.pending:
                self.pending.append(f)
                self.listbox.insert("end", f"  {f.name}")
                added += 1
        self.count_lbl.config(text=str(len(self.pending)))
        self._log(f"+ {added} fuente(s) añadida(s) a la cola.")

    def _clear_list(self):
        self.pending.clear()
        self.listbox.delete(0, "end")
        self.count_lbl.config(text="0")

    # ── Instalación ────────────────────────────────────────────────────────────

    def _install_all(self):
        if not self.pending:
            messagebox.showinfo("Sin fuentes", "Añade al menos una fuente a la cola.")
            return

        self.install_btn.config(state="disabled", text="Instalando…")
        self.update()

        ok, fail, skip = 0, 0, 0

        for i, font_path in enumerate(self.pending):
            success, msg = install_font(font_path)
            self._log(msg)

            if success:
                ok += 1
                self.listbox.itemconfig(i, fg=SUCCESS)
            elif "Ya instalada" in msg:
                skip += 1
                self.listbox.itemconfig(i, fg=WARNING)
            else:
                fail += 1
                self.listbox.itemconfig(i, fg=ERROR)

            self.update()

        refresh_font_cache()

        self.install_btn.config(state="normal", text="▶  Instalar todo")
        self._log(f"─── Resultado: {ok} instaladas · {skip} ya existían · {fail} errores")

        if ok > 0:
            messagebox.showinfo(
                "¡Listo!",
                f"{ok} fuente(s) instaladas correctamente.\n"
                f"{skip} ya estaban en el sistema.\n"
                f"{fail} errores."
            )

    # ── Log ────────────────────────────────────────────────────────────────────

    def _log(self, msg: str):
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"{msg}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        # Intentar con tkinterdnd2 para drag & drop nativo
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
        app = FontInstallerApp.__new__(FontInstallerApp)
        tk.Tk.__init__(app, root)
        FontInstallerApp.__init__(app)
    except ImportError:
        # Fallback sin drag & drop
        app = FontInstallerApp()

    app.mainloop()
