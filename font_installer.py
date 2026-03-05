#!/usr/bin/env python3
"""
Instafontazo - Gestión e instalación masiva de fuentes .otf y .ttf
Arrastra archivos o carpetas completas, analiza el lote antes de instalar
y obtén un registro completo del resultado.
Compatible con Windows, macOS y Linux.
"""

import os
import shutil
import platform
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from dataclasses import dataclass, field
from typing import Literal

# ── TkinterDnD opcional ────────────────────────────────────────────────────────
# Herencia condicional: si tkinterdnd2 está instalado, la ventana ya soporta
# drop nativo sin trucos adicionales; si no, usamos tk.Tk como fallback limpio.
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    _AppBase = TkinterDnD.Tk
    HAS_DND = True
except ImportError:
    _AppBase = tk.Tk
    HAS_DND = False

# ── fonttools opcional para metadatos ─────────────────────────────────────────
try:
    from fontTools.ttLib import TTFont as _TTFont
    HAS_FONTTOOLS = True
except ImportError:
    HAS_FONTTOOLS = False

# ── Plataforma ────────────────────────────────────────────────────────────────

SYSTEM = platform.system()
FontStatus = Literal["new", "duplicate", "installed", "error"]
FONT_EXTS = {".otf", ".ttf"}


def get_font_metadata(path: Path) -> tuple[str, str]:
    """Devuelve (familia, estilo) leídos de la tabla name del archivo."""
    if not HAS_FONTTOOLS:
        return path.stem, ""
    try:
        tt = _TTFont(path, lazy=True)
        names   = tt["name"]
        family  = names.getDebugName(1) or ""
        style   = names.getDebugName(2) or ""
        tt.close()
        return family or path.stem, style
    except Exception:
        return path.stem, ""


def file_size_kb(path: Path) -> str:
    try:
        return f"{path.stat().st_size // 1024} KB"
    except OSError:
        return "—"


@dataclass
class FontEntry:
    path: Path
    status: FontStatus = "new"
    message: str = ""
    font_family: str = ""
    font_style: str = ""

    def __post_init__(self) -> None:
        if not self.font_family:
            self.font_family, self.font_style = get_font_metadata(self.path)

    @property
    def display_name(self) -> str:
        return self.path.name

    @property
    def font_label(self) -> str:
        """Nombre tipográfico legible: 'Roboto Bold' o stem del archivo."""
        if self.font_family:
            return f"{self.font_family} {self.font_style}".strip()
        return self.path.stem

    @property
    def size_kb(self) -> str:
        return file_size_kb(self.path)


def get_font_dir() -> Path:
    if SYSTEM == "Windows":
        return Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
    if SYSTEM == "Darwin":
        return Path.home() / "Library" / "Fonts"
    font_dir = Path.home() / ".local" / "share" / "fonts"
    font_dir.mkdir(parents=True, exist_ok=True)
    return font_dir


def is_already_installed(font_path: Path) -> bool:
    return (get_font_dir() / font_path.name).exists()


def scan_for_fonts(path: Path) -> list[Path]:
    """Acepta un archivo suelto o una carpeta entera y devuelve fuentes válidas."""
    if path.is_file():
        return [path] if path.suffix.lower() in FONT_EXTS else []
    if path.is_dir():
        return sorted(f for f in path.rglob("*") if f.suffix.lower() in FONT_EXTS and f.is_file())
    return []


def install_font(font_path: Path) -> tuple[bool, str]:
    if font_path.suffix.lower() not in FONT_EXTS:
        return False, f"Formato no soportado: {font_path.suffix}"

    font_dir = get_font_dir()

    try:
        dest = font_dir / font_path.name

        if dest.exists():
            return False, f"Ya instalada: {font_path.name}"

        shutil.copy2(font_path, dest)

        if SYSTEM == "Windows":
            import winreg
            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0,
                                winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, font_path.stem, 0, winreg.REG_SZ, str(dest))

        return True, f"✓  {font_path.name}  ({file_size_kb(font_path)})"

    except PermissionError:
        return False, f"Sin permisos: {font_path.name}"
    except Exception as exc:
        return False, f"Error en {font_path.name}: {exc}"


def refresh_font_cache() -> None:
    if SYSTEM == "Linux":
        try:
            subprocess.run(["fc-cache", "-f", "-v"], capture_output=True, timeout=15)
        except Exception:
            pass


# ── Colores ───────────────────────────────────────────────────────────────────

BG      = "#0f0f13"
PANEL   = "#1a1a22"
ACCENT  = "#7c5cfc"
ACCENT2 = "#b18aff"
SUCCESS = "#3dd68c"
WARNING = "#f5a623"
ERROR   = "#f5564a"
TEXT    = "#e8e6f0"
MUTED   = "#6b6880"
BORDER  = "#2a2a38"
INFO    = "#5cc8f5"


# ── App ───────────────────────────────────────────────────────────────────────

class FontInstallerApp(_AppBase):

    def __init__(self) -> None:
        super().__init__()
        self.title("Instafontazo")
        self.geometry("620x700")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.entries: list[FontEntry] = []

        self._build_ui()
        self._setup_keybindings()
        if HAS_DND:
            self._enable_drop()

    # ── Construcción UI ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        self._build_header()
        self._build_drop_zone()
        self._build_summary_bar()
        self._build_list()
        self._build_progress()
        self._build_buttons()
        self._build_log()

    def _build_header(self) -> None:
        hdr = tk.Frame(self, bg=BG, pady=20)
        hdr.pack(fill="x", padx=28)

        tk.Label(hdr, text="INSTA", font=("Courier", 26, "bold"),
                 fg=ACCENT, bg=BG).pack(side="left")
        tk.Label(hdr, text="FONTAZO", font=("Courier", 26, "bold"),
                 fg=TEXT, bg=BG).pack(side="left")
        tk.Label(hdr, text=f"  ·  {SYSTEM}",
                 font=("Courier", 10), fg=MUTED, bg=BG).pack(side="left", pady=4)

    def _build_drop_zone(self) -> None:
        self.drop_frame = tk.Frame(
            self, bg=PANEL, bd=0,
            highlightbackground=BORDER, highlightthickness=2,
        )
        self.drop_frame.pack(fill="x", padx=28, pady=(0, 12))

        self.drop_label = tk.Label(
            self.drop_frame,
            text="⊕  Arrastra archivos .otf / .ttf o carpetas enteras",
            font=("Courier", 12),
            fg=MUTED, bg=PANEL, pady=18,
        )
        self.drop_label.pack(fill="both")

        tk.Frame(self.drop_frame, bg=BORDER, height=1).pack(fill="x", padx=16)

        pick_row = tk.Frame(self.drop_frame, bg=PANEL, pady=10)
        pick_row.pack()

        _btn_cfg = dict(
            bg=BORDER, fg=TEXT,
            activebackground=ACCENT, activeforeground="white",
            font=("Courier", 10), bd=0, padx=18, pady=7,
            cursor="hand2", relief="flat",
        )
        tk.Button(pick_row, text="Seleccionar archivos",
                  command=self._pick_files, **_btn_cfg).pack(side="left", padx=(0, 8))
        tk.Button(pick_row, text="Seleccionar carpeta",
                  command=self._pick_folder, **_btn_cfg).pack(side="left")

    def _build_summary_bar(self) -> None:
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 4))

        tk.Label(bar, text="COLA", font=("Courier", 9, "bold"),
                 fg=MUTED, bg=BG).pack(side="left")

        self.count_lbl = tk.Label(bar, text="0",
                                  font=("Courier", 9, "bold"), fg=ACCENT2, bg=BG)
        self.count_lbl.pack(side="left", padx=(4, 16))

        self.new_lbl = tk.Label(bar, text="", font=("Courier", 9), fg=SUCCESS, bg=BG)
        self.new_lbl.pack(side="left", padx=(0, 10))

        self.dup_lbl = tk.Label(bar, text="", font=("Courier", 9), fg=WARNING, bg=BG)
        self.dup_lbl.pack(side="left")

        tk.Label(bar, text="[Supr] elimina selección",
                 font=("Courier", 8), fg=MUTED, bg=BG).pack(side="right")

    def _build_list(self) -> None:
        list_frame = tk.Frame(self, bg=PANEL, bd=0,
                              highlightbackground=BORDER, highlightthickness=1)
        list_frame.pack(fill="both", expand=True, padx=28, pady=(0, 10))

        self.listbox = tk.Listbox(
            list_frame,
            bg=PANEL, fg=TEXT,
            selectbackground=ACCENT, selectforeground="white",
            font=("Courier", 10),
            bd=0, highlightthickness=0,
            activestyle="none",
            relief="flat",
            selectmode="extended",
        )
        scrollbar = tk.Scrollbar(list_frame, command=self.listbox.yview,
                                 bg=PANEL, troughcolor=PANEL, highlightthickness=0)
        self.listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.listbox.pack(side="left", fill="both", expand=True, padx=8, pady=8)

    def _build_progress(self) -> None:
        prog_frame = tk.Frame(self, bg=BG)
        prog_frame.pack(fill="x", padx=28, pady=(0, 10))

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Accent.Horizontal.TProgressbar",
            troughcolor=PANEL,
            background=ACCENT,
            bordercolor=BORDER,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )
        self.progress = ttk.Progressbar(
            prog_frame, mode="determinate",
            style="Accent.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x")

    def _build_buttons(self) -> None:
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", padx=28, pady=(0, 10))

        self.clear_btn = tk.Button(
            btn_row, text="Limpiar todo",
            command=self._clear_list,
            bg=PANEL, fg=MUTED,
            activebackground=BORDER, activeforeground=TEXT,
            font=("Courier", 11), bd=0, padx=18, pady=10,
            cursor="hand2", relief="flat",
        )
        self.clear_btn.pack(side="left", padx=(0, 8))

        self.install_btn = tk.Button(
            btn_row, text="▶  Instalar todo",
            command=self._install_all,
            bg=ACCENT, fg="white",
            activebackground=ACCENT2, activeforeground="white",
            font=("Courier", 12, "bold"), bd=0, padx=24, pady=10,
            cursor="hand2", relief="flat",
        )
        self.install_btn.pack(side="right")

    def _build_log(self) -> None:
        tk.Label(self, text="REGISTRO", font=("Courier", 9, "bold"),
                 fg=MUTED, bg=BG).pack(anchor="w", padx=28)

        log_frame = tk.Frame(self, bg="#0a0a10", bd=0,
                             highlightbackground=BORDER, highlightthickness=1)
        log_frame.pack(fill="x", padx=28, pady=(4, 24))

        self.log_text = tk.Text(
            log_frame, bg="#0a0a10", fg=SUCCESS,
            font=("Courier", 9), bd=0, highlightthickness=0,
            height=5, state="disabled", wrap="word",
        )
        self.log_text.tag_config("ok",    foreground=SUCCESS)
        self.log_text.tag_config("warn",  foreground=WARNING)
        self.log_text.tag_config("error", foreground=ERROR)
        self.log_text.tag_config("info",  foreground=INFO)
        self.log_text.tag_config("muted", foreground=MUTED)
        self.log_text.pack(fill="both", padx=8, pady=8)

        self._log(f"Sistema: {SYSTEM}  ·  Destino: {get_font_dir()}", "muted")
        if not HAS_DND:
            self._log("Drag & Drop no disponible — instala tkinterdnd2 para activarlo.", "warn")

    # ── Keybindings ───────────────────────────────────────────────────────────

    def _setup_keybindings(self) -> None:
        self.listbox.bind("<Delete>",    lambda _: self._remove_selected())
        self.listbox.bind("<BackSpace>", lambda _: self._remove_selected())

    # ── Drag & Drop ───────────────────────────────────────────────────────────

    def _enable_drop(self) -> None:
        for widget in (self.drop_frame, self.drop_label):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self._handle_drop)
        self._log("Drag & Drop activado ✓", "muted")

    def _handle_drop(self, event) -> None:
        raw_paths = self.tk.splitlist(event.data)
        fonts: list[Path] = []
        for raw in raw_paths:
            fonts.extend(scan_for_fonts(Path(raw)))
        if fonts:
            self._add_fonts(fonts)
        else:
            self._log("⚠ Ningún .otf/.ttf encontrado en los elementos soltados.", "warn")

    # ── Selección manual ──────────────────────────────────────────────────────

    def _pick_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Selecciona fuentes",
            filetypes=[("Fuentes", "*.otf *.ttf"), ("Todos", "*.*")],
        )
        fonts = [Path(p) for p in paths]
        if fonts:
            self._add_fonts(fonts)

    def _pick_folder(self) -> None:
        folder = filedialog.askdirectory(title="Selecciona carpeta con fuentes")
        if not folder:
            return
        fonts = scan_for_fonts(Path(folder))
        if fonts:
            self._add_fonts(fonts)
        else:
            self._log(f"⚠ No se encontraron fuentes .otf/.ttf en la carpeta.", "warn")

    # ── Gestión de cola ───────────────────────────────────────────────────────

    def _add_fonts(self, fonts: list[Path]) -> None:
        already_in_queue = {e.path for e in self.entries}
        added_new = added_dup = 0

        for font in fonts:
            if font in already_in_queue:
                continue
            status: FontStatus = "duplicate" if is_already_installed(font) else "new"
            entry = FontEntry(path=font, status=status)
            self.entries.append(entry)
            already_in_queue.add(font)
            self._list_insert(entry)
            if status == "new":
                added_new += 1
            else:
                added_dup += 1

        total_added = added_new + added_dup
        if not total_added:
            self._log("Todas las fuentes seleccionadas ya estaban en la cola.", "muted")
            return

        parts = []
        if added_new:
            parts.append(f"{added_new} nuevas")
        if added_dup:
            parts.append(f"{added_dup} ya instaladas")
        self._log(f"+ {total_added} fuente(s) añadidas  ({', '.join(parts)})", "info")
        self._refresh_summary()

    def _list_insert(self, entry: FontEntry) -> None:
        prefix     = "↩" if entry.status == "duplicate" else "⊕"
        font_label = entry.font_label[:32].ljust(32)
        filename   = entry.display_name[:24].ljust(24)
        size       = entry.size_kb.rjust(7)
        line       = f"  {prefix}  {font_label}  {filename}  {size}"
        color      = WARNING if entry.status == "duplicate" else TEXT
        self.listbox.insert("end", line)
        self.listbox.itemconfig("end", fg=color)

    def _remove_selected(self) -> None:
        selected = list(self.listbox.curselection())
        if not selected:
            return
        for idx in reversed(selected):
            self.listbox.delete(idx)
            self.entries.pop(idx)
        self._refresh_summary()
        self._log(f"— {len(selected)} fuente(s) eliminadas de la cola.", "muted")

    def _clear_list(self) -> None:
        self.entries.clear()
        self.listbox.delete(0, "end")
        self.progress["value"] = 0
        self._refresh_summary()

    def _refresh_summary(self) -> None:
        total = len(self.entries)
        new   = sum(1 for e in self.entries if e.status == "new")
        dups  = sum(1 for e in self.entries if e.status == "duplicate")

        self.count_lbl.config(text=str(total))
        self.new_lbl.config(text=f"✓ {new} nuevas"         if new  else "")
        self.dup_lbl.config(text=f"↩ {dups} ya instaladas" if dups else "")

    # ── Instalación ───────────────────────────────────────────────────────────

    def _install_all(self) -> None:
        if not self.entries:
            messagebox.showinfo("Sin fuentes", "Añade al menos una fuente a la cola.")
            return

        to_install = [e for e in self.entries if e.status == "new"]

        if not to_install:
            if not messagebox.askyesno(
                "Todo ya instalado",
                "Todas las fuentes de la cola ya están instaladas en el sistema.\n"
                "¿Reinstalar igualmente?",
            ):
                return
            to_install = list(self.entries)

        self.install_btn.config(state="disabled", text="Instalando…")
        self.progress.config(maximum=len(to_install), value=0)
        self.update()

        ok = fail = skip = 0

        for i, entry in enumerate(self.entries):
            if entry not in to_install:
                skip += 1
                continue

            success, msg = install_font(entry.path)
            tag = "ok" if success else "error"
            self._log(msg, tag)

            if success:
                ok += 1
                entry.status = "installed"
                self.listbox.itemconfig(i, fg=SUCCESS)
            else:
                fail += 1
                entry.status = "error"
                self.listbox.itemconfig(i, fg=ERROR)

            self.progress["value"] += 1
            self.update()

        refresh_font_cache()

        self.install_btn.config(state="normal", text="▶  Instalar todo")
        self._log(
            f"─── {ok} instaladas  ·  {skip} omitidas  ·  {fail} errores",
            "muted",
        )
        self._refresh_summary()

        if ok > 0:
            messagebox.showinfo(
                "¡Listo!",
                f"{ok} fuente(s) instaladas correctamente.\n"
                f"{skip} ya estaban en el sistema.\n"
                f"{fail} errores.",
            )

    # ── Log ───────────────────────────────────────────────────────────────────

    def _log(self, msg: str, tag: str = "ok") -> None:
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"{msg}\n", tag)
        self.log_text.see("end")
        self.log_text.config(state="disabled")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    FontInstallerApp().mainloop()
