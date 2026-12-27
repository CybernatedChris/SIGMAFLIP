import os
import platform
import customtkinter as ctk

IS_WAYLAND = (bool(os.environ.get("WAYLAND_DISPLAY"))
              or os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland")

if platform.system() == "Windows":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

from sf.app import SIGMAFLIP, purge_orphaned_export_dirs


def make_root():
    try:
        from tkinterdnd2 import TkinterDnD

        class Root(ctk.CTk, TkinterDnD.DnDWrapper):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.TkdndVersion = TkinterDnD._require(self)

        return Root()
    except Exception as e:
        print(f"[SIGMAFLIP] Drag and drop unavailable: {e}")
        if IS_WAYLAND:
            print("[SIGMAFLIP] Wayland: a native drag cannot reach this X11 window; "
                  "load files from the Open dialog instead.")
        return ctk.CTk()


def main():
    from multiprocessing import freeze_support
    freeze_support()
    purge_orphaned_export_dirs()
    root = make_root()
    app = SIGMAFLIP(root)
    root.mainloop()

if __name__ == '__main__':
    main()
