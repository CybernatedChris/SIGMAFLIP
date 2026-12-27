import os
import json
import atexit
import platform
import subprocess
import tempfile
import tkinter as tk
import tkinter.font as tkfont
import shutil

import customtkinter as ctk
import numpy as np
from PIL import Image, ImageTk

_COPIED_FONTS = []

def _purge_copied_fonts():
    for p in _COPIED_FONTS:
        try:
            os.remove(p)
        except OSError:
            pass

atexit.register(_purge_copied_fonts)

SYSTEM = platform.system()
IS_WINDOWS = SYSTEM == "Windows"
IS_MAC = SYSTEM == "Darwin"
IS_LINUX = SYSTEM == "Linux"

try:
    from fontTools.ttLib import TTFont
    HAS_FONTTOOLS = True
except ImportError:
    HAS_FONTTOOLS = False

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

MAIN_COLOR = "#E2E8F0"
SUB_COLOR = "#64748B"
GRID_COLORS = {"dark": ("#151515", "#222522"), "light": ("#f3f4f6", "#e5e7eb")}
MAX_FRAMES = 999
SPEED_FPS = {1: 0.5, 2: 1, 3: 2, 4: 4, 5: 6, 6: 12, 7: 20, 8: 30}
VERSION = "v1.4"
WARNING_DURATION = 60.0

_FONT_FAMILY_CACHE = os.path.join(tempfile.gettempdir(), "sigmaflip_font_family.json")


def _font_cache_key(font_path):
    try:
        st = os.stat(font_path)
        return [os.path.basename(font_path), st.st_size, int(st.st_mtime)]
    except OSError:
        return None


def extract_font_family(font_path):
    key = _font_cache_key(font_path)
    if key is not None:
        try:
            with open(_FONT_FAMILY_CACHE, "r") as f:
                cached = json.load(f)
            if cached.get("key") == key and cached.get("family"):
                return cached["family"]
        except Exception:
            pass

    family = _parse_font_family(font_path)

    if key is not None:
        try:
            with open(_FONT_FAMILY_CACHE, "w") as f:
                json.dump({"key": key, "family": family}, f)
        except Exception:
            pass
    return family


def _parse_font_family(font_path):
    if HAS_FONTTOOLS:
        try:
            tt = TTFont(font_path)
            for rec in tt['name'].names:
                if rec.nameID == 1 and rec.platformID in (0, 3):
                    name = rec.toUnicode()
                    tt.close()
                    if name:
                        return name
            tt.close()
        except Exception:
            pass
    name = os.path.splitext(os.path.basename(font_path))[0]
    for s in ["Regular", "Bold", "Italic", "Light", "Medium",
               "Thin", "Black", "ExtraBold", "SemiBold"]:
        name = name.replace(s, "").replace("-", " ").replace("_", " ").strip()
    return name or "Arial"

def load_custom_font(root, font_path):
    fallback = "Arial"
    if not os.path.exists(font_path):
        return fallback

    family = extract_font_family(font_path)
    if not family:
        return fallback

    if IS_WINDOWS:
        try:
            import ctypes
            if ctypes.windll.gdi32.AddFontResourceExW(
                    os.path.abspath(font_path), 0x10, 0) == 0:
                return fallback
        except Exception:
            return fallback
    elif IS_MAC:
        try:
            import ctypes
            ct = ctypes.cdll.LoadLibrary('/System/Library/Frameworks/CoreText.framework/CoreText')
            cf = ctypes.cdll.LoadLibrary('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
            cf.CFStringCreateWithCString.restype = ctypes.c_void_p
            cf.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int32]
            cf.CFURLCreateWithFileSystemPath.restype = ctypes.c_void_p
            cf.CFURLCreateWithFileSystemPath.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int32, ctypes.c_bool]
            ct.CTFontManagerRegisterFontsForURL.restype = ctypes.c_bool
            ct.CTFontManagerRegisterFontsForURL.argtypes = [ctypes.c_void_p, ctypes.c_int32, ctypes.c_void_p]
            s = cf.CFStringCreateWithCString(None, os.path.abspath(font_path).encode('utf-8'), 0x08000100)
            u = cf.CFURLCreateWithFileSystemPath(None, s, 0, False)
            if not ct.CTFontManagerRegisterFontsForURL(u, 0, None):
                dest = os.path.expanduser(f"~/Library/Fonts/{os.path.basename(font_path)}")
                if not os.path.exists(dest):
                    shutil.copy2(font_path, dest)
                    _COPIED_FONTS.append(dest)
        except Exception:
            return fallback
    elif IS_LINUX:
        try:
            d = os.path.join(os.path.expanduser("~/.local/share/fonts"), "sigmaflip")
            os.makedirs(d, exist_ok=True)
            dest = os.path.join(d, os.path.basename(font_path))
            if not os.path.exists(dest):
                shutil.copy2(font_path, dest)
                _COPIED_FONTS.append(dest)
                subprocess.run(["fc-cache", d], capture_output=True, timeout=20)
        except Exception:
            return fallback

    root.update_idletasks()
    available = tkfont.families()
    if family in available:
        return family
    for f in available:
        if f.lower() == family.lower():
            return f
    word = family.split()[0].lower()
    matches = [f for f in available if word in f.lower()]
    return matches[0] if matches else fallback


GLYPH_FAMILY = "Segoe UI Symbol" if IS_WINDOWS else None
_NAMED_FONTS = {}


def symbol_font(family, size, weight="bold", scaling=1.0):
    px = -round(abs(size) * scaling)
    if GLYPH_FAMILY:
        key = (family, px, weight)
        if key not in _NAMED_FONTS:
            _NAMED_FONTS[key] = tkfont.Font(family=(GLYPH_FAMILY, family), size=px,
                                            weight=weight)
        family = _NAMED_FONTS[key].name
    return (family, px, weight)


def nine_slice(src, size, inset=8):
    w, h = size
    sw, sh = src.size
    i = max(1, min(inset, sw // 2, sh // 2, w // 2, h // 2))
    mw, mh = w - 2 * i, h - 2 * i
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    patches = [
        ((0, 0, i, i), (i, i), (0, 0)),                       # top-left
        ((sw - i, 0, sw, i), (i, i), (w - i, 0)),             # top-right
        ((0, sh - i, i, sh), (i, i), (0, h - i)),             # bottom-left
        ((sw - i, sh - i, sw, sh), (i, i), (w - i, h - i)),   # bottom-right
        ((i, 0, sw - i, i), (mw, i), (i, 0)),                 # top edge
        ((i, sh - i, sw - i, sh), (mw, i), (i, h - i)),       # bottom edge
        ((0, i, i, sh - i), (i, mh), (0, i)),                 # left edge
        ((sw - i, i, sw, sh - i), (i, mh), (w - i, i)),       # right edge
        ((i, i, sw - i, sh - i), (mw, mh), (i, i)),           # center
    ]
    for box, dst, pos in patches:
        out.paste(src.crop(box).resize(dst, Image.Resampling.NEAREST), pos)
    return out


def _widget_offset_in(widget, ancestor):
    x, y = 0, 0
    cur = widget
    while cur is not None and cur is not ancestor:
        x += cur.winfo_x()
        y += cur.winfo_y()
        parent_name = cur.winfo_parent()
        if not parent_name:
            break
        try:
            cur = cur.nametowidget(parent_name)
        except Exception:
            break
    if cur is ancestor:
        return x, y
    return widget.winfo_rootx() - ancestor.winfo_rootx(), widget.winfo_rooty() - ancestor.winfo_rooty()


def _wrap_widget_draw_for_grid(widget):
    if getattr(widget, "_sf_draw_wrapped", False):
        return
    orig_draw = getattr(widget, "_draw", None)
    if not callable(orig_draw):
        return
    widget._sf_draw_wrapped = True

    def _wrapped_draw(*args, **kwargs):
        res = orig_draw(*args, **kwargs)
        bg_c = getattr(widget, "_bg_canvas", None)
        if bg_c is not None:
            stack_grid(bg_c)
        c = getattr(widget, "_canvas", None)
        if c is not None:
            stack_grid(c)
        return res

    widget._draw = _wrapped_draw


def _hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _make_grid_photo(width, height, bg_hex, line_hex, x_off=0, y_off=0):
    w = max(1, int(width))
    h = max(1, int(height))
    arr = np.empty((h, w, 3), dtype=np.uint8)
    arr[:] = _hex_to_rgb(bg_hex)
    line_rgb = _hex_to_rgb(line_hex)
    sx = (-int(x_off)) % 10
    sy = (-int(y_off)) % 10
    arr[:, sx::10] = line_rgb
    arr[sy::10, :] = line_rgb
    return ImageTk.PhotoImage(Image.fromarray(arr))


def draw_grid_lines(canvas, width, height, line_color, tag="grid", x_off=0, y_off=0,
                    x_limit=None):
    canvas.delete(tag)
    grid_spacing = 10
    start_x = (-int(x_off)) % grid_spacing
    start_y = (-int(y_off)) % grid_spacing
    across = width + grid_spacing if x_limit is None else x_limit
    for x in range(start_x, across, grid_spacing):
        canvas.create_line(x, 0, x, height, fill=line_color, width=1, tags=tag)
    for y in range(start_y, height + grid_spacing, grid_spacing):
        canvas.create_line(0, y, width if x_limit is None else x_limit, y,
                           fill=line_color, width=1, tags=tag)
    stack_grid(canvas, tag)


def stack_grid(canvas, tag="grid"):
    if not isinstance(canvas, tk.Canvas):
        return
    try:
        if not canvas.find_withtag(tag):
            return
        canvas.tag_lower(tag)
        if canvas.find_withtag("inner_parts"):
            canvas.tag_raise(tag, "inner_parts")
        for fg_tag in ("grid_text", "face", "image"):
            if canvas.find_withtag(fg_tag):
                canvas.tag_raise(fg_tag)
    except tk.TclError:
        return


def draw_grid_on_canvas(canvas, width, height, mode):
    bg_color, line_color = GRID_COLORS["light" if mode == "light" else "dark"]
    canvas.configure(bg=bg_color)
    canvas.delete("all")
    if width > 1 and height > 1:
        photo = _make_grid_photo(width, height, bg_color, line_color)
        canvas._sf_grid_photo = photo
        canvas.create_image(0, 0, anchor="nw", image=photo, tags="grid")
    canvas.tk.call('lower', canvas._w)


class GridLabel(ctk.CTkLabel):
    
    _grid_fixed_width = None

    def __init__(self, *args, **kwargs):
        width = kwargs.get("width")
        if width is None and len(args) > 1:
            width = args[1]
        self._grid_fixed_width = width or None
        self._grid_var = kwargs.get("textvariable")
        super().__init__(*args, **kwargs)
        if self._grid_var is not None:
            self._grid_var.trace_add("write", self._on_var_write)
            self._pull_var()

    def _pull_var(self):
        value = self._grid_var.get()
        if value != self._text:
            self._text = value
            self._draw()

    def _on_var_write(self, *_):
        self._pull_var()

    def _hide_inner_labels(self):
        for attr in ("_label", "_image_label"):
            child = getattr(self, attr, None)
            if child is None:
                continue
            try:
                child.grid_forget()
                child.pack_forget()
                child.place(x=-2, y=-2, width=1, height=1)
            except Exception:
                pass

    def _resize_to(self, w, h):
        pad = self._apply_widget_scaling(4)
        dw, dh = round(w + 2 * pad), round(h + 2 * pad)
        if self._grid_fixed_width is not None:
            dw = max(dw, round(self._apply_widget_scaling(self._grid_fixed_width)))
        if abs(dw - self._desired_width) < 1 and abs(dh - self._desired_height) < 1:
            return
        self._desired_width, self._desired_height = dw, dh
        super().configure(require_redraw=False, width=dw, height=dh)

    def _create_grid(self):
        self._hide_inner_labels()

    def _draw(self, no_color_updates=False):
        super()._draw(no_color_updates)
        self._hide_inner_labels()
        pad = self._apply_widget_scaling(4)
        anchor = "nw" if self._anchor == "center" else self._anchor
        centred = anchor in ("n", "center")
        v_centred = "n" not in anchor and "s" not in anchor
        x = self.winfo_width() / 2 if centred else pad
        y = self.winfo_height() / 2 if v_centred else pad
        key = (self._text, str(self._font), self._wraplength,
               self._apply_appearance_mode(self._text_color),
               anchor, x, y,
               ctk.get_appearance_mode().lower(),
               self._get_widget_scaling())
        if getattr(self, "_grid_draw_key", None) == key \
                and getattr(self, "_grid_image", None) is self._image:
            stack_grid(self._canvas)
            return
        self._grid_draw_key = key
        self._grid_image = self._image
        self._canvas.delete("grid_text")
        item = None
        if self._text:
            item = self._canvas.create_text(
                x, y, text=self._text, anchor=anchor,
                font=self._apply_font_scaling(self._font),
                fill=self._apply_appearance_mode(self._text_color),
                width=self._apply_widget_scaling(self._wraplength),
                tags="grid_text")
        elif self._image is not None:
            if isinstance(self._image, ctk.CTkImage):
                self._grid_photo = self._image.create_scaled_photo_image(
                    self._get_widget_scaling(), self._get_appearance_mode())
                picture = self._grid_photo
            else:
                picture = self._image
            item = self._canvas.create_image(x, y, image=picture, anchor=anchor,
                                             tags="grid_text")

        if item is None:
            self._resize_to(0, 0)
            stack_grid(self._canvas)
            return
        x0, y0, x1, y1 = self._canvas.bbox(item)
        if x1 is not None:
            self._resize_to(x1 - x0, y1 - y0)
        stack_grid(self._canvas)

    def configure(self, require_redraw=False, **kwargs):
        if "width" in kwargs:
            self._grid_fixed_width = kwargs.pop("width")
        if "textvariable" in kwargs:
            var = kwargs.pop("textvariable")
            if var is not self._grid_var:
                if self._grid_var is not None:
                    self._grid_var.trace_remove("write", self._on_var_write)
                self._grid_var = var
                if var is not None:
                    var.trace_add("write", self._on_var_write)
                    self._pull_var()
        if any(k in kwargs for k in ("text", "font", "wraplength", "text_color", "image", "anchor")):
            require_redraw = True
        super().configure(require_redraw=require_redraw, **kwargs)


def stamp_grid_backdrops(root, mode=None, origin=None):
    mode = mode or ctk.get_appearance_mode().lower()
    line_color = GRID_COLORS["light" if mode == "light" else "dark"][1]
    origin_widget = origin if origin is not None else root
    bg_fill = GRID_COLORS["light" if mode == "light" else "dark"][0]

    def hides_backdrop(widget):
        fill = widget.cget("fg_color")
        if isinstance(fill, (tuple, list)):
            fill = fill[0] if mode == "light" else fill[-1]
        return fill in ("transparent", bg_fill)

    targets, stack = [], [root]
    while stack:
        current = stack.pop()
        children = current.winfo_children()
        if current is root and root is not origin_widget and isinstance(root, ctk.CTkBaseClass):
            if not getattr(root, "_sf_flat", False) and not isinstance(root, ctk.CTkScrollbar) and not getattr(root, "_sf_face", False):
                bg_c = getattr(root, "_bg_canvas", None)
                if bg_c is not None:
                    targets.append((root, bg_c))
                if hides_backdrop(root) or bg_c is not None:
                    c = getattr(root, "_canvas", None)
                    if c is not None:
                        targets.append((root, c))
        for child in children:
            if getattr(child, "_sf_flat", False):
                continue
            stack.append(child)
            if not isinstance(child, ctk.CTkBaseClass):
                continue
            if isinstance(child, ctk.CTkScrollbar) or getattr(child, "_sf_face", False):
                continue
            bg_canvas = getattr(child, "_bg_canvas", None)
            if bg_canvas is not None:
                targets.append((child, bg_canvas))
            if hides_backdrop(child) or bg_canvas is not None:
                canvas = getattr(child, "_canvas", None)
                if canvas is not None:
                    targets.append((child, canvas))

    stamped = []
    for widget, canvas in targets:
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if w <= 1 or h <= 1:
            continue
        _wrap_widget_draw_for_grid(widget)
        limit = None
        if canvas.find_withtag("inner_parts_left"):
            left, right = canvas.bbox("inner_parts_left"), canvas.bbox("inner_parts_right")
            if left and right:
                limit = min(int(left[2]), int(right[0]))
        x_off, y_off = _widget_offset_in(canvas, origin_widget)
        key = (w, h, limit, x_off, y_off, mode)
        if getattr(canvas, "_grid_stamp_key", None) == key:
            stack_grid(canvas)
            stamped.append(widget)
            continue
        canvas._grid_stamp_key = key
        draw_grid_lines(canvas, w, h, line_color, x_off=x_off, y_off=y_off, x_limit=limit)
        stamped.append(widget)
    return stamped


def attach_grid_background(window):
    canvas = tk.Canvas(window, bg=GRID_COLORS["dark"][0], highlightthickness=0, bd=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    window._sf_bg_canvas = canvas
    last_grid = {"w": 0, "h": 0, "mode": None}

    def _is_inside_flat(w):
        cur = w
        while cur is not None and cur is not window:
            if getattr(cur, "_sf_flat", False):
                return True
            cur = getattr(cur, "master", None)
        return False

    def draw_bg(event=None):
        try:
            if not window.winfo_exists():
                return
            mode = ctk.get_appearance_mode().lower()
            target = event.widget if event is not None else window
            if target is window or target is canvas or event is None:
                w = window.winfo_width()
                h = window.winfo_height()
                if w > 1 and h > 1 and (w, h, mode) != (last_grid["w"], last_grid["h"], last_grid["mode"]):
                    last_grid.update(w=w, h=h, mode=mode)
                    draw_grid_on_canvas(canvas, w, h, mode)
                stamp_grid_backdrops(window, mode, origin=window)
            else:
                if not isinstance(target, ctk.CTkBaseClass):
                    parent = getattr(target, "master", None)
                    if isinstance(parent, ctk.CTkBaseClass):
                        target = parent
                if not _is_inside_flat(target):
                    stamp_grid_backdrops(target, mode, origin=window)
        except Exception:
            pass

    window.bind("<Configure>", draw_bg, add="+")
    window.bind("<Map>", draw_bg, add="+")
    return draw_bg


def attach_scrollable_grid_background(scroll_frame):
    content_grid = tk.Canvas(scroll_frame, highlightthickness=0, bd=0)
    content_grid.place(x=0, y=0, relwidth=1, relheight=1)
    scroll_frame._sf_bg_canvas = content_grid
    last_state = {"w": 0, "h": 0, "mode": None}

    parent_canvas = getattr(scroll_frame, "_parent_canvas", None)
    parent_frame = getattr(scroll_frame, "_parent_frame", None)

    def redraw(event=None):
        try:
            if not scroll_frame.winfo_exists():
                return
            mode = ctk.get_appearance_mode().lower()
            bg_color, _ = GRID_COLORS["light" if mode == "light" else "dark"]
            if parent_canvas is not None and parent_canvas.winfo_exists():
                parent_canvas.configure(bg=bg_color)
            if parent_frame is not None and parent_frame.winfo_exists():
                parent_frame.configure(fg_color=bg_color)
            w = max(content_grid.winfo_width(), scroll_frame.winfo_width())
            h = max(content_grid.winfo_height(), scroll_frame.winfo_height())
            if parent_canvas is not None and parent_canvas.winfo_exists():
                w = max(w, parent_canvas.winfo_width())
                h = max(h, parent_canvas.winfo_height())
            if w > 1 and h > 1 and (w, h, mode) != (last_state["w"], last_state["h"], last_state["mode"]):
                last_state.update(w=w, h=h, mode=mode)
                draw_grid_on_canvas(content_grid, w, h, mode)
            stamp_grid_backdrops(scroll_frame, mode, origin=scroll_frame)
        except Exception:
            pass

    scroll_frame.bind("<Configure>", redraw, add="+")
    scroll_frame.bind("<Map>", redraw, add="+")
    content_grid.bind("<Configure>", redraw, add="+")
    if parent_canvas is not None:
        parent_canvas.bind("<Configure>", redraw, add="+")
    return redraw
