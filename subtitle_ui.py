import tkinter as tk
from tkinter import font as tkfont
import queue

STATUS_COLORS = {
    "listening":   "#555555",
    "processing":  "#44aaff",
    "error":       "#ff4444",
}

STATUS_LABELS = {
    "listening":   "● Listening...",
    "processing":  "◌ Translating...",
    "error":       "✕ Error",
}

BG = "#0a0a0a"
TEXT_COLOR = "#ffffff"
FONT_FAMILY = "Arial"
FONT_SIZE = 17
WINDOW_W = 980
WINDOW_H = 140


class SubtitleOverlay:
    def __init__(self, subtitle_queue: queue.Queue):
        self.subtitle_queue = subtitle_queue
        self._status = "listening"
        self._drag_x = 0
        self._drag_y = 0

        self.root = tk.Tk()
        self._build_window()

    # ------------------------------------------------------------------ setup

    def _build_window(self):
        root = self.root
        root.title("Voice Translator")
        root.overrideredirect(True)          # no title bar
        root.attributes("-topmost", True)    # always on top
        root.attributes("-alpha", 0.90)
        root.configure(bg=BG)

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        x = (screen_w - WINDOW_W) // 2
        y = screen_h - WINDOW_H - 60
        root.geometry(f"{WINDOW_W}x{WINDOW_H}+{x}+{y}")

        # ── top bar: status + hints ──────────────────────────────────────────
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=6, pady=(4, 0))

        self._status_var = tk.StringVar(value=STATUS_LABELS["listening"])
        tk.Label(
            top, textvariable=self._status_var,
            font=(FONT_FAMILY, 9), fg=STATUS_COLORS["listening"], bg=BG, anchor="w",
        ).pack(side="left")

        tk.Label(
            top, text="drag to move  |  right-click to close  |  ESC to quit",
            font=(FONT_FAMILY, 8), fg="#333333", bg=BG, anchor="e",
        ).pack(side="right")

        # ── subtitle text ────────────────────────────────────────────────────
        sub_font = tkfont.Font(family=FONT_FAMILY, size=FONT_SIZE, weight="bold")
        self._text_var = tk.StringVar(value="")
        self._sub_label = tk.Label(
            root,
            textvariable=self._text_var,
            font=sub_font,
            fg=TEXT_COLOR,
            bg=BG,
            wraplength=WINDOW_W - 20,
            justify="center",
            padx=10,
            pady=4,
        )
        self._sub_label.pack(expand=True, fill="both")

        # ── bindings ─────────────────────────────────────────────────────────
        for w in [root, top, self._sub_label]:
            w.bind("<Button-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)
            w.bind("<Button-3>", self._right_click)

        root.bind("<Escape>", lambda _e: root.destroy())

        self._poll()

    # ----------------------------------------------------------------- events

    def _drag_start(self, event):
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def _drag_move(self, event):
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def _right_click(self, event):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label="Close translator", command=self.root.destroy)
        m.tk_popup(event.x_root, event.y_root)

    # ----------------------------------------------------------------- update

    def set_status(self, key: str):
        """Called from background threads via root.after."""
        self._status = key
        self.root.after(0, self._apply_status)

    def _apply_status(self):
        label = STATUS_LABELS.get(self._status, "")
        color = STATUS_COLORS.get(self._status, "#555555")
        self._status_var.set(label)
        # update the status label color directly
        for w in self.root.pack_slaves():
            if isinstance(w, tk.Frame):
                for child in w.pack_slaves():
                    if isinstance(child, tk.Label) and child.cget("anchor") == "w":
                        child.config(fg=color)

    def _poll(self):
        """Check the queue every 150 ms and update subtitle text."""
        try:
            while True:
                text = self.subtitle_queue.get_nowait()
                self._text_var.set(text)
        except queue.Empty:
            pass
        self.root.after(150, self._poll)

    # ------------------------------------------------------------------- run

    def run(self):
        self.root.mainloop()
