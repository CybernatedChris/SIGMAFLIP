import os
import sys
import customtkinter as ctk
import tkinter as tk
from sf.config import GRID_COLORS, _make_grid_photo

_INTERACTIVE = (ctk.CTkButton, ctk.CTkEntry, ctk.CTkSwitch, ctk.CTkSlider,
                ctk.CTkOptionMenu, ctk.CTkSegmentedButton, ctk.CTkCheckBox)
_CONTAINER = (ctk.CTkFrame, tk.Frame, tk.Canvas)

_GRAY_SELECTED = ("#64748B", "#94A3B8")
_GRAY_SELECTED_HOVER = ("#475569", "#CBD5E1")
_GRAY_SELECTED_TEXT = ("#FFFFFF", "#0F172A")
_GRAY_SELECTED_OFF = ("#CBD5E1", "#475569")
_GRAY_SELECTED_OFF_TEXT = ("#64748B", "#CBD5E1")
_GRAY_IDLE = ("#E2E8F0", "#2B2B2B")
_GRAY_IDLE_HOVER = ("#CBD5E1", "#3F3F46")
_GRAY_IDLE_TEXT = ("#1E293B", "#E2E8F0")
_GRAY_IDLE_OFF = ("#F1F5F9", "#242424")
_GRAY_IDLE_OFF_TEXT = ("#94A3B8", "#6B7280")
_GRAY_BORDER = ("#94A3B8", "#475569")


def _bind_button_state_style(button, enabled_fg, enabled_hover, enabled_text,
                             disabled_fg, disabled_hover, disabled_text):
    original = button.configure

    def apply(enabled):
        original(
            fg_color=enabled_fg if enabled else disabled_fg,
            hover_color=enabled_hover if enabled else disabled_hover,
            text_color=enabled_text if enabled else disabled_text,
            text_color_disabled=disabled_text,
        )

    def configure(*args, **kwargs):
        state = kwargs.get("state")
        result = original(*args, **kwargs)
        if state is not None:
            apply(state != "disabled")
        return result

    button.configure = configure
    apply(True)
    return button


def set_interactive_state(widget, enabled, skip=()):
    for child in widget.winfo_children():
        if any(child is s for s in skip):
            continue
        if isinstance(child, _INTERACTIVE):
            try:
                child.configure(state="normal" if enabled else "disabled")
            except Exception:
                pass
        elif isinstance(child, _CONTAINER):
            set_interactive_state(child, enabled, skip)


def show_advanced_dialog(parent, fonts, main_color, sub_color, highlight_color, settings, on_change_callback, set_icon_fn, get_export_structure=None, get_console_type=None, theme_bg=None, get_exporting=None, get_export_mode=None):
    adv = ctk.CTkToplevel(parent)
    adv.withdraw()
    adv.title("Advanced Settings")
    adv.geometry("400x650")
    adv.resizable(False, False)
    adv.transient(parent)

    adv._sf_flat = True

    theme_bg = theme_bg or ("#f3f4f6", "#151515")
    adv.configure(fg_color=theme_bg)

    set_icon_fn(adv, delay=True)

    adv.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - 400) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - 650) // 2
    adv.geometry(f"+{x}+{y}")
    adv.deiconify()

    init_mode = ctk.get_appearance_mode().lower()
    init_bg = GRID_COLORS["light" if init_mode == "light" else "dark"][0]

    container = tk.Frame(adv, bg=init_bg, bd=0, highlightthickness=0)
    container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

    scroll_canvas = tk.Canvas(container, bg=init_bg, highlightthickness=0, bd=0, yscrollincrement=10)
    grid_state = {"w": 0, "h": 0, "mode": None, "item": None, "total_h": 650}
    cards = []

    def _on_scrollbar(*args):
        if args and args[0] == "moveto":
            try:
                frac = float(args[1])
            except (TypeError, ValueError):
                return
            total_h = max(10, int(grid_state["total_h"]))
            view_h = max(1, scroll_canvas.winfo_height())
            max_y = max(0, total_h - view_h)
            snapped_y = int(round((frac * total_h) / 10.0) * 10)
            snapped_y = max(0, min(snapped_y, (max_y // 10) * 10))
            scroll_canvas.yview_moveto(snapped_y / float(total_h))
            return
        scroll_canvas.yview(*args)

    scrollbar = ctk.CTkScrollbar(container, orientation="vertical", command=_on_scrollbar, bg_color=theme_bg)
    scroll_canvas.configure(yscrollcommand=scrollbar.set)
    scroll_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def redraw_grid(event=None):
        try:
            if not scroll_canvas.winfo_exists():
                return
            mode = ctk.get_appearance_mode().lower()
            bg_color, line_color = GRID_COLORS["light" if mode == "light" else "dark"]
            scroll_canvas.configure(bg=bg_color)
            container.configure(bg=bg_color)
            w = scroll_canvas.winfo_width()
            h = max(scroll_canvas.winfo_height(), int(grid_state["total_h"]))
            if w > 1 and h > 1 and (w, h, mode) != (grid_state["w"], grid_state["h"], grid_state["mode"]):
                grid_state.update(w=w, h=h, mode=mode)
                photo = _make_grid_photo(w, h, bg_color, line_color)
                scroll_canvas._sf_grid_photo = photo
                if grid_state["item"] is None:
                    grid_state["item"] = scroll_canvas.create_image(
                        0, 0, anchor="nw", image=photo, tags="sf_fixed_grid"
                    )
                else:
                    scroll_canvas.itemconfigure(grid_state["item"], image=photo)
                    scroll_canvas.coords(grid_state["item"], 0, 0)
                scroll_canvas.tag_lower("sf_fixed_grid")
        except Exception:
            pass

    adv._adv_grid_redraw = redraw_grid
    frame = scroll_canvas

    card_bg = ("#ffffff", "#1e1e1e")
    card_border = ("#e5e7eb", "#2a2a2a")
    PADX = 16

    def _layout_cards(event=None):
        try:
            if not scroll_canvas.winfo_exists():
                return
            w = scroll_canvas.winfo_width()
            if w <= 1:
                return
            card_w = max(100, w - 2 * PADX)
            y = 14
            for card, win_id in cards:
                scroll_canvas.itemconfigure(win_id, width=card_w)
                scroll_canvas.coords(win_id, PADX, y)
                y += card.winfo_reqheight() + 28
            raw_h = max(y - 14, scroll_canvas.winfo_height())
            total_h = ((raw_h + 9) // 10) * 10
            grid_state["total_h"] = total_h
            scroll_canvas.configure(scrollregion=(0, 0, w, total_h))
            redraw_grid()
        except Exception:
            pass

    def _on_canvas_configure(event=None):
        _layout_cards(event)

    scroll_canvas.bind("<Configure>", _on_canvas_configure, add="+")

    def _on_mousewheel(event):
        if scroll_canvas.yview() == (0.0, 1.0):
            return
        if sys.platform.startswith("win"):
            steps = -2 if event.delta > 0 else 2
            scroll_canvas.yview_scroll(steps, "units")
        elif sys.platform == "darwin":
            steps = -1 if event.delta > 0 else 1
            scroll_canvas.yview_scroll(steps, "units")
        else:
            scroll_canvas.yview_scroll(-2 if event.num == 4 else 2, "units")

    adv.bind("<MouseWheel>", _on_mousewheel, add="+")
    adv.bind("<Button-4>", _on_mousewheel, add="+")
    adv.bind("<Button-5>", _on_mousewheel, add="+")

    def make_card(master):
        card = ctk.CTkFrame(master, fg_color=card_bg, bg_color=theme_bg, corner_radius=8,
                            border_width=1, border_color=card_border)
        card._sf_flat = True
        win_id = scroll_canvas.create_window(PADX, 14, anchor="nw", window=card)
        cards.append((card, win_id))
        card.bind("<Configure>", _layout_cards, add="+")
        return card

    card_rendering = make_card(frame)

    ctk.CTkLabel(
        card_rendering,
        text="Rendering Options",
        font=fonts['medium_bold'],
        text_color=main_color
    ).pack(pady=(12, 8))

    jpg_quality_frame = ctk.CTkFrame(card_rendering, fg_color="transparent")
    jpg_quality_frame.pack(fill="x", padx=PADX, pady=(0, 4))

    ctk.CTkLabel(
        jpg_quality_frame,
        text="JPG Quality (1-100):",
        font=fonts['small'],
        text_color=main_color
    ).pack(side="left")

    def _clamp_jpg(v):
        try:
            return max(1, min(100, int(v)))
        except (TypeError, ValueError):
            return 95

    jpg_quality_var = tk.StringVar(value=str(_clamp_jpg(settings.get("jpg_quality", 95))))

    def _jpg_input_ok(proposed):
        return proposed == "" or (proposed.isdigit() and len(proposed) <= 3)

    def on_jpg_quality_change(event=None):
        val = jpg_quality_var.get().strip()
        if val.isdigit():
            q = _clamp_jpg(val)
            jpg_quality_var.set(str(q))
            settings["jpg_quality"] = q
            on_change_callback()
        else:
            jpg_quality_var.set(str(_clamp_jpg(settings.get("jpg_quality", 95))))
        if event and event.keysym == "Return":
            frame.focus_set()

    jpg_quality_entry = ctk.CTkEntry(
        jpg_quality_frame,
        textvariable=jpg_quality_var,
        width=50,
        font=fonts['small'],
        fg_color=("#e2e8f0", "#2b2b2b"),
        text_color=main_color,
        border_color=highlight_color,
        validate="key",
        validatecommand=(adv.register(_jpg_input_ok), "%P")
    )
    jpg_quality_entry.pack(side="right")
    jpg_quality_entry.bind("<Return>", on_jpg_quality_change)
    jpg_quality_entry.bind("<FocusOut>", on_jpg_quality_change)

    bw_var = tk.BooleanVar(value=settings.get("black_and_white", False))
    highlight_sep_var = tk.BooleanVar(value=settings.get("highlight_layer_separation", False))
    swap_layers_var = tk.BooleanVar(value=settings.get("swap_layers", False))

    def _sync_layer_controls_state(exporting=False):
        bw_on = bw_var.get()
        sep_on = bw_on and highlight_sep_var.get()
        bw_state = "disabled" if exporting else ("normal" if bw_on else "disabled")
        sep_state = "disabled" if exporting else ("normal" if sep_on else "disabled")
        for btn in getattr(dither_frame, "_dither_buttons", ()):
            btn.configure(state=bw_state)
        for widget in (invert_switch, highlight_sep_switch):
            widget.configure(state=bw_state)
        for widget in (layer1_seg, layer2_seg, swap_layers_switch):
            widget.configure(state=sep_state)
        refresh = getattr(dither_frame, "_refresh_dither", None)
        if refresh is not None:
            refresh()

    def toggle_bw():
        val = bw_var.get()
        settings["black_and_white"] = val
        if not val:
            if invert_var.get():
                invert_var.set(False)
                settings["invert_bw"] = False
            if highlight_sep_var.get():
                highlight_sep_var.set(False)
                settings["highlight_layer_separation"] = False
        _sync_layer_controls_state(exporting=bool(get_exporting and get_exporting()))
        on_change_callback()

    bw_switch = ctk.CTkSwitch(
        card_rendering,
        text="Dither Mode",
        font=fonts['small'],
        text_color=main_color,
        variable=bw_var,
        command=toggle_bw,
        progress_color=highlight_color
    )
    bw_switch.pack(anchor="w", padx=PADX, pady=6)

    invert_var = tk.BooleanVar(value=settings.get("invert_bw", False))
    def toggle_invert():
        settings["invert_bw"] = invert_var.get()
        on_change_callback()

    invert_switch = ctk.CTkSwitch(
        card_rendering,
        text="Invert Display Colors",
        font=fonts['small'],
        text_color=main_color,
        variable=invert_var,
        command=toggle_invert,
        progress_color=highlight_color
    )
    if not bw_var.get():
        invert_switch.configure(state="disabled")
    invert_switch.pack(anchor="w", padx=PADX, pady=6)

    def toggle_highlight_sep():
        settings["highlight_layer_separation"] = highlight_sep_var.get()
        _sync_layer_controls_state(exporting=bool(get_exporting and get_exporting()))
        on_change_callback()

    highlight_sep_switch = ctk.CTkSwitch(
        card_rendering,
        text="Highlight Layer Separation",
        font=fonts['small'],
        text_color=main_color,
        variable=highlight_sep_var,
        command=toggle_highlight_sep,
        progress_color=highlight_color
    )
    if not bw_var.get():
        highlight_sep_switch.configure(state="disabled")
    highlight_sep_switch.pack(anchor="w", padx=PADX, pady=6)

    layer_color_map = {"Black": "black", "Red": "red", "Blue": "blue"}
    rev_layer_color_map = {v: k for k, v in layer_color_map.items()}

    def _make_choice_seg(master, values, command, initial):
        seg = ctk.CTkSegmentedButton(
            master,
            values=values,
            font=fonts['tiny'],
            height=32,
            selected_color=_GRAY_SELECTED,
            selected_hover_color=_GRAY_SELECTED_HOVER,
            unselected_color=_GRAY_IDLE,
            unselected_hover_color=_GRAY_IDLE_HOVER,
            fg_color=_GRAY_BORDER,
            text_color=_GRAY_IDLE_TEXT,
            border_width=2
        )
        original_configure = seg.configure
        original_set = seg.set

        def paint(value):
            enabled = getattr(seg, "_state", "normal") != "disabled"
            for val, btn in seg._buttons_dict.items():
                chosen = val == value
                if enabled:
                    bg = _GRAY_SELECTED if chosen else _GRAY_IDLE
                    hover = _GRAY_SELECTED_HOVER if chosen else _GRAY_IDLE_HOVER
                    fg = _GRAY_SELECTED_TEXT if chosen else _GRAY_IDLE_TEXT
                    disabled_fg = _GRAY_SELECTED_OFF_TEXT if chosen else _GRAY_IDLE_OFF_TEXT
                else:
                    bg = _GRAY_SELECTED_OFF if chosen else _GRAY_IDLE_OFF
                    hover = bg
                    fg = _GRAY_SELECTED_OFF_TEXT if chosen else _GRAY_IDLE_OFF_TEXT
                    disabled_fg = fg
                try:
                    btn.configure(fg_color=bg, hover_color=hover,
                                  text_color=fg, text_color_disabled=disabled_fg)
                except Exception:
                    pass

        def configure(*args, **kwargs):
            result = original_configure(*args, **kwargs)
            paint(seg.get())
            return result

        def set_value(value, *args, **kwargs):
            result = original_set(value, *args, **kwargs)
            paint(seg.get())
            return result

        def on_change(val):
            paint(val)
            command(val)

        seg.configure = configure
        seg.set = set_value
        seg.configure(command=on_change)
        seg.set(initial)
        return seg

    def _make_layer_picker(setting_key, title, default_color):
        def _pick(val):
            settings[setting_key] = layer_color_map.get(val, default_color)
            on_change_callback()

        ctk.CTkLabel(
            card_rendering,
            text=title,
            font=fonts['tiny'],
            text_color=sub_color,
            fg_color="transparent"
        ).pack(anchor="w", padx=PADX, pady=(6, 2))
        seg = _make_choice_seg(
            card_rendering,
            list(layer_color_map.keys()),
            _pick,
            rev_layer_color_map.get(settings.get(setting_key, default_color), rev_layer_color_map[default_color])
        )
        seg.pack(fill="x", padx=PADX, pady=(0, 4))
        return seg

    layer1_seg = _make_layer_picker("layer1_color", "Layer 1 Color", "black")
    layer2_seg = _make_layer_picker("layer2_color", "Layer 2 Color", "red")

    def toggle_swap_layers():
        settings["swap_layers"] = swap_layers_var.get()
        on_change_callback()

    swap_layers_switch = ctk.CTkSwitch(
        card_rendering,
        text="Switch Layers",
        font=fonts['small'],
        text_color=main_color,
        variable=swap_layers_var,
        command=toggle_swap_layers,
        progress_color=highlight_color
    )
    swap_layers_switch.pack(anchor="w", padx=PADX, pady=(4, 2))

    ctk.CTkLabel(
        card_rendering,
        text="Dark pixels go to Layer 1 and highlights/mid-tones to Layer 2. This is a general visual idea of what importing into different layers would look like.",
        font=fonts['tiny'],
        text_color=sub_color,
        fg_color="transparent",
        wraplength=310,
        justify="left",
        anchor="w"
    ).pack(fill="x", padx=PADX, pady=(2, 6))

    dither_frame = ctk.CTkFrame(card_rendering, fg_color="transparent")
    dither_frame.pack(fill="x", padx=PADX, pady=(8, 4))

    _sync_layer_controls_state(exporting=bool(get_exporting and get_exporting()))

    ctk.CTkLabel(
        dither_frame,
        text="Dither Mode:",
        font=fonts['small'],
        text_color=sub_color,
        fg_color="transparent"
    ).pack(anchor="w", pady=(0, 4))

    dither_modes = [
        "None",
        "Floyd-Steinberg",
        "Bayer 2x2",
        "Bayer 3x3",
        "Bayer 4x4",
        "Bayer 8x8",
        "Blue Noise 64x64",
        "Flipnote Memory Saver",
        "Atkinson",
        "Jarvis-Judice-Ninke",
        "Sierra 3-Row",
        "Sierra Lite",
        "Stevenson-Arce",
        "Dot Diffusion",
        "Riemersma",
        "Halftone",
        "Woodcut"
    ]

    dither_current = tk.StringVar(value=settings.get("dither_mode", "None"))
    dither_buttons = []

    def refresh_dither_buttons():
        current = dither_current.get()
        for name, btn in dither_buttons:
            chosen = name == current
            enabled = str(btn.cget("state")) != "disabled"
            if enabled:
                bg = _GRAY_SELECTED if chosen else _GRAY_IDLE
                hover = _GRAY_SELECTED_HOVER if chosen else _GRAY_IDLE_HOVER
                fg = _GRAY_SELECTED_TEXT if chosen else _GRAY_IDLE_TEXT
                off = _GRAY_SELECTED_OFF_TEXT if chosen else _GRAY_IDLE_OFF_TEXT
            else:
                bg = _GRAY_SELECTED_OFF if chosen else _GRAY_IDLE_OFF
                hover = bg
                fg = _GRAY_SELECTED_OFF_TEXT if chosen else _GRAY_IDLE_OFF_TEXT
                off = fg
            try:
                btn.configure(fg_color=bg, hover_color=hover,
                              text_color=fg, text_color_disabled=off)
            except Exception:
                pass

    def pick_dither(val):
        if dither_current.get() == val:
            return
        dither_current.set(val)
        settings["dither_mode"] = val
        refresh_dither_buttons()
        on_change_callback()

    dither_grid = ctk.CTkFrame(dither_frame, fg_color="transparent")
    dither_grid.pack(fill="x")
    dither_grid.grid_columnconfigure(0, weight=1, uniform="dither")
    dither_grid.grid_columnconfigure(1, weight=1, uniform="dither")

    for i, mode in enumerate(dither_modes):
        mode_btn = ctk.CTkButton(
            dither_grid,
            text=mode,
            font=fonts['tiny'],
            height=24,
            fg_color=_GRAY_IDLE,
            hover_color=_GRAY_IDLE_HOVER,
            text_color=_GRAY_IDLE_TEXT,
            command=lambda m=mode: pick_dither(m)
        )
        mode_btn.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=1)
        dither_buttons.append((mode, mode_btn))

    dither_frame._dither_buttons = [btn for _mode, btn in dither_buttons]
    dither_frame._refresh_dither = refresh_dither_buttons
    refresh_dither_buttons()
    _sync_layer_controls_state(exporting=bool(get_exporting and get_exporting()))

    brightness_frame = ctk.CTkFrame(card_rendering, fg_color="transparent")
    brightness_frame.pack(fill="x", padx=PADX, pady=(12, 4))

    brightness_label_var = tk.StringVar(value=f"Brightness: {settings.get('brightness', 1.0):.2f}x")
    ctk.CTkLabel(
        brightness_frame,
        textvariable=brightness_label_var,
        font=fonts['small'],
        text_color=sub_color,
        fg_color="transparent"
    ).pack(anchor="w")

    def on_brightness_change(val):
        brightness_val = float(val)
        settings["brightness"] = brightness_val
        brightness_label_var.set(f"Brightness: {brightness_val:.2f}x")
        on_change_callback()

    brightness_slider = ctk.CTkSlider(
        brightness_frame,
        from_=0.2,
        to=2.0,
        number_of_steps=18,
        button_color=main_color,
        button_hover_color=highlight_color,
        progress_color=main_color,
        command=on_brightness_change
    )
    brightness_slider.set(settings.get("brightness", 1.0))
    brightness_slider.pack(fill="x", pady=(5, 0))

    contrast_frame = ctk.CTkFrame(card_rendering, fg_color="transparent")
    contrast_frame.pack(fill="x", padx=PADX, pady=(8, 14))

    contrast_label_var = tk.StringVar(value=f"Contrast: {settings.get('contrast', 1.0):.2f}x")
    ctk.CTkLabel(
        contrast_frame,
        textvariable=contrast_label_var,
        font=fonts['small'],
        text_color=sub_color,
        fg_color="transparent"
    ).pack(anchor="w")

    def on_contrast_change(val):
        contrast_val = float(val)
        settings["contrast"] = contrast_val
        contrast_label_var.set(f"Contrast: {contrast_val:.2f}x")
        on_change_callback()

    contrast_slider = ctk.CTkSlider(
        contrast_frame,
        from_=0.1,
        to=3.0,
        number_of_steps=29,
        button_color=main_color,
        button_hover_color=highlight_color,
        progress_color=main_color,
        command=on_contrast_change
    )
    contrast_slider.set(settings.get("contrast", 1.0))
    contrast_slider.pack(fill="x", pady=(5, 0))

    card_watermark = make_card(frame)

    ctk.CTkLabel(
        card_watermark,
        text="Watermark",
        font=fonts['medium_bold'],
        text_color=main_color
    ).pack(pady=(12, 8))

    wm_enable_var = tk.BooleanVar(value=settings.get("watermark_enabled", False))
    def toggle_wm():
        settings["watermark_enabled"] = wm_enable_var.get()
        on_change_callback()

    ctk.CTkSwitch(
        card_watermark,
        text="Enable Watermark Overlay",
        font=fonts['small'],
        text_color=main_color,
        variable=wm_enable_var,
        command=toggle_wm,
        progress_color=highlight_color
    ).pack(anchor="w", padx=PADX, pady=4)

    wm_path_var = tk.StringVar(value=os.path.basename(settings.get("watermark_path", "")) or "Default watermark")
    ctk.CTkLabel(
        card_watermark,
        textvariable=wm_path_var,
        font=fonts['tiny'],
        text_color=sub_color,
        fg_color="transparent",
        wraplength=300
    ).pack(anchor="w", padx=PADX, pady=(2, 4))

    wm_btn_row = ctk.CTkFrame(card_watermark, fg_color="transparent")
    wm_btn_row.pack(fill="x", padx=PADX, pady=(6, 2))

    def browse_watermark():
        from tkinter import filedialog
        chosen = filedialog.askopenfilename(
            title="Select Watermark Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.webp")]
        )
        if chosen:
            settings["watermark_path"] = chosen
            settings["watermark_enabled"] = True
            wm_enable_var.set(True)
            wm_path_var.set(os.path.basename(chosen))
            on_change_callback()

    def reset_watermark_file():
        settings["watermark_path"] = ""
        wm_path_var.set("Default watermark")
        on_change_callback()

    _bind_button_state_style(
        ctk.CTkButton(
            wm_btn_row,
            text="Browse...",
            font=fonts['tiny'],
            fg_color=_GRAY_SELECTED,
            hover_color=_GRAY_SELECTED_HOVER,
            text_color=_GRAY_SELECTED_TEXT,
            command=browse_watermark
        ),
        _GRAY_SELECTED, _GRAY_SELECTED_HOVER, _GRAY_SELECTED_TEXT,
        _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF_TEXT
    ).pack(side="left", expand=True, fill="x", padx=(0, 4))
    _bind_button_state_style(
        ctk.CTkButton(
            wm_btn_row,
            text="Reset",
            font=fonts['tiny'],
            fg_color=_GRAY_SELECTED,
            hover_color=_GRAY_SELECTED_HOVER,
            text_color=_GRAY_SELECTED_TEXT,
            command=reset_watermark_file
        ),
        _GRAY_SELECTED, _GRAY_SELECTED_HOVER, _GRAY_SELECTED_TEXT,
        _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF_TEXT
    ).pack(side="left", expand=True, fill="x", padx=(4, 0))

    pos_map = {"Top Left": "topleft", "Top Right": "topright",
               "Bottom Left": "bottomleft", "Bottom Right": "bottomright"}
    rev_pos_map = {v: k for k, v in pos_map.items()}

    def on_pos_select(val):
        settings["watermark_position"] = pos_map.get(val, "bottomright")
        on_change_callback()

    pos_seg = _make_choice_seg(
        card_watermark,
        list(pos_map.keys()),
        on_pos_select,
        rev_pos_map.get(settings.get("watermark_position", "bottomright"), "Bottom Right")
    )
    pos_seg.pack(fill="x", padx=PADX, pady=10)

    scale_label_var = tk.StringVar(value=f"Scale: {settings.get('watermark_scale', 50)}% width")
    ctk.CTkLabel(
        card_watermark,
        textvariable=scale_label_var,
        font=fonts['tiny'],
        text_color=sub_color,
        fg_color="transparent"
    ).pack(anchor="w", padx=PADX)

    def on_scale_change(val):
        v = int(float(val))
        settings["watermark_scale"] = v
        scale_label_var.set(f"Scale: {v}% width")
        on_change_callback()

    scale_slider = ctk.CTkSlider(
        card_watermark,
        from_=20,
        to=80,
        number_of_steps=60,
        button_color=main_color,
        button_hover_color=highlight_color,
        progress_color=main_color,
        command=on_scale_change
    )
    scale_slider.set(settings.get("watermark_scale", 50))
    scale_slider.pack(fill="x", padx=PADX, pady=(4, 14))

    card_export = make_card(frame)

    ctk.CTkLabel(
        card_export,
        text="Export Options",
        font=fonts['medium_bold'],
        text_color=main_color
    ).pack(pady=(12, 8))

    capacity_frame = ctk.CTkFrame(card_export, fg_color="transparent")
    capacity_frame.pack(fill="x", padx=PADX, pady=(4, 6))

    capacity_label = ctk.CTkLabel(
        capacity_frame,
        text="Photos per DCIM folder:",
        font=fonts['small'],
        text_color=sub_color,
        fg_color="transparent"
    )
    capacity_label.pack(anchor="center")

    capacity_var = tk.StringVar(value=str(max(1, settings.get("album_capacity", 100))))
    def on_capacity_change(*_):
        try:
            val = max(1, int(capacity_var.get()))
        except ValueError:
            val = 100
        capacity_var.set(str(val))
        settings["album_capacity"] = val
        on_change_callback()

    capacity_entry = ctk.CTkEntry(
        capacity_frame,
        textvariable=capacity_var,
        width=120,
        justify="center",
        font=fonts['small'],
        fg_color=("#ffffff", "#2b2b2b"),
        text_color=main_color,
        border_color=main_color
    )
    capacity_entry.pack(anchor="center", pady=(5, 0))
    capacity_entry.bind("<FocusOut>", on_capacity_change)
    capacity_entry.bind("<Return>", on_capacity_change)

    if get_export_structure is not None:
        last_struct_state = {"disabled": None}
        def poll_structure():
            if adv.winfo_exists():
                exporting = bool(get_exporting and get_exporting())
                disabled = exporting or get_export_structure() == "parts"
                if last_struct_state["disabled"] != disabled:
                    last_struct_state["disabled"] = disabled
                    if disabled:
                        capacity_entry.configure(state="disabled")
                        capacity_label.configure(text_color=("#9ca3af", "#6b7280"))
                    else:
                        capacity_entry.configure(state="normal")
                        capacity_label.configure(text_color=sub_color)
                adv.after(500, poll_structure)
        adv.after(500, poll_structure)

    pit_title_label = ctk.CTkLabel(
        card_export,
        text="Pit File",
        font=fonts['medium_bold'],
        text_color=main_color,
        fg_color="transparent"
    )
    pit_title_label.pack(pady=(12, 6))

    pit_dir_var = tk.StringVar(value=settings.get("pit_dir", ""))
    pit_status_var = tk.StringVar(value="")
    pit_auto_var = tk.BooleanVar(value=settings.get("pit_auto_delete", True))

    pit_dir_label = ctk.CTkLabel(
        card_export,
        textvariable=pit_dir_var,
        font=fonts['tiny'],
        text_color=sub_color,
        fg_color="transparent",
        wraplength=300
    )
    pit_dir_label.pack(pady=(0, 6))

    def browse_pit_dir():
        from tkinter import filedialog
        chosen = filedialog.askdirectory(title="Select SD Card Root (or folder containing pit.bin)")
        if chosen:
            pit_dir_var.set(chosen)
            settings["pit_dir"] = chosen
            pit_status_var.set("")

    browse_btn = _bind_button_state_style(
        ctk.CTkButton(
            card_export,
            text="Browse Root...",
            font=fonts['small'],
            fg_color=_GRAY_SELECTED,
            hover_color=_GRAY_SELECTED_HOVER,
            text_color=_GRAY_SELECTED_TEXT,
            command=browse_pit_dir
        ),
        _GRAY_SELECTED, _GRAY_SELECTED_HOVER, _GRAY_SELECTED_TEXT,
        _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF, _GRAY_SELECTED_OFF_TEXT
    )
    browse_btn.pack(pady=(0, 4))

    def delete_pit():
        from tkinter import messagebox
        base = pit_dir_var.get().strip()
        if not base:
            pit_status_var.set("Choose a directory first.")
            return
        pit = os.path.join(base, "private", "ds", "app", "484E494A", "pit.bin")
        if not os.path.isfile(pit):
            pit_status_var.set(f"No pit.bin found at:\n{pit}")
            return
        if not pit_auto_var.get():
            if not messagebox.askyesno("Delete pit.bin", f"Delete stale album cache?\n\n{pit}"):
                return
        try:
            os.unlink(pit)
            pit_status_var.set("Deleted stale album cache.")
        except Exception as e:
            pit_status_var.set(f"Could not delete: {e}")

    delete_btn = ctk.CTkButton(
        card_export,
        text="Delete Pit File",
        font=fonts['small'],
        fg_color=("#dc2626", "#b91c1c"),
        hover_color=highlight_color,
        text_color="#ffffff",
        command=delete_pit
    )
    delete_btn.pack(pady=(0, 4))

    def toggle_pit_auto():
        settings["pit_auto_delete"] = pit_auto_var.get()
        on_change_callback()

    pit_auto_switch = ctk.CTkSwitch(
        card_export,
        text="Auto delete without confirming",
        font=fonts['small'],
        text_color=main_color,
        variable=pit_auto_var,
        command=toggle_pit_auto,
        progress_color=highlight_color
    )
    pit_auto_switch.pack(anchor="w", padx=PADX, pady=(2, 4))

    ctk.CTkLabel(
        card_export,
        textvariable=pit_status_var,
        font=fonts['tiny'],
        text_color=sub_color,
        fg_color="transparent",
        wraplength=300
    ).pack(pady=(2, 14))

    if get_console_type is not None:
        last_console_state = {"state": None, "is_3ds": None}
        def poll_console():
            if adv.winfo_exists():
                exporting = bool(get_exporting and get_exporting())
                is_3ds = get_console_type() == "3ds"
                pit_state = "disabled" if (exporting or is_3ds) else "normal"

                if (last_console_state["state"] != pit_state or
                        last_console_state["is_3ds"] != is_3ds):
                    last_console_state["state"] = pit_state
                    last_console_state["is_3ds"] = is_3ds
                    pit_title_label.configure(text_color=("#dc2626", "#ef4444") if is_3ds else main_color)
                    browse_btn.configure(state=pit_state)
                    delete_btn.configure(state=pit_state)
                adv.after(500, poll_console)
        adv.after(500, poll_console)

    if get_exporting is not None:
        def apply_state(exporting, still_mode):
            gated = (invert_switch, highlight_sep_switch,
                     layer1_seg, layer2_seg, swap_layers_switch)
            gated += tuple(getattr(dither_frame, "_dither_buttons", ()))
            _sync_layer_controls_state(exporting=exporting)
            set_interactive_state(
                frame, not exporting,
                skip=gated + (capacity_entry, browse_btn, delete_btn, pit_auto_switch, card_watermark))
            set_interactive_state(card_watermark, not (exporting or still_mode))
        last = {"exporting": None, "still": None}
        def poll_state():
            if not adv.winfo_exists():
                return
            exporting = bool(get_exporting())
            still_mode = bool(get_export_mode and get_export_mode() == "Still Images")
            if last["exporting"] != exporting or last["still"] != still_mode:
                last["exporting"] = exporting
                last["still"] = still_mode
                apply_state(exporting, still_mode)
            adv.after(300, poll_state)
        poll_state()

    adv.deiconify()
    adv.lift()
    adv.update_idletasks()
    adv.update()

    def _ensure_visible():
        try:
            if adv.winfo_exists() and adv.state() == "withdrawn":
                adv.deiconify()
                adv.lift()
        except Exception:
            pass

    adv.after(80, _ensure_visible)
    return adv