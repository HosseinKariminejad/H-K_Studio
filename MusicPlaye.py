from __future__ import annotations

import csv
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle, Triangle
from kivy.metrics import dp
from kivy.properties import ListProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.colorpicker import ColorPicker
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput

try:
    import pygame  # type: ignore

    pygame.mixer.init()
    _HAS_PYGAME_MIXER = True
except Exception:
    pygame = None
    _HAS_PYGAME_MIXER = False

try:
    import tkinter as tk
    from tkinter import filedialog as tk_filedialog

    _HAS_TK_DIALOG = True
except Exception:
    tk = None
    tk_filedialog = None
    _HAS_TK_DIALOG = False

try:
    import arabic_reshaper  # type: ignore
    from bidi.algorithm import get_display  # type: ignore

    _HAS_BIDI = True
except Exception:
    arabic_reshaper = None
    get_display = None
    _HAS_BIDI = False


APP_NAME = "H.K Studio"
DEFAULT_FONT_SIZE = 16
AUDIO_EXTS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"}


def has_persian(text: str) -> bool:
    return any(
        "\u0600" <= ch <= "\u06FF" or "\uFB50" <= ch <= "\uFDFF" or "\uFE70" <= ch <= "\uFEFF"
        for ch in text
    )


def has_latin(text: str) -> bool:
    return any(("A" <= ch <= "Z") or ("a" <= ch <= "z") for ch in text)


def shape_ui_text(text: str) -> str:
    if not text or not has_persian(text):
        return text
    if _HAS_BIDI and arabic_reshaper and get_display:
        try:
            reshaped = arabic_reshaper.reshape(text)
            return str(get_display(reshaped))
        except Exception:
            pass
    return text[::-1]


def fmt_time(seconds: float) -> str:
    if not seconds or seconds < 0:
        return "00:00"
    total = int(seconds)
    m, s = divmod(total, 60)
    return f"{m:02d}:{s:02d}"


def probe_audio_duration_seconds(file_path: str) -> float:
    """تلاش برای تشخیص مدت زمان واقعی فایل صوتی (ثانیه)."""
    p = str(Path(file_path))
    if _HAS_PYGAME_MIXER and pygame:
        try:
            snd = pygame.mixer.Sound(p)
            ln = float(snd.get_length())
            if ln > 0:
                return ln
        except Exception:
            pass
    try:
        tmp = SoundLoader.load(p)
        if tmp:
            ln = float(tmp.length or 0.0)
            tmp.unload()
            if ln > 0:
                return ln
    except Exception:
        pass
    return 0.0


THEMES: dict[str, dict] = {
    "Liquid Glass": {
        "bg": [0.05, 0.08, 0.16, 1.0],
        "liquid_a": [0.12, 0.72, 0.98, 0.28],
        "liquid_b": [0.60, 0.28, 0.96, 0.25],
        "liquid_c": [0.14, 0.88, 0.72, 0.16],
        "glass": [0.14, 0.21, 0.35, 0.56],
        "glass_border": [0.70, 0.88, 1.0, 0.34],
        "neo_light": [0.30, 0.40, 0.58, 0.42],
        "neo_dark": [0.02, 0.04, 0.09, 0.72],
        "btn": [0.17, 0.24, 0.39, 0.86],
        "accent": [0.14, 0.74, 0.98, 0.96],
        "danger": [0.86, 0.22, 0.38, 0.94],
        "text": [0.97, 0.99, 1.0, 1.0],
        "muted": [0.74, 0.82, 0.94, 1.0],
    },
    "Neo Frost": {
        "bg": [0.10, 0.12, 0.17, 1.0],
        "liquid_a": [0.22, 0.84, 0.74, 0.26],
        "liquid_b": [0.26, 0.58, 0.98, 0.24],
        "liquid_c": [0.85, 0.65, 0.25, 0.16],
        "glass": [0.17, 0.20, 0.28, 0.64],
        "glass_border": [0.82, 0.90, 1.0, 0.30],
        "neo_light": [0.32, 0.37, 0.48, 0.45],
        "neo_dark": [0.04, 0.05, 0.08, 0.75],
        "btn": [0.20, 0.24, 0.33, 0.88],
        "accent": [0.16, 0.80, 0.66, 0.96],
        "danger": [0.85, 0.25, 0.34, 0.94],
        "text": [0.98, 0.99, 1.0, 1.0],
        "muted": [0.74, 0.79, 0.87, 1.0],
    },
    "Aurora Glass": {
        "bg": [0.08, 0.05, 0.15, 1.0],
        "liquid_a": [0.96, 0.36, 0.64, 0.28],
        "liquid_b": [0.22, 0.86, 0.90, 0.24],
        "liquid_c": [0.72, 0.35, 0.98, 0.20],
        "glass": [0.19, 0.12, 0.30, 0.60],
        "glass_border": [0.96, 0.74, 0.99, 0.32],
        "neo_light": [0.38, 0.26, 0.52, 0.42],
        "neo_dark": [0.03, 0.02, 0.07, 0.74],
        "btn": [0.25, 0.17, 0.38, 0.88],
        "accent": [0.95, 0.40, 0.65, 0.96],
        "danger": [0.88, 0.20, 0.38, 0.94],
        "text": [1.0, 0.97, 1.0, 1.0],
        "muted": [0.84, 0.74, 0.90, 1.0],
    },
    "Solar Pulse": {
        "bg": [0.12, 0.07, 0.05, 1.0],
        "liquid_a": [0.98, 0.56, 0.16, 0.28],
        "liquid_b": [0.95, 0.26, 0.38, 0.22],
        "liquid_c": [0.98, 0.82, 0.24, 0.18],
        "glass": [0.22, 0.14, 0.11, 0.62],
        "glass_border": [1.0, 0.80, 0.62, 0.32],
        "neo_light": [0.42, 0.28, 0.22, 0.42],
        "neo_dark": [0.05, 0.02, 0.01, 0.75],
        "btn": [0.29, 0.19, 0.15, 0.88],
        "accent": [0.98, 0.56, 0.18, 0.96],
        "danger": [0.86, 0.20, 0.28, 0.94],
        "text": [1.0, 0.98, 0.95, 1.0],
        "muted": [0.88, 0.76, 0.68, 1.0],
    },
    "Midnight Gold": {
        "bg": [0.06, 0.06, 0.08, 1.0],
        "liquid_a": [0.92, 0.74, 0.28, 0.24],
        "liquid_b": [0.36, 0.44, 0.78, 0.20],
        "liquid_c": [0.85, 0.55, 0.20, 0.16],
        "glass": [0.13, 0.13, 0.17, 0.66],
        "glass_border": [0.96, 0.84, 0.48, 0.30],
        "neo_light": [0.26, 0.26, 0.33, 0.42],
        "neo_dark": [0.02, 0.02, 0.03, 0.78],
        "btn": [0.18, 0.18, 0.23, 0.90],
        "accent": [0.92, 0.74, 0.28, 0.96],
        "danger": [0.84, 0.22, 0.28, 0.94],
        "text": [0.99, 0.98, 0.94, 1.0],
        "muted": [0.78, 0.75, 0.66, 1.0],
    },
    "Daylight Glass": {
        "bg": [0.88, 0.91, 0.96, 1.0],
        "liquid_a": [0.24, 0.64, 0.98, 0.28],
        "liquid_b": [0.54, 0.86, 0.76, 0.28],
        "liquid_c": [0.74, 0.52, 0.98, 0.18],
        "glass": [1.0, 1.0, 1.0, 0.64],
        "glass_border": [1.0, 1.0, 1.0, 0.88],
        "neo_light": [1.0, 1.0, 1.0, 0.80],
        "neo_dark": [0.66, 0.72, 0.82, 0.48],
        "btn": [0.94, 0.96, 0.99, 0.88],
        "accent": [0.12, 0.50, 0.94, 0.96],
        "danger": [0.84, 0.20, 0.28, 0.94],
        "text": [0.09, 0.12, 0.18, 1.0],
        "muted": [0.36, 0.42, 0.52, 1.0],
    },
    "Cyber Violet": {
        "bg": [0.07, 0.03, 0.14, 1.0],
        "liquid_a": [0.68, 0.22, 0.98, 0.30],
        "liquid_b": [0.96, 0.24, 0.76, 0.24],
        "liquid_c": [0.32, 0.78, 0.98, 0.18],
        "glass": [0.16, 0.09, 0.28, 0.62],
        "glass_border": [0.84, 0.62, 1.0, 0.34],
        "neo_light": [0.34, 0.20, 0.54, 0.42],
        "neo_dark": [0.03, 0.01, 0.06, 0.76],
        "btn": [0.22, 0.13, 0.37, 0.88],
        "accent": [0.72, 0.30, 0.99, 0.96],
        "danger": [0.90, 0.20, 0.42, 0.94],
        "text": [0.98, 0.96, 1.0, 1.0],
        "muted": [0.78, 0.70, 0.90, 1.0],
    },
    "Oceanic Depth": {
        "bg": [0.03, 0.09, 0.14, 1.0],
        "liquid_a": [0.08, 0.62, 0.86, 0.28],
        "liquid_b": [0.05, 0.85, 0.78, 0.22],
        "liquid_c": [0.18, 0.38, 0.75, 0.20],
        "glass": [0.08, 0.19, 0.28, 0.62],
        "glass_border": [0.55, 0.88, 0.98, 0.32],
        "neo_light": [0.18, 0.38, 0.52, 0.42],
        "neo_dark": [0.01, 0.04, 0.07, 0.76],
        "btn": [0.11, 0.25, 0.36, 0.88],
        "accent": [0.08, 0.74, 0.88, 0.96],
        "danger": [0.85, 0.24, 0.34, 0.94],
        "text": [0.95, 0.99, 1.0, 1.0],
        "muted": [0.68, 0.82, 0.88, 1.0],
    },
    "Crimson Velvet": {
        "bg": [0.12, 0.03, 0.06, 1.0],
        "liquid_a": [0.92, 0.16, 0.32, 0.28],
        "liquid_b": [0.68, 0.12, 0.42, 0.22],
        "liquid_c": [0.98, 0.44, 0.24, 0.16],
        "glass": [0.22, 0.07, 0.12, 0.62],
        "glass_border": [1.0, 0.58, 0.68, 0.32],
        "neo_light": [0.42, 0.14, 0.24, 0.42],
        "neo_dark": [0.05, 0.01, 0.02, 0.78],
        "btn": [0.29, 0.10, 0.17, 0.88],
        "accent": [0.94, 0.20, 0.36, 0.96],
        "danger": [0.98, 0.38, 0.18, 0.94],
        "text": [1.0, 0.96, 0.97, 1.0],
        "muted": [0.88, 0.70, 0.75, 1.0],
    },
    "Mint Breeze": {
        "bg": [0.04, 0.12, 0.10, 1.0],
        "liquid_a": [0.18, 0.92, 0.68, 0.26],
        "liquid_b": [0.24, 0.76, 0.92, 0.22],
        "liquid_c": [0.68, 0.96, 0.56, 0.16],
        "glass": [0.09, 0.22, 0.19, 0.62],
        "glass_border": [0.64, 0.98, 0.86, 0.32],
        "neo_light": [0.20, 0.44, 0.38, 0.42],
        "neo_dark": [0.01, 0.05, 0.04, 0.75],
        "btn": [0.13, 0.29, 0.25, 0.88],
        "accent": [0.18, 0.88, 0.66, 0.96],
        "danger": [0.88, 0.24, 0.32, 0.94],
        "text": [0.95, 1.0, 0.98, 1.0],
        "muted": [0.70, 0.86, 0.80, 1.0],
    },
    "Nordic Slate": {
        "bg": [0.12, 0.14, 0.18, 1.0],
        "liquid_a": [0.46, 0.64, 0.88, 0.24],
        "liquid_b": [0.62, 0.52, 0.84, 0.20],
        "liquid_c": [0.36, 0.78, 0.74, 0.16],
        "glass": [0.19, 0.22, 0.28, 0.64],
        "glass_border": [0.78, 0.84, 0.94, 0.30],
        "neo_light": [0.34, 0.39, 0.48, 0.42],
        "neo_dark": [0.05, 0.06, 0.08, 0.74],
        "btn": [0.24, 0.28, 0.35, 0.88],
        "accent": [0.44, 0.68, 0.96, 0.96],
        "danger": [0.84, 0.26, 0.34, 0.94],
        "text": [0.97, 0.98, 1.0, 1.0],
        "muted": [0.74, 0.78, 0.85, 1.0],
    },
    "Amber Dusk": {
        "bg": [0.11, 0.08, 0.04, 1.0],
        "liquid_a": [0.96, 0.68, 0.18, 0.28],
        "liquid_b": [0.86, 0.38, 0.16, 0.22],
        "liquid_c": [0.98, 0.86, 0.36, 0.18],
        "glass": [0.20, 0.15, 0.09, 0.62],
        "glass_border": [1.0, 0.84, 0.54, 0.32],
        "neo_light": [0.38, 0.29, 0.18, 0.42],
        "neo_dark": [0.04, 0.03, 0.01, 0.76],
        "btn": [0.27, 0.20, 0.12, 0.88],
        "accent": [0.96, 0.68, 0.18, 0.96],
        "danger": [0.86, 0.22, 0.26, 0.94],
        "text": [1.0, 0.98, 0.94, 1.0],
        "muted": [0.86, 0.78, 0.64, 1.0],
    },
    "Sakura Glass": {
        "bg": [0.14, 0.06, 0.11, 1.0],
        "liquid_a": [0.98, 0.52, 0.74, 0.28],
        "liquid_b": [0.82, 0.44, 0.96, 0.22],
        "liquid_c": [0.98, 0.72, 0.82, 0.18],
        "glass": [0.24, 0.11, 0.19, 0.60],
        "glass_border": [1.0, 0.78, 0.88, 0.34],
        "neo_light": [0.44, 0.22, 0.36, 0.42],
        "neo_dark": [0.06, 0.02, 0.04, 0.74],
        "btn": [0.31, 0.15, 0.25, 0.88],
        "accent": [0.98, 0.50, 0.74, 0.96],
        "danger": [0.88, 0.20, 0.36, 0.94],
        "text": [1.0, 0.97, 0.99, 1.0],
        "muted": [0.90, 0.76, 0.84, 1.0],
    },
    "Matrix Emerald": {
        "bg": [0.02, 0.08, 0.05, 1.0],
        "liquid_a": [0.10, 0.88, 0.42, 0.26],
        "liquid_b": [0.06, 0.62, 0.36, 0.22],
        "liquid_c": [0.32, 0.96, 0.58, 0.16],
        "glass": [0.06, 0.16, 0.11, 0.64],
        "glass_border": [0.48, 0.96, 0.66, 0.32],
        "neo_light": [0.14, 0.34, 0.24, 0.42],
        "neo_dark": [0.01, 0.03, 0.02, 0.78],
        "btn": [0.09, 0.22, 0.15, 0.88],
        "accent": [0.12, 0.88, 0.44, 0.96],
        "danger": [0.88, 0.22, 0.30, 0.94],
        "text": [0.94, 1.0, 0.96, 1.0],
        "muted": [0.66, 0.84, 0.72, 1.0],
    },
    "Cobalt Pulse": {
        "bg": [0.04, 0.06, 0.16, 1.0],
        "liquid_a": [0.22, 0.46, 0.98, 0.30],
        "liquid_b": [0.14, 0.82, 0.98, 0.22],
        "liquid_c": [0.48, 0.34, 0.98, 0.18],
        "glass": [0.10, 0.15, 0.32, 0.62],
        "glass_border": [0.64, 0.80, 1.0, 0.34],
        "neo_light": [0.22, 0.32, 0.58, 0.42],
        "neo_dark": [0.02, 0.03, 0.08, 0.76],
        "btn": [0.14, 0.21, 0.42, 0.88],
        "accent": [0.24, 0.50, 0.99, 0.96],
        "danger": [0.88, 0.22, 0.36, 0.94],
        "text": [0.96, 0.98, 1.0, 1.0],
        "muted": [0.72, 0.78, 0.94, 1.0],
    },
    "Ivory Cloud": {
        "bg": [0.93, 0.92, 0.89, 1.0],
        "liquid_a": [0.92, 0.64, 0.34, 0.24],
        "liquid_b": [0.36, 0.66, 0.88, 0.22],
        "liquid_c": [0.78, 0.54, 0.86, 0.16],
        "glass": [1.0, 0.99, 0.97, 0.66],
        "glass_border": [1.0, 1.0, 1.0, 0.90],
        "neo_light": [1.0, 1.0, 1.0, 0.82],
        "neo_dark": [0.72, 0.70, 0.66, 0.46],
        "btn": [0.96, 0.95, 0.92, 0.88],
        "accent": [0.84, 0.46, 0.16, 0.96],
        "danger": [0.84, 0.20, 0.26, 0.94],
        "text": [0.12, 0.11, 0.10, 1.0],
        "muted": [0.42, 0.40, 0.37, 1.0],
    },
}


class SystemFontScanner:
    @staticmethod
    def get_installed_fonts(extra_dirs: list[Path] | None = None) -> dict[str, str]:
        fonts: dict[str, str] = {}
        sys_name = platform.system().lower()
        search_dirs: list[Path] = []

        if extra_dirs:
            search_dirs.extend(extra_dirs)

        if "windows" in sys_name:
            win_dir = Path(os.environ.get("WINDIR", r"C:\Windows"))
            local_app = Path(os.environ.get("LOCALAPPDATA", ""))
            search_dirs.extend([
                win_dir / "Fonts",
                local_app / "Microsoft" / "Windows" / "Fonts",
            ])
        elif "darwin" in sys_name:
            search_dirs.extend([
                Path("/System/Library/Fonts"),
                Path("/Library/Fonts"),
                Path.home() / "Library" / "Fonts",
            ])
        else:
            search_dirs.extend([
                Path("/usr/share/fonts"),
                Path("/usr/local/share/fonts"),
                Path.home() / ".local" / "share" / "fonts",
            ])

        exts = {".ttf", ".otf"}
        for directory in search_dirs:
            if not directory or not directory.exists():
                continue
            try:
                for file_path in directory.rglob("*"):
                    if file_path.suffix.lower() in exts:
                        stem = file_path.stem
                        if stem not in fonts:
                            fonts[stem] = str(file_path)
            except Exception:
                continue

        return dict(sorted(fonts.items(), key=lambda item: item[0].lower()))

    @staticmethod
    def find_b_nazanin(fonts: dict[str, str]) -> tuple[str, str]:
        priority = ["bnazanin", "b_nazanin", "b-nazanin", "nazanin", "tahoma", "segoeui"]
        normalized = {name.lower().replace(" ", ""): (name, path) for name, path in fonts.items()}
        for key in priority:
            for norm_k, pair in normalized.items():
                if key in norm_k:
                    return pair
        return ("", "")

    @staticmethod
    def find_latin_ui_font(fonts: dict[str, str]) -> str:
        priority = ["segoeui", "tahoma", "arial", "calibri", "verdana"]
        normalized = {name.lower().replace(" ", ""): path for name, path in fonts.items()}
        for key in priority:
            if key in normalized:
                return normalized[key]
        for key in priority:
            for norm_k, path in normalized.items():
                if key in norm_k:
                    return path
        return ""


class AppConfig:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.settings_file = base_dir / "hk_studio_settings.json"
        self.library_file = base_dir / "hk_studio_library.json"
        self.liked_file = base_dir / "liked_tracks.csv"
        self.playlists_dir = base_dir / "playlists"
        self.playlists_dir.mkdir(exist_ok=True)

        self.installed_fonts = SystemFontScanner.get_installed_fonts([base_dir / "fonts"])
        default_fname, default_fpath = SystemFontScanner.find_b_nazanin(self.installed_fonts)
        self.latin_fallback_path = SystemFontScanner.find_latin_ui_font(self.installed_fonts)

        self.default_data = {
            "theme_name": "Liquid Glass",
            "custom_accent": None,
            "font_name": default_fname or "B Nazanin",
            "font_path": default_fpath,
            "font_size_px": DEFAULT_FONT_SIZE,
            "music_enabled": True,
            "carousel_enabled": True,
            "accordion_horizontal": False,
        }
        self.data: dict = dict(self.default_data)
        self.liked_tracks: list[str] = []
        self.imported_tracks: list[str] = []
        self._load()

    def _load(self) -> None:
        if self.settings_file.exists():
            try:
                loaded = json.loads(self.settings_file.read_text(encoding="utf-8"))
                self.data.update(loaded)
                if not self.data.get("font_path") or not Path(self.data["font_path"]).exists():
                    fname, fpath = SystemFontScanner.find_b_nazanin(self.installed_fonts)
                    self.data["font_name"] = fname or "B Nazanin"
                    self.data["font_path"] = fpath
            except Exception:
                self.save()
        else:
            self.save()

        if self.library_file.exists():
            try:
                raw_lib = json.loads(self.library_file.read_text(encoding="utf-8"))
                if isinstance(raw_lib, list):
                    self.imported_tracks = [str(Path(p)) for p in raw_lib if p]
            except Exception:
                self.imported_tracks = []
        else:
            self._save_library()

        if self.liked_file.exists():
            with self.liked_file.open("r", newline="", encoding="utf-8") as f:
                self.liked_tracks = [
                    row[0].strip() for row in csv.reader(f) if row and row[0].strip()
                ]
        else:
            self.liked_file.touch()

    def _save_library(self) -> None:
        self.library_file.write_text(
            json.dumps(self.imported_tracks, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_external_track(self, file_path: str) -> str:
        norm = str(Path(file_path).resolve())
        if norm not in self.imported_tracks:
            self.imported_tracks.append(norm)
            self._save_library()
        return norm

    def reset_theme_and_font_size(self) -> None:
        fname, fpath = SystemFontScanner.find_b_nazanin(self.installed_fonts)
        self.data["theme_name"] = "Liquid Glass"
        self.data["custom_accent"] = None
        self.data["font_name"] = fname or "B Nazanin"
        self.data["font_path"] = fpath
        self.data["font_size_px"] = DEFAULT_FONT_SIZE
        self.save()

    def clear_liked(self) -> None:
        self.liked_tracks.clear()
        self._save_liked()

    def save(self) -> None:
        self.settings_file.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def set(self, key: str, value: object) -> None:
        self.data[key] = value
        self.save()

    def scaled_size(self, delta: float = 0.0) -> float:
        base_px = float(self.data.get("font_size_px", DEFAULT_FONT_SIZE))
        return dp(max(10.0, min(42.0, base_px + delta)))

    def resolve_font_for_text(self, text: str) -> str:
        selected = self.data.get("font_path") or ""
        latin_font = self.latin_fallback_path or selected

        if selected and "nazanin" in Path(selected).stem.lower() and has_latin(text):
            return latin_font if latin_font and Path(latin_font).exists() else ""

        if selected and Path(selected).exists():
            return selected
        return latin_font if latin_font and Path(latin_font).exists() else ""

    def resolve_persian_input_font(self) -> str:
        selected = self.data.get("font_path") or ""
        if selected and Path(selected).exists():
            return selected
        if self.latin_fallback_path and Path(self.latin_fallback_path).exists():
            return self.latin_fallback_path
        return ""

    def active_palette(self) -> dict:
        theme = dict(THEMES.get(self.data.get("theme_name", "Liquid Glass"), THEMES["Liquid Glass"]))
        if self.data.get("custom_accent"):
            theme["accent"] = list(self.data["custom_accent"])
        return theme

    def add_liked(self, track_path: str) -> bool:
        norm = str(Path(track_path))
        if norm not in self.liked_tracks:
            self.liked_tracks.append(norm)
            self._save_liked()
            return True
        return False

    def remove_liked(self, track_path: str) -> None:
        norm = str(Path(track_path))
        if norm in self.liked_tracks:
            self.liked_tracks.remove(norm)
            self._save_liked()

    def _save_liked(self) -> None:
        with self.liked_file.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for item in self.liked_tracks:
                writer.writerow([item])

    def list_playlists(self) -> list[str]:
        names = [p.stem for p in self.playlists_dir.glob("*.csv")]
        base_cats = ["همه آهنگ‌ها", "فایل‌های اضافه‌شده"]
        return base_cats + sorted(names)

    def load_playlist_tracks(self, name: str) -> list[str]:
        existing_imported = [str(Path(p)) for p in self.imported_tracks if Path(p).exists()]
        if name == "فایل‌های اضافه‌شده":
            return sorted(existing_imported)
        if name == "همه آهنگ‌ها":
            local_tracks = [
                str(p.resolve())
                for p in self.base_dir.rglob("*")
                if p.suffix.lower() in AUDIO_EXTS
            ]
            combined = list(dict.fromkeys(existing_imported + local_tracks))
            return sorted(combined)

        target = self.playlists_dir / f"{name}.csv"
        if not target.exists():
            return []
        with target.open("r", newline="", encoding="utf-8") as f:
            return [row[0].strip() for row in csv.reader(f) if row and row[0].strip()]


class AudioEngine:
    """موتور پخش صدا با مکث/ادامه واقعی و seek واقعی روی نقطه انتخاب‌شده."""

    def __init__(self) -> None:
        self._kivy_sound = None
        self.current_path: str = ""
        self.is_playing: bool = False
        self.is_paused: bool = False
        self.queue: list[str] = []
        self.queue_index: int = -1
        self._pos_sec: float = 0.0
        self._duration_sec: float = 0.0
        self._last_wall: float = 0.0
        self._tick_ev = None

    def set_queue(self, tracks: list[str], start_index: int = 0) -> None:
        self.queue = list(tracks)
        self.queue_index = start_index if 0 <= start_index < len(self.queue) else -1

    def load_and_play(self, track_path: str, start_at: float = 0.0) -> bool:
        path_obj = Path(track_path)
        if not path_obj.exists():
            return False

        norm = str(path_obj.resolve())
        if norm in self.queue:
            self.queue_index = self.queue.index(norm)

        self._stop_backend_only()
        self.current_path = norm
        self._duration_sec = probe_audio_duration_seconds(norm)
        target = max(0.0, float(start_at))
        if self._duration_sec > 0:
            target = min(target, max(0.0, self._duration_sec - 0.1))
        self._pos_sec = target
        self._last_wall = time.monotonic()

        started = self._start_backend_at(norm, target)
        if not started:
            return False

        self.is_playing = True
        self.is_paused = False
        self._start_ticker()
        return True

    def _start_backend_at(self, file_path: str, sec: float) -> bool:
        if _HAS_PYGAME_MIXER and pygame:
            try:
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.play(loops=0, start=max(0.0, sec))
                if sec > 0:
                    try:
                        pygame.mixer.music.set_pos(max(0.0, sec))
                    except Exception:
                        pass
                return True
            except Exception:
                pass

        loaded = SoundLoader.load(file_path)
        if not loaded:
            return False
        self._kivy_sound = loaded
        if self._duration_sec <= 0 and loaded.length:
            self._duration_sec = float(loaded.length)
        loaded.play()
        if sec > 0:
            try:
                loaded.seek(sec)
            except Exception:
                pass
        return True

    def _stop_backend_only(self) -> None:
        self._stop_ticker()
        if _HAS_PYGAME_MIXER and pygame:
            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
            except Exception:
                pass
        if self._kivy_sound:
            try:
                self._kivy_sound.stop()
                self._kivy_sound.unload()
            except Exception:
                pass
            self._kivy_sound = None

    def _start_ticker(self) -> None:
        self._stop_ticker()
        self._last_wall = time.monotonic()
        self._tick_ev = Clock.schedule_interval(self._on_tick, 0.05)

    def _stop_ticker(self) -> None:
        if self._tick_ev:
            self._tick_ev.cancel()
            self._tick_ev = None

    def _on_tick(self, _dt: float) -> None:
        now = time.monotonic()
        if self.is_playing and not self.is_paused:
            elapsed = max(0.0, now - self._last_wall)
            self._last_wall = now
            self._pos_sec += elapsed

            if self._kivy_sound and self._duration_sec <= 0 and self._kivy_sound.length:
                self._duration_sec = float(self._kivy_sound.length)

            if self._duration_sec > 0 and self._pos_sec >= self._duration_sec:
                self._pos_sec = self._duration_sec
                if self.queue and len(self.queue) > 1:
                    self.next_track()
                else:
                    self.stop(keep_queue=True)
        else:
            self._last_wall = now

    def next_track(self) -> bool:
        if not self.queue:
            return False
        self.queue_index = (self.queue_index + 1) % len(self.queue)
        return self.load_and_play(self.queue[self.queue_index], start_at=0.0)

    def prev_track(self) -> bool:
        if not self.queue:
            return False
        self.queue_index = (self.queue_index - 1) % len(self.queue)
        return self.load_and_play(self.queue[self.queue_index], start_at=0.0)

    def seek(self, seconds: float) -> None:
        """جابه‌جایی به ثانیه دلخواه و ادامه پخش دقیقاً از همان ثانیه."""
        if not self.current_path:
            return
        target = max(0.0, float(seconds))
        if self._duration_sec > 0:
            target = min(target, max(0.0, self._duration_sec - 0.1))

        self._pos_sec = target
        self._last_wall = time.monotonic()

        was_playing = self.is_playing and not self.is_paused
        self._stop_backend_only()
        self._start_backend_at(self.current_path, target)

        if not was_playing:
            if _HAS_PYGAME_MIXER and pygame:
                try:
                    pygame.mixer.music.pause()
                except Exception:
                    pass
            elif self._kivy_sound:
                try:
                    self._kivy_sound.stop()
                except Exception:
                    pass
            self.is_playing = False
            self.is_paused = True
        else:
            self.is_playing = True
            self.is_paused = False
            self._start_ticker()

    def pause(self) -> None:
        """مکث واقعی بدون صفر شدن زمان."""
        if not self.current_path or not self.is_playing:
            return
        self._on_tick(0.0)
        self.is_playing = False
        self.is_paused = True
        self._stop_ticker()

        if _HAS_PYGAME_MIXER and pygame:
            try:
                pygame.mixer.music.pause()
                return
            except Exception:
                pass
        if self._kivy_sound:
            try:
                self._kivy_sound.stop()
            except Exception:
                pass

    def resume(self) -> None:
        """ادامه پخش دقیقاً از ثانیه‌ای که مکث شده یا روی لاین قرار گرفته است."""
        if not self.current_path:
            return
        resume_sec = max(0.0, self._pos_sec)
        self._last_wall = time.monotonic()
        self.is_playing = True
        self.is_paused = False

        if _HAS_PYGAME_MIXER and pygame:
            try:
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.load(self.current_path)
                    pygame.mixer.music.play(loops=0, start=resume_sec)
                self._start_ticker()
                return
            except Exception:
                pass

        self._stop_backend_only()
        self._start_backend_at(self.current_path, resume_sec)
        self._start_ticker()

    def stop(self, keep_queue: bool = False) -> None:
        self._stop_backend_only()
        self.is_playing = False
        self.is_paused = False
        self._pos_sec = 0.0
        self._duration_sec = 0.0
        if not keep_queue:
            self.current_path = ""
            self.queue = []
            self.queue_index = -1

    @property
    def length(self) -> float:
        if self._duration_sec > 0:
            return self._duration_sec
        if self._kivy_sound and self._kivy_sound.length and float(self._kivy_sound.length) > 0:
            self._duration_sec = float(self._kivy_sound.length)
        return self._duration_sec

    @property
    def position(self) -> float:
        return self._pos_sec


class StyledLabel(Label):
    def __init__(self, text: str = "", muted: bool = False, size_delta: float = 0.0, **kwargs) -> None:
        self._raw_text = text
        self.muted = muted
        self._size_delta = size_delta
        kwargs["text"] = shape_ui_text(text)
        super().__init__(**kwargs)
        self.refresh_style()

    def set_raw_text(self, value: str) -> None:
        self._raw_text = value
        super(StyledLabel, self).__setattr__("text", shape_ui_text(value))
        self.refresh_style()

    def refresh_style(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not app:
            return
        pal = app.cfg.active_palette()
        self.color = pal["muted"] if self.muted else pal["text"]
        self.font_size = app.cfg.scaled_size(self._size_delta)
        font_p = app.cfg.resolve_font_for_text(self._raw_text)
        if font_p:
            try:
                self.font_name = font_p
            except Exception:
                pass


class PersianInput(TextInput):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.refresh_style()

    def refresh_style(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not app:
            return
        fp = app.cfg.resolve_persian_input_font()
        if fp:
            try:
                self.font_name = fp
            except Exception:
                pass
        self.font_size = app.cfg.scaled_size(-1)


class PersianSpinnerOption(SpinnerOption):
    def __init__(self, **kwargs) -> None:
        raw = kwargs.get("text", "")
        kwargs["text"] = shape_ui_text(raw)
        super().__init__(**kwargs)
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if app:
            fp = app.cfg.resolve_font_for_text(raw)
            if fp:
                try:
                    self.font_name = fp
                except Exception:
                    pass
            self.font_size = app.cfg.scaled_size(-1)


class PersianSpinner(Spinner):
    def __init__(self, **kwargs) -> None:
        self._raw_values: list[str] = list(kwargs.get("values", []))
        self._selected_raw: str = kwargs.get("text", self._raw_values[0] if self._raw_values else "")
        kwargs["option_cls"] = PersianSpinnerOption
        kwargs["text"] = shape_ui_text(self._selected_raw)
        kwargs["values"] = [shape_ui_text(v) for v in self._raw_values]
        super().__init__(**kwargs)
        self.refresh_style()

    def set_items(self, items: list[str], selected: str | None = None) -> None:
        self._raw_values = list(items)
        if selected and selected in self._raw_values:
            self._selected_raw = selected
        elif self._raw_values:
            self._selected_raw = self._raw_values[0]
        super(PersianSpinner, self).__setattr__("values", [shape_ui_text(v) for v in self._raw_values])
        super(PersianSpinner, self).__setattr__("text", shape_ui_text(self._selected_raw))
        self.refresh_style()

    @property
    def raw_text(self) -> str:
        return self._selected_raw

    def on_text(self, _instance, value: str) -> None:
        for raw_v in self._raw_values:
            if shape_ui_text(raw_v) == value:
                self._selected_raw = raw_v
                break
        self.refresh_style()

    def refresh_style(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not app:
            return
        pal = app.cfg.active_palette()
        self.background_color = list(pal["btn"])
        self.color = list(pal["text"])
        self.font_size = app.cfg.scaled_size(-1)
        fp = app.cfg.resolve_font_for_text(self._selected_raw)
        if fp:
            try:
                self.font_name = fp
            except Exception:
                pass


class NeoGlassButton(ButtonBehavior, BoxLayout):
    fill_color = ListProperty([0.17, 0.24, 0.39, 0.86])
    border_color = ListProperty([0.70, 0.88, 1.0, 0.34])
    light_shadow = ListProperty([0.30, 0.40, 0.58, 0.42])
    dark_shadow = ListProperty([0.02, 0.04, 0.09, 0.72])
    text_color = ListProperty([0.97, 0.99, 1.0, 1.0])

    def __init__(
        self,
        text: str = "",
        size_delta: float = 0.0,
        bold: bool = False,
        force_font_path: str = "",
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._raw_text = text
        self._size_delta = size_delta
        self._force_font_path = force_font_path
        self._press_offset = 0.0
        self.orientation = "horizontal"
        self.padding = [dp(12), dp(6)]

        with self.canvas.before:
            self._dark_col = Color(*self.dark_shadow)
            self._dark_rect = RoundedRectangle(pos=(self.x, self.y - dp(2.5)), size=self.size, radius=[dp(16)])
            self._bg_col = Color(*self.fill_color)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(16)])
            self._light_col = Color(*self.light_shadow)
            self._light_line = Line(
                points=[self.x + dp(14), self.top - dp(1.5), self.right - dp(14), self.top - dp(1.5)],
                width=1.2,
            )
            self._bd_col = Color(*self.border_color)
            self._bd_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(16)),
                width=1.15,
            )

        self.label = Label(
            text=shape_ui_text(text),
            bold=bold,
            color=self.text_color,
            halign="center",
            valign="middle",
        )
        self.label.bind(size=lambda lbl, sz: setattr(lbl, "text_size", sz))
        self.add_widget(self.label)

        self.bind(
            pos=self._redraw,
            size=self._redraw,
            fill_color=self._sync_colors,
            border_color=self._sync_colors,
            light_shadow=self._sync_colors,
            dark_shadow=self._sync_colors,
            text_color=self._sync_text,
        )
        self.refresh_style()

    @property
    def text(self) -> str:
        return self.label.text

    @text.setter
    def text(self, val: str) -> None:
        self._raw_text = val
        self.label.text = shape_ui_text(val)
        self.refresh_style()

    def refresh_style(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not app:
            return
        pal = app.cfg.active_palette()
        self.text_color = list(pal["text"])
        self.border_color = list(pal["glass_border"])
        self.light_shadow = list(pal["neo_light"])
        self.dark_shadow = list(pal["neo_dark"])
        self.label.font_size = app.cfg.scaled_size(self._size_delta)

        fp = self._force_font_path or app.cfg.resolve_font_for_text(self._raw_text)
        if fp and Path(fp).exists():
            try:
                self.label.font_name = fp
            except Exception:
                pass

    def _sync_text(self, *_args) -> None:
        self.label.color = self.text_color

    def _sync_colors(self, *_args) -> None:
        self._bg_col.rgba = self.fill_color
        self._bd_col.rgba = self.border_color
        self._light_col.rgba = self.light_shadow
        self._dark_col.rgba = self.dark_shadow

    def _redraw(self, *_args) -> None:
        y_off = self._press_offset
        self._dark_rect.pos = (self.x, self.y - dp(2.5))
        self._dark_rect.size = self.size
        self._bg_rect.pos = (self.x, self.y + y_off)
        self._bg_rect.size = self.size
        self._light_line.points = [
            self.x + dp(14),
            self.top + y_off - dp(1.5),
            self.right - dp(14),
            self.top + y_off - dp(1.5),
        ]
        self._bd_line.rounded_rectangle = (self.x, self.y + y_off, self.width, self.height, dp(16))

    def on_press(self) -> None:
        self._press_offset = -dp(1.5)
        self._bg_col.rgba = [
            min(1.0, self.fill_color[0] + 0.12),
            min(1.0, self.fill_color[1] + 0.12),
            min(1.0, self.fill_color[2] + 0.12),
            self.fill_color[3],
        ]
        self._redraw()

    def on_release(self) -> None:
        self._press_offset = 0.0
        self._bg_col.rgba = self.fill_color
        self._redraw()


class IconTransportButton(ButtonBehavior, BoxLayout):
    fill_color = ListProperty([0.17, 0.24, 0.39, 0.88])
    border_color = ListProperty([0.70, 0.88, 1.0, 0.36])
    light_shadow = ListProperty([0.30, 0.40, 0.58, 0.45])
    dark_shadow = ListProperty([0.02, 0.04, 0.09, 0.75])
    icon_color = ListProperty([0.98, 0.99, 1.0, 1.0])

    def __init__(self, icon_mode: str = "play", pulse: bool = False, **kwargs) -> None:
        super().__init__(**kwargs)
        self.icon_mode = icon_mode
        self._pulse_enabled = pulse
        self._pulse_phase = 0.0
        self._press_dy = 0.0

        with self.canvas.before:
            self._dark_col = Color(*self.dark_shadow)
            self._dark_rect = RoundedRectangle(pos=(self.x, self.y - dp(3)), size=self.size, radius=[dp(18)])
            self._bg_col = Color(*self.fill_color)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(18)])
            self._light_col = Color(*self.light_shadow)
            self._light_line = Line(points=[0, 0, 0, 0], width=1.25)
            self._bd_col = Color(*self.border_color)
            self._bd_line = Line(rounded_rectangle=(0, 0, 10, 10, dp(18)), width=1.2)

        with self.canvas.after:
            self._icon_col = Color(*self.icon_color)
            self._icon_group: list = []

        self.bind(
            pos=self._redraw,
            size=self._redraw,
            fill_color=self._sync_colors,
            border_color=self._sync_colors,
            light_shadow=self._sync_colors,
            dark_shadow=self._sync_colors,
            icon_color=self._sync_colors,
        )
        if self._pulse_enabled:
            Clock.schedule_interval(self._step_pulse, 0.05)

    def set_icon_mode(self, mode: str) -> None:
        if self.icon_mode != mode:
            self.icon_mode = mode
            self._redraw()

    def _step_pulse(self, dt: float) -> None:
        if self.icon_mode == "pause":
            self._pulse_phase += dt * 4.0
            glow = 0.05 * (0.5 + 0.5 * math.sin(self._pulse_phase))
            self._bg_col.rgba = [
                min(1.0, self.fill_color[0] + glow),
                min(1.0, self.fill_color[1] + glow),
                min(1.0, self.fill_color[2] + glow),
                self.fill_color[3],
            ]
        else:
            self._bg_col.rgba = self.fill_color

    def _sync_colors(self, *_args) -> None:
        self._bg_col.rgba = self.fill_color
        self._bd_col.rgba = self.border_color
        self._light_col.rgba = self.light_shadow
        self._dark_col.rgba = self.dark_shadow
        self._icon_col.rgba = self.icon_color

    def _clear_icon(self) -> None:
        for item in self._icon_group:
            try:
                self.canvas.after.remove(item)
            except Exception:
                pass
        self._icon_group.clear()

    def _redraw(self, *_args) -> None:
        dy = self._press_dy
        self._dark_rect.pos = (self.x, self.y - dp(3))
        self._dark_rect.size = self.size
        self._bg_rect.pos = (self.x, self.y + dy)
        self._bg_rect.size = self.size
        self._light_line.points = [
            self.x + dp(14),
            self.top + dy - dp(1.5),
            self.right - dp(14),
            self.top + dy - dp(1.5),
        ]
        self._bd_line.rounded_rectangle = (self.x, self.y + dy, self.width, self.height, dp(18))

        self._clear_icon()
        cx = self.center_x
        cy = self.center_y + dy
        r = min(self.width, self.height) * 0.22

        with self.canvas.after:
            Color(*self.icon_color)
            if self.icon_mode == "play":
                tri = Triangle(points=[cx - r * 0.65, cy - r, cx - r * 0.65, cy + r, cx + r * 0.95, cy])
                self._icon_group.append(tri)
            elif self.icon_mode == "pause":
                bar_w = max(dp(4), r * 0.55)
                gap = max(dp(4), r * 0.45)
                b1 = RoundedRectangle(pos=(cx - gap - bar_w, cy - r), size=(bar_w, r * 2), radius=[dp(2)])
                b2 = RoundedRectangle(pos=(cx + gap, cy - r), size=(bar_w, r * 2), radius=[dp(2)])
                self._icon_group.extend([b1, b2])
            elif self.icon_mode == "stop":
                sq = RoundedRectangle(pos=(cx - r * 0.8, cy - r * 0.8), size=(r * 1.6, r * 1.6), radius=[dp(3)])
                self._icon_group.append(sq)
            elif self.icon_mode == "next":
                tri = Triangle(points=[cx - r * 0.85, cy - r * 0.85, cx - r * 0.85, cy + r * 0.85, cx + r * 0.45, cy])
                bar = RoundedRectangle(pos=(cx + r * 0.55, cy - r * 0.85), size=(max(dp(3), r * 0.35), r * 1.7), radius=[dp(1.5)])
                self._icon_group.extend([tri, bar])
            elif self.icon_mode == "prev":
                tri = Triangle(points=[cx + r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85, cx - r * 0.45, cy])
                bar = RoundedRectangle(pos=(cx - r * 0.85, cy - r * 0.85), size=(max(dp(3), r * 0.35), r * 1.7), radius=[dp(1.5)])
                self._icon_group.extend([tri, bar])

    def on_press(self) -> None:
        self._press_dy = -dp(2)
        self._redraw()

    def on_release(self) -> None:
        self._press_dy = 0.0
        self._redraw()


class GlassCard(BoxLayout):
    glass_color = ListProperty([0.14, 0.21, 0.35, 0.56])
    border_color = ListProperty([0.70, 0.88, 1.0, 0.34])
    dark_shadow = ListProperty([0.02, 0.04, 0.09, 0.72])

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        with self.canvas.before:
            self._sh_col = Color(*self.dark_shadow)
            self._sh_rect = RoundedRectangle(pos=(self.x, self.y - dp(3)), size=self.size, radius=[dp(22)])
            self._col = Color(*self.glass_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(22)])
            self._bd_col = Color(*self.border_color)
            self._bd_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(22)),
                width=1.2,
            )
        self.bind(
            pos=self._sync,
            size=self._sync,
            glass_color=self._sync_col,
            border_color=self._sync_col,
            dark_shadow=self._sync_col,
        )

    def _sync(self, *_args) -> None:
        self._sh_rect.pos = (self.x, self.y - dp(3))
        self._sh_rect.size = self.size
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._bd_line.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(22))

    def _sync_col(self, *_args) -> None:
        self._sh_col.rgba = self.dark_shadow
        self._col.rgba = self.glass_color
        self._bd_col.rgba = self.border_color


class SeekTimeline(Slider):
    def __init__(
        self,
        on_preview: Callable[[float], None] | None = None,
        on_commit: Callable[[float], None] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(min=0.0, max=100.0, value=0.0, **kwargs)
        self._on_preview = on_preview
        self._on_commit = on_commit
        self._dragging = False

    @property
    def is_dragging(self) -> bool:
        return self._dragging

    def _calc_val(self, touch_x: float) -> float:
        if self.width <= 0:
            return float(self.value)
        ratio = max(0.0, min(1.0, (touch_x - self.x) / self.width))
        return float(self.min + ratio * (self.max - self.min))

    def on_touch_down(self, touch) -> bool:
        if self.collide_point(*touch.pos):
            self._dragging = True
            self.value = self._calc_val(touch.x)
            if self._on_preview:
                self._on_preview(float(self.value))
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch) -> bool:
        if self._dragging:
            self.value = self._calc_val(touch.x)
            if self._on_preview:
                self._on_preview(float(self.value))
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch) -> bool:
        if self._dragging:
            self._dragging = False
            final_val = self._calc_val(touch.x)
            self.value = final_val
            if self._on_commit:
                self._on_commit(final_val)
            return True
        return super().on_touch_up(touch)


def show_alert(message: str, title: str = "پیام") -> None:
    app: HKStudioApp = App.get_running_app()  # type: ignore
    pal = app.cfg.active_palette() if app else THEMES["Liquid Glass"]
    box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
    lbl = StyledLabel(text=message, halign="center", valign="middle")
    lbl.bind(size=lambda l, s: setattr(l, "text_size", s))
    btn = NeoGlassButton(text="بستن", bold=True, size_hint_y=None, height=dp(44), fill_color=pal["accent"])
    popup = Popup(
        title=shape_ui_text(title),
        content=box,
        size_hint=(0.82, 0.36),
        background_color=pal["bg"],
    )
    btn.bind(on_press=lambda _b: popup.dismiss())
    box.add_widget(lbl)
    box.add_widget(btn)
    popup.open()


def pick_audio_file_from_system(on_selected: Callable[[str], None]) -> None:
    if _HAS_TK_DIALOG and tk and tk_filedialog:
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            file_path = tk_filedialog.askopenfilename(
                title="انتخاب فایل صوتی",
                filetypes=[
                    ("Audio Files", "*.mp3 *.wav *.ogg *.flac *.m4a *.aac"),
                    ("All Files", "*.*"),
                ],
            )
            root.destroy()
            if file_path:
                on_selected(file_path)
            return
        except Exception:
            pass

    from kivy.uix.filechooser import FileChooserIconView

    app: HKStudioApp = App.get_running_app()  # type: ignore
    pal = app.cfg.active_palette() if app else THEMES["Liquid Glass"]
    box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
    chooser = FileChooserIconView(path=str(Path.home()), filters=["*.mp3", "*.wav", "*.ogg", "*.flac", "*.m4a"])
    popup = Popup(title=shape_ui_text("انتخاب فایل صوتی"), content=box, size_hint=(0.9, 0.85), background_color=pal["bg"])

    def _on_submit(_ch, selection, _touch=None) -> None:
        if selection:
            popup.dismiss()
            on_selected(selection[0])

    chooser.bind(on_submit=_on_submit)
    sel_b = NeoGlassButton(text="انتخاب فایل", bold=True, size_hint_y=None, height=dp(44), fill_color=pal["accent"])
    sel_b.bind(on_press=lambda _b: _on_submit(chooser, chooser.selection))
    box.add_widget(chooser)
    box.add_widget(sel_b)
    popup.open()


class LiquidBackdropScreen(Screen):
    bg_color = ListProperty([0.05, 0.08, 0.16, 1.0])
    blob_a_color = ListProperty([0.12, 0.72, 0.98, 0.28])
    blob_b_color = ListProperty([0.60, 0.28, 0.96, 0.25])
    blob_c_color = ListProperty([0.14, 0.88, 0.72, 0.16])

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._bg_layer = FloatLayout()
        self._phase = 0.0

        with self._bg_layer.canvas.before:
            self._bg_col = Color(*self.bg_color)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)

            self._blob_a_col = Color(*self.blob_a_color)
            self._blob_a = Ellipse(pos=self.pos, size=(dp(260), dp(260)))

            self._blob_b_col = Color(*self.blob_b_color)
            self._blob_b = Ellipse(pos=self.pos, size=(dp(320), dp(320)))

            self._blob_c_col = Color(*self.blob_c_color)
            self._blob_c = Ellipse(pos=self.pos, size=(dp(220), dp(220)))

        super().add_widget(self._bg_layer)
        self.bind(
            pos=self._sync_bg,
            size=self._sync_bg,
            bg_color=self._sync_colors,
            blob_a_color=self._sync_colors,
            blob_b_color=self._sync_colors,
            blob_c_color=self._sync_colors,
        )
        Clock.schedule_interval(self._animate_blobs, 0.05)

    def add_widget(self, widget, *args, **kwargs) -> None:
        if widget is self._bg_layer:
            return super().add_widget(widget, *args, **kwargs)
        self._bg_layer.add_widget(widget, *args, **kwargs)

    def _animate_blobs(self, dt: float) -> None:
        self._phase += dt * 0.9
        self._sync_bg()

    def _sync_bg(self, *_args) -> None:
        self._bg_layer.pos = self.pos
        self._bg_layer.size = self.size
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size

        w, h = self.size
        m = min(w, h)
        dx = math.sin(self._phase) * dp(14)
        dy = math.cos(self._phase * 0.8) * dp(12)

        self._blob_a.size = (m * 0.74, m * 0.74)
        self._blob_a.pos = (
            self.x - self._blob_a.size[0] * 0.22 + dx,
            self.top - self._blob_a.size[1] * 0.55 + dy,
        )

        self._blob_b.size = (m * 0.86, m * 0.86)
        self._blob_b.pos = (
            self.right - self._blob_b.size[0] * 0.65 - dx,
            self.y - self._blob_b.size[1] * 0.25 - dy,
        )

        self._blob_c.size = (m * 0.52, m * 0.52)
        self._blob_c.pos = (
            self.center_x - self._blob_c.size[0] * 0.5 + dy,
            self.center_y - self._blob_c.size[1] * 0.5 + dx,
        )

    def _sync_colors(self, *_args) -> None:
        self._bg_col.rgba = self.bg_color
        self._blob_a_col.rgba = self.blob_a_color
        self._blob_b_col.rgba = self.blob_b_color
        self._blob_c_col.rgba = self.blob_c_color

    def apply_theme_and_font(self, pal: dict) -> None:
        self.bg_color = list(pal["bg"])
        self.blob_a_color = list(pal["liquid_a"])
        self.blob_b_color = list(pal["liquid_b"])
        self.blob_c_color = list(pal["liquid_c"])
        self._walk_and_style(self, pal)

    def _walk_and_style(self, widget, pal: dict) -> None:
        if isinstance(widget, GlassCard):
            widget.glass_color = list(pal["glass"])
            widget.border_color = list(pal["glass_border"])
            widget.dark_shadow = list(pal["neo_dark"])
        elif isinstance(widget, NeoGlassButton):
            role = getattr(widget, "role", "btn")
            if role == "accent":
                widget.fill_color = list(pal["accent"])
            elif role == "danger":
                widget.fill_color = list(pal["danger"])
            else:
                widget.fill_color = list(pal["btn"])
            widget.refresh_style()
        elif isinstance(widget, IconTransportButton):
            role = getattr(widget, "role", "btn")
            if role == "accent":
                widget.fill_color = list(pal["accent"])
            elif role == "danger":
                widget.fill_color = list(pal["danger"])
            else:
                widget.fill_color = list(pal["btn"])
            widget.border_color = list(pal["glass_border"])
            widget.light_shadow = list(pal["neo_light"])
            widget.dark_shadow = list(pal["neo_dark"])
            widget.icon_color = list(pal["text"])
        elif isinstance(widget, StyledLabel):
            widget.refresh_style()
        elif isinstance(widget, PersianInput):
            widget.refresh_style()
        elif isinstance(widget, PersianSpinner):
            widget.refresh_style()

        for child in widget.children:
            self._walk_and_style(child, pal)


class StartScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(14))

        hero = GlassCard(orientation="vertical", padding=dp(16), spacing=dp(6), size_hint_y=None, height=dp(110))
        hero.add_widget(StyledLabel(text=APP_NAME, size_delta=8, bold=True, size_hint_y=None, height=dp(38)))
        hero.add_widget(StyledLabel(text="Glass • Liquid • Neo Audio Studio", size_delta=-1, muted=True, size_hint_y=None, height=dp(26)))
        root.add_widget(hero)

        menu_card = GlassCard(orientation="vertical", padding=dp(16), spacing=dp(11))

        open_file_b = NeoGlassButton(text="باز کردن فایل صوتی", size_delta=1, bold=True, size_hint_y=None, height=dp(50))
        open_file_b.role = "accent"  # type: ignore
        open_file_b.bind(on_press=self._open_file)
        menu_card.add_widget(open_file_b)

        items = [
            ("پخش‌کننده صوتی و تایم‌لاین", "player", "btn"),
            ("لیست علاقه‌مندی‌ها", "liked", "btn"),
            ("پلی‌لیست‌ها و جستجو", "playlists", "btn"),
            ("تنظیمات فونت و تم رنگی", "theme_font", "btn"),
            ("تنظیمات پیشرفته و کنسول", "settings_more", "btn"),
        ]
        for txt, target, role in items:
            b = NeoGlassButton(text=txt, size_delta=1, bold=True, size_hint_y=None, height=dp(48))
            b.role = role  # type: ignore
            b.bind(on_press=lambda _btn, scr=target: self._go(scr))
            menu_card.add_widget(b)

        exit_b = NeoGlassButton(text="خروج از برنامه", size_delta=1, bold=True, size_hint_y=None, height=dp(46))
        exit_b.role = "danger"  # type: ignore
        exit_b.bind(on_press=lambda _btn: App.get_running_app().stop())
        menu_card.add_widget(exit_b)

        root.add_widget(menu_card)
        self.add_widget(root)

    def _open_file(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.import_and_play_file()

    def _go(self, screen_name: str) -> None:
        self.manager.transition.direction = "left"
        self.manager.current = screen_name


class PlayScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._poll_ev = None

        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(14))
        top_bar = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(10))
        back_b = NeoGlassButton(text="بازگشت به منو", size_hint_x=0.34, bold=True)
        back_b.bind(on_press=self._back)

        open_b = NeoGlassButton(text="باز کردن فایل", size_hint_x=0.34, bold=True)
        open_b.role = "accent"  # type: ignore
        open_b.bind(on_press=self._open_file)

        top_bar.add_widget(back_b)
        top_bar.add_widget(open_b)
        top_bar.add_widget(StyledLabel(text=APP_NAME, bold=True, muted=True))
        root.add_widget(top_bar)

        stage = GlassCard(orientation="vertical", padding=dp(22), spacing=dp(14))
        self.title_lbl = StyledLabel(text="آهنگی انتخاب نشده است", size_delta=5, bold=True, halign="center")
        self.title_lbl.bind(size=lambda l, s: setattr(l, "text_size", s))

        self.status_lbl = StyledLabel(text="آماده پخش • کلید Space: پخش/مکث", size_delta=-1, muted=True, size_hint_y=None, height=dp(28))

        self.timeline = SeekTimeline(
            on_preview=self._on_timeline_preview,
            on_commit=self._on_timeline_commit,
            size_hint_y=None,
            height=dp(38),
        )

        time_row = BoxLayout(size_hint_y=None, height=dp(28))
        self.elapsed_lbl = StyledLabel(text="00:00", size_delta=-1, muted=True)
        self.duration_lbl = StyledLabel(text="00:00", size_delta=-1, muted=True)
        time_row.add_widget(self.elapsed_lbl)
        time_row.add_widget(Label())
        time_row.add_widget(self.duration_lbl)

        transport_row = BoxLayout(spacing=dp(14), size_hint_y=None, height=dp(60))
        prev_b = IconTransportButton(icon_mode="prev")
        prev_b.role = "btn"  # type: ignore
        prev_b.bind(on_press=self._prev_track)

        self.play_pause_b = IconTransportButton(icon_mode="play", pulse=True)
        self.play_pause_b.role = "accent"  # type: ignore
        self.play_pause_b.bind(on_press=self._toggle_play_pause)

        next_b = IconTransportButton(icon_mode="next")
        next_b.role = "btn"  # type: ignore
        next_b.bind(on_press=self._next_track)

        stop_b = IconTransportButton(icon_mode="stop", size_hint_x=0.65)
        stop_b.role = "danger"  # type: ignore
        stop_b.bind(on_press=self._stop_track)

        transport_row.add_widget(prev_b)
        transport_row.add_widget(self.play_pause_b)
        transport_row.add_widget(next_b)
        transport_row.add_widget(stop_b)

        stage.add_widget(self.title_lbl)
        stage.add_widget(self.status_lbl)
        stage.add_widget(self.timeline)
        stage.add_widget(time_row)
        stage.add_widget(transport_row)
        root.add_widget(stage)
        self.add_widget(root)

    def toggle_play_pause_from_shortcut(self) -> None:
        self._toggle_play_pause(None)

    def _open_file(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.import_and_play_file()

    def _sync_play_icon(self, is_playing: bool) -> None:
        self.play_pause_b.set_icon_mode("pause" if is_playing else "play")

    def on_enter(self, *_args) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if app.audio.current_path:
            self.title_lbl.set_raw_text(Path(app.audio.current_path).stem)
            self.status_lbl.set_raw_text("در حال پخش" if app.audio.is_playing else "مکث‌شده")
        self._sync_play_icon(app.audio.is_playing)
        self._update_ui(0.0)
        if not self._poll_ev:
            self._poll_ev = Clock.schedule_interval(self._update_ui, 0.08)

    def on_leave(self, *_args) -> None:
        if self._poll_ev:
            self._poll_ev.cancel()
            self._poll_ev = None

    def play_track(self, track_path: str, queue: list[str] | None = None) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if queue:
            norm_q = [str(Path(x).resolve()) for x in queue]
            norm_p = str(Path(track_path).resolve())
            idx = norm_q.index(norm_p) if norm_p in norm_q else 0
            app.audio.set_queue(norm_q, idx)
        if app.audio.load_and_play(track_path, start_at=0.0):
            self.title_lbl.set_raw_text(Path(track_path).stem)
            self.status_lbl.set_raw_text("در حال پخش")
            self._sync_play_icon(True)
            self.manager.transition.direction = "left"
            self.manager.current = "player"
            self._update_ui(0.0)
        else:
            show_alert("فایل صوتی یافت نشد یا قابل پخش نیست.", "خطای پخش")

    def _on_timeline_preview(self, seconds: float) -> None:
        self.elapsed_lbl.set_raw_text(fmt_time(seconds))

    def _on_timeline_commit(self, seconds: float) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.audio.seek(seconds)
        self.elapsed_lbl.set_raw_text(fmt_time(seconds))

    def _prev_track(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if app.audio.prev_track():
            self.title_lbl.set_raw_text(Path(app.audio.current_path).stem)
            self.status_lbl.set_raw_text("در حال پخش")
            self._sync_play_icon(True)

    def _next_track(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if app.audio.next_track():
            self.title_lbl.set_raw_text(Path(app.audio.current_path).stem)
            self.status_lbl.set_raw_text("در حال پخش")
            self._sync_play_icon(True)

    def _toggle_play_pause(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not app.audio.current_path:
            show_alert("ابتدا یک آهنگ را انتخاب کنید یا فایل باز کنید.", "راهنما")
            return
        if app.audio.is_playing:
            app.audio.pause()
            self.status_lbl.set_raw_text("مکث‌شده")
            self._sync_play_icon(False)
        else:
            app.audio.resume()
            self.status_lbl.set_raw_text("در حال پخش")
            self._sync_play_icon(True)

    def _stop_track(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.audio.stop()
        self.timeline.value = 0
        self.elapsed_lbl.set_raw_text("00:00")
        self.duration_lbl.set_raw_text("00:00")
        self.status_lbl.set_raw_text("متوقف شد")
        self._sync_play_icon(False)

    def _update_ui(self, _dt: float) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        self._sync_play_icon(app.audio.is_playing)
        length = app.audio.length
        pos = app.audio.position
        if length > 0:
            self.timeline.max = length
            if not self.timeline.is_dragging:
                self.timeline.value = min(pos, length)
            shown = float(self.timeline.value) if self.timeline.is_dragging else pos
            self.elapsed_lbl.set_raw_text(fmt_time(shown))
            self.duration_lbl.set_raw_text(fmt_time(length))
        else:
            self.elapsed_lbl.set_raw_text(fmt_time(pos))

    def _back(self, _instance) -> None:
        self.manager.transition.direction = "right"
        self.manager.current = "start"


class LikedScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))

        header = GlassCard(padding=dp(12), spacing=dp(10), size_hint_y=None, height=dp(62))
        header.add_widget(StyledLabel(text="علاقه‌مندی‌ها", size_delta=2, bold=True))
        upd_b = NeoGlassButton(text="بروزرسانی", size_hint_x=0.32, bold=True)
        upd_b.role = "accent"  # type: ignore
        upd_b.bind(on_press=lambda _b: self.refresh_list())
        header.add_widget(upd_b)

        list_card = GlassCard(orientation="vertical", padding=dp(10))
        self.scroll = ScrollView()
        self.grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        list_card.add_widget(self.scroll)

        back_b = NeoGlassButton(text="بازگشت", bold=True, size_hint_y=None, height=dp(48))
        back_b.bind(on_press=self._back)

        root.add_widget(header)
        root.add_widget(list_card)
        root.add_widget(back_b)
        self.add_widget(root)

    def on_enter(self, *_args) -> None:
        self.refresh_list()

    def refresh_list(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        tracks = list(app.cfg.liked_tracks)
        self.grid.clear_widgets()
        for track in tracks:
            play_b = NeoGlassButton(text=Path(track).stem, size_hint_y=None, height=dp(46))
            play_b.bind(on_press=lambda _b, p=track, q=tracks: self._play(p, q))

            rem_b = NeoGlassButton(text="حذف", size_hint=(None, None), size=(dp(82), dp(46)))
            rem_b.role = "danger"  # type: ignore
            rem_b.bind(on_press=lambda _b, p=track: self._unlike(p))

            self.grid.add_widget(play_b)
            self.grid.add_widget(rem_b)
        app.reapply_theme_to_current_screen()

    def _play(self, track: str, queue: list[str]) -> None:
        player: PlayScreen = self.manager.get_screen("player")  # type: ignore
        player.play_track(track, queue)

    def _unlike(self, track: str) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.cfg.remove_liked(track)
        self.refresh_list()

    def _back(self, _instance) -> None:
        self.manager.transition.direction = "right"
        self.manager.current = "start"


class PlaylistScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._all_tracks: list[str] = []

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        top_card = GlassCard(orientation="vertical", padding=dp(12), spacing=dp(8), size_hint_y=None, height=dp(116))

        row1 = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(42))
        self.spinner = PersianSpinner(text="همه آهنگ‌ها", values=["همه آهنگ‌ها"])
        self.spinner.bind(text=lambda _s, _t: self.load_current())

        add_file_b = NeoGlassButton(text="باز کردن فایل", size_hint_x=0.30, bold=True)
        add_file_b.role = "accent"  # type: ignore
        add_file_b.bind(on_press=self._add_file)

        ref_b = NeoGlassButton(text="بروزرسانی", size_hint_x=0.26, bold=True)
        ref_b.bind(on_press=lambda _b: self.load_current())

        row1.add_widget(self.spinner)
        row1.add_widget(add_file_b)
        row1.add_widget(ref_b)

        self.search_input = PersianInput(hint_text="جستجو در نام آهنگ...", multiline=False, size_hint_y=None, height=dp(40))
        self.search_input.bind(text=lambda _inp, _txt: self._render_tracks())

        top_card.add_widget(row1)
        top_card.add_widget(self.search_input)

        list_card = GlassCard(orientation="vertical", padding=dp(10))
        self.scroll = ScrollView()
        self.grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        list_card.add_widget(self.scroll)

        back_b = NeoGlassButton(text="بازگشت", bold=True, size_hint_y=None, height=dp(48))
        back_b.bind(on_press=self._back)

        root.add_widget(top_card)
        root.add_widget(list_card)
        root.add_widget(back_b)
        self.add_widget(root)

    def _add_file(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.import_and_play_file(auto_play=False, on_done=self.load_current)

    def on_enter(self, *_args) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        cats = app.cfg.list_playlists()
        self.spinner.set_items(cats, selected=self.spinner.raw_text)
        self.load_current()

    def load_current(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        cats = app.cfg.list_playlists()
        self.spinner.set_items(cats, selected=self.spinner.raw_text)
        self._all_tracks = app.cfg.load_playlist_tracks(self.spinner.raw_text)
        self._render_tracks()

    def _render_tracks(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        q = self.search_input.text.strip().lower()
        filtered = [t for t in self._all_tracks if q in Path(t).stem.lower()] if q else self._all_tracks

        self.grid.clear_widgets()
        for track in filtered:
            t_btn = NeoGlassButton(text=Path(track).stem, size_hint_y=None, height=dp(46))
            t_btn.bind(on_press=lambda _b, p=track, q_list=filtered: self._play(p, q_list))

            like_b = NeoGlassButton(text="Like", size_delta=-1, bold=True, size_hint=(None, None), size=(dp(76), dp(46)))
            like_b.role = "danger"  # type: ignore
            like_b.bind(on_press=lambda _b, p=track: self._like(p))

            self.grid.add_widget(t_btn)
            self.grid.add_widget(like_b)
        app.reapply_theme_to_current_screen()

    def _play(self, track: str, queue: list[str]) -> None:
        player: PlayScreen = self.manager.get_screen("player")  # type: ignore
        player.play_track(track, queue)

    def _like(self, track: str) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if app.cfg.add_liked(track):
            show_alert("به علاقه‌مندی‌ها اضافه شد.", "موفق")
        else:
            show_alert("این آهنگ قبلاً در علاقه‌مندی‌ها هست.", "اطلاع")

    def _back(self, _instance) -> None:
        self.manager.transition.direction = "right"
        self.manager.current = "start"


class ThemeAndFontScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._fonts_map: dict[str, str] = {}
        self._font_names: list[str] = []

        root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))

        theme_card = GlassCard(orientation="vertical", padding=dp(12), spacing=dp(8), size_hint_y=None, height=dp(248))
        t_top = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(8))
        t_top.add_widget(StyledLabel(text="تم‌های Glass و Neo (۱۶ تم)", size_delta=0, bold=True))

        reset_theme_b = NeoGlassButton(text="ریست تم", size_delta=-1, bold=True, size_hint_x=0.30)
        reset_theme_b.role = "danger"  # type: ignore
        reset_theme_b.bind(on_press=self._reset_theme)
        t_top.add_widget(reset_theme_b)
        theme_card.add_widget(t_top)

        t_scroll = ScrollView(size_hint_y=None, height=dp(134))
        t_grid = GridLayout(cols=4, spacing=dp(6), size_hint_y=None)
        t_grid.bind(minimum_height=t_grid.setter("height"))
        for theme_key in THEMES.keys():
            b = NeoGlassButton(text=theme_key, size_delta=-2, bold=True, size_hint_y=None, height=dp(38))
            b.bind(on_press=lambda _btn, name=theme_key: self._apply_preset_theme(name))
            t_grid.add_widget(b)
        t_scroll.add_widget(t_grid)

        custom_accent_b = NeoGlassButton(text="رنگ Accent سفارشی", size_delta=-1, bold=True, size_hint_y=None, height=dp(38))
        custom_accent_b.role = "accent"  # type: ignore
        custom_accent_b.bind(on_press=self._open_color_picker)

        theme_card.add_widget(t_scroll)
        theme_card.add_widget(custom_accent_b)
        root.add_widget(theme_card)

        font_card = GlassCard(orientation="vertical", padding=dp(12), spacing=dp(8))
        font_header = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        font_header.add_widget(StyledLabel(text="فونت‌های سیستم و سایز عددی", size_delta=1, bold=True))

        bnazanin_b = NeoGlassButton(text="B Nazanin", size_delta=-1, bold=True, size_hint_x=0.32)
        bnazanin_b.role = "accent"  # type: ignore
        bnazanin_b.bind(on_press=self._select_bnazanin)
        font_header.add_widget(bnazanin_b)
        font_card.add_widget(font_header)

        size_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        size_box.add_widget(StyledLabel(text="سایز فونت (عدد):", size_delta=-1, muted=True, size_hint_x=0.42))

        self.font_size_input = PersianInput(
            text=str(DEFAULT_FONT_SIZE),
            input_filter="int",
            multiline=False,
            size_hint_x=0.28,
        )
        apply_size_b = NeoGlassButton(text="اعمال سایز", size_delta=-2, bold=True, size_hint_x=0.30)
        apply_size_b.role = "accent"  # type: ignore
        apply_size_b.bind(on_press=self._apply_numeric_font_size)

        size_box.add_widget(self.font_size_input)
        size_box.add_widget(apply_size_b)
        font_card.add_widget(size_box)

        self.font_search = PersianInput(
            hint_text="جستجوی نام فونت...",
            multiline=False,
            size_hint_y=None,
            height=dp(38),
        )
        self.font_search.bind(text=lambda _i, _t: self._rebuild_font_list())
        font_card.add_widget(self.font_search)

        self.active_font_lbl = StyledLabel(text="", size_delta=-1, muted=True, size_hint_y=None, height=dp(26))
        font_card.add_widget(self.active_font_lbl)

        self.font_scroll = ScrollView()
        self.font_grid = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.font_grid.bind(minimum_height=self.font_grid.setter("height"))
        self.font_scroll.add_widget(self.font_grid)
        font_card.add_widget(self.font_scroll)
        root.add_widget(font_card)

        back_b = NeoGlassButton(text="بازگشت", bold=True, size_hint_y=None, height=dp(46))
        back_b.bind(on_press=self._back)
        root.add_widget(back_b)
        self.add_widget(root)

    def on_enter(self, *_args) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        if not self._fonts_map:
            self._fonts_map = dict(app.cfg.installed_fonts)
            self._font_names = list(self._fonts_map.keys())
        self.font_size_input.text = str(int(app.cfg.data.get("font_size_px", DEFAULT_FONT_SIZE)))
        self._refresh_status_label()
        self._rebuild_font_list()

    def _refresh_status_label(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        fname = app.cfg.data.get("font_name") or "B Nazanin"
        tname = app.cfg.data.get("theme_name") or "Liquid Glass"
        fsize = int(app.cfg.data.get("font_size_px", DEFAULT_FONT_SIZE))
        self.active_font_lbl.set_raw_text(f"تم: {tname} | فونت: {fname} | سایز: {fsize}")

    def _apply_numeric_font_size(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        raw = self.font_size_input.text.strip()
        if not raw:
            show_alert("یک عدد بین 10 تا 42 وارد کنید.", "سایز فونت")
            return
        val = max(10, min(42, int(raw)))
        self.font_size_input.text = str(val)
        app.set_font_size_px(val)
        self._refresh_status_label()

    def _reset_theme(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.reset_theme_all()
        self.font_size_input.text = str(DEFAULT_FONT_SIZE)
        self._refresh_status_label()
        show_alert("تم و سایز فونت به حالت پیش‌فرض ریست شد.", "ریست تم")

    def _rebuild_font_list(self) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        query = self.font_search.text.strip().lower()
        matches = [n for n in self._font_names if query in n.lower()] if query else self._font_names[:140]

        self.font_grid.clear_widgets()
        for fname in matches:
            fpath = self._fonts_map[fname]
            btn = NeoGlassButton(
                text=fname,
                size_delta=-1,
                size_hint_y=None,
                height=dp(38),
                force_font_path=fpath,
            )
            btn.bind(on_press=lambda _b, n=fname, p=fpath: self._apply_font(n, p))
            self.font_grid.add_widget(btn)

        app.reapply_theme_to_current_screen()

    def _apply_preset_theme(self, theme_name: str) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.set_theme(theme_name, custom_accent=None)
        self._refresh_status_label()

    def _select_bnazanin(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        fname, fpath = SystemFontScanner.find_b_nazanin(self._fonts_map)
        if fpath:
            app.set_font(fname, fpath)
            self._refresh_status_label()
            show_alert("فونت فارسی فعال شد.", "تنظیم فونت")
        else:
            show_alert("فونت B Nazanin پیدا نشد؛ از لیست انتخاب کنید.", "اطلاع")

    def _open_color_picker(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        pal = app.cfg.active_palette()
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        picker = ColorPicker()
        ok_b = NeoGlassButton(text="اعمال رنگ Accent", bold=True, size_hint_y=None, height=dp(44))
        ok_b.role = "accent"  # type: ignore
        popup = Popup(title=shape_ui_text("انتخاب رنگ سفارشی"), content=box, size_hint=(0.9, 0.82), background_color=pal["bg"])

        def _save_col(_btn) -> None:
            app.set_theme(app.cfg.data.get("theme_name", "Liquid Glass"), custom_accent=list(picker.color))
            self._refresh_status_label()
            popup.dismiss()

        ok_b.bind(on_press=_save_col)
        box.add_widget(picker)
        box.add_widget(ok_b)
        popup.open()

    def _apply_font(self, font_name: str, font_path: str) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        app.set_font(font_name, font_path)
        self._refresh_status_label()

    def _back(self, _instance) -> None:
        self.manager.transition.direction = "right"
        self.manager.current = "start"


class MoreSettingsScreen(LiquidBackdropScreen):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        app: HKStudioApp = App.get_running_app()  # type: ignore
        cfg = app.cfg.data

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))

        cmd_card = GlassCard(orientation="vertical", padding=dp(14), spacing=dp(8), size_hint_y=None, height=dp(122))
        self.cmd_input = PersianInput(
            hint_text="دستور: HELP ، HK ، RESET_THEME ، CLEAR_LIKED ، RESTART",
            multiline=False,
            size_hint_y=None,
            height=dp(40),
        )
        run_b = NeoGlassButton(text="اجرای دستور", bold=True, size_hint_y=None, height=dp(44))
        run_b.role = "accent"  # type: ignore
        run_b.bind(on_press=self._run_cmd)
        cmd_card.add_widget(self.cmd_input)
        cmd_card.add_widget(run_b)
        root.add_widget(cmd_card)

        sw_card = GlassCard(orientation="vertical", padding=dp(14), spacing=dp(10))
        grid = GridLayout(cols=2, spacing=dp(12))

        sw_music = Switch(active=bool(cfg["music_enabled"]), size_hint_x=0.35)
        sw_music.bind(active=lambda _s, val: app.cfg.set("music_enabled", bool(val)))
        grid.add_widget(StyledLabel(text="فعال‌سازی بخش موسیقی"))
        grid.add_widget(sw_music)

        sw_carousel = Switch(active=bool(cfg["carousel_enabled"]), size_hint_x=0.35)
        sw_carousel.bind(active=lambda _s, val: app.cfg.set("carousel_enabled", bool(val)))
        grid.add_widget(StyledLabel(text="منوی کشویی چپ"))
        grid.add_widget(sw_carousel)

        sw_acc = Switch(active=bool(cfg["accordion_horizontal"]), size_hint_x=0.35)
        sw_acc.bind(active=lambda _s, val: app.cfg.set("accordion_horizontal", bool(val)))
        grid.add_widget(StyledLabel(text="چیدمان افقی منوها"))
        grid.add_widget(sw_acc)

        sw_card.add_widget(grid)
        root.add_widget(sw_card)

        back_b = NeoGlassButton(text="بازگشت", bold=True, size_hint_y=None, height=dp(48))
        back_b.bind(on_press=self._back)
        root.add_widget(back_b)
        self.add_widget(root)

    def _run_cmd(self, _instance) -> None:
        app: HKStudioApp = App.get_running_app()  # type: ignore
        cmd = self.cmd_input.text.strip().upper()
        if cmd == "HELP":
            show_alert("HK | RESET_THEME | CLEAR_LIKED | RESTART | EXIT", "دستورات فعال")
        elif cmd == "HK":
            show_alert("به H.K Studio خوش آمدید!", APP_NAME)
        elif cmd == "RESET_THEME":
            app.reset_theme_all()
            show_alert("تم و سایز فونت ریست شد.", "موفق")
        elif cmd == "CLEAR_LIKED":
            app.cfg.clear_liked()
            show_alert("لیست علاقه‌مندی‌ها پاک شد.", "موفق")
        elif cmd in {"RESTART", "RESET", "R"}:
            subprocess.Popen([sys.executable, os.path.abspath(__file__)])
            app.stop()
        elif cmd == "EXIT":
            app.stop()
        else:
            show_alert("دستور نامعتبر است. HELP را وارد کنید.", "خطا")

    def _back(self, _instance) -> None:
        self.manager.transition.direction = "right"
        self.manager.current = "start"


class HKStudioApp(App):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        base_dir = Path(__file__).resolve().parent
        self.cfg = AppConfig(base_dir)
        self.audio = AudioEngine()

    def build(self) -> ScreenManager:
        Window.size = (520, 760)
        Window.minimum_width = 360
        Window.minimum_height = 540
        Window.bind(on_key_down=self._on_window_key_down)
        self.title = APP_NAME

        sm = ScreenManager(transition=SlideTransition(duration=0.16))
        screens = [
            StartScreen(name="start"),
            PlayScreen(name="player"),
            LikedScreen(name="liked"),
            PlaylistScreen(name="playlists"),
            ThemeAndFontScreen(name="theme_font"),
            MoreSettingsScreen(name="settings_more"),
        ]
        for scr in screens:
            sm.add_widget(scr)

        self.apply_global_styles(sm.screens)
        return sm

    def _is_typing_in_text_input(self) -> bool:
        def _has_focused_input(w) -> bool:
            if isinstance(w, TextInput) and w.focus:
                return True
            return any(_has_focused_input(ch) for ch in w.children)

        return bool(self.root and _has_focused_input(self.root))

    def _on_window_key_down(
        self,
        _window,
        keycode: int,
        _scancode: int,
        _codepoint: str | None,
        _modifiers: list[str],
    ) -> bool:
        if keycode != 32:
            return False
        if self._is_typing_in_text_input():
            return False
        if not self.audio.current_path:
            return False
        if self.root and self.root.has_screen("player"):
            player: PlayScreen = self.root.get_screen("player")  # type: ignore
            player.toggle_play_pause_from_shortcut()
            return True
        return False

    def import_and_play_file(self, auto_play: bool = True, on_done: Callable[[], None] | None = None) -> None:
        def _after_pick(selected_path: str) -> None:
            saved_path = self.cfg.add_external_track(selected_path)
            if on_done:
                on_done()
            if auto_play and self.root and self.root.has_screen("player"):
                player: PlayScreen = self.root.get_screen("player")  # type: ignore
                all_tracks = self.cfg.load_playlist_tracks("همه آهنگ‌ها")
                player.play_track(saved_path, queue=all_tracks)

        pick_audio_file_from_system(_after_pick)

    def set_theme(self, theme_name: str, custom_accent: list[float] | None = None) -> None:
        self.cfg.set("theme_name", theme_name)
        self.cfg.set("custom_accent", custom_accent)
        if self.root:
            self.apply_global_styles(self.root.screens)

    def reset_theme_all(self) -> None:
        self.cfg.reset_theme_and_font_size()
        if self.root:
            self.apply_global_styles(self.root.screens)

    def set_font(self, font_name: str, font_path: str) -> None:
        self.cfg.set("font_name", font_name)
        self.cfg.set("font_path", font_path)
        if self.root:
            self.apply_global_styles(self.root.screens)

    def set_font_size_px(self, px: int) -> None:
        self.cfg.set("font_size_px", int(px))
        if self.root:
            self.apply_global_styles(self.root.screens)

    def apply_global_styles(self, screens) -> None:
        pal = self.cfg.active_palette()
        for scr in screens:
            if isinstance(scr, LiquidBackdropScreen):
                scr.apply_theme_and_font(pal)

    def reapply_theme_to_current_screen(self) -> None:
        if self.root and self.root.current_screen:
            pal = self.cfg.active_palette()
            if isinstance(self.root.current_screen, LiquidBackdropScreen):
                self.root.current_screen.apply_theme_and_font(pal)

    def on_stop(self) -> None:
        self.audio.stop()


if __name__ == "__main__":
    HKStudioApp().run()