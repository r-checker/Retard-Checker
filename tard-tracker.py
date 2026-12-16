import tkinter as tk
from tkinter import ttk

ITEMS = [
    ("REDDIT USER", 60),
    ("WOMAN", 25),
    ("TRANNY", 95),
    ("RETARD", 5),
    ("SEPTUM PEIRCING", 35),
    ("HAIR DYED", 25),
    ("LOVES DIVERSITY", 30),
    ("RACE TRAITOR", 5),
    ("APPLE USER", 25),
    ("URBAN DWELLER", 20),
    ("GAY", 30),
    ("N", 25),
    ("BROWN INVADER", 25),
    ("BUG CHASER", 15),
    ("MUNCHAUSEN", 15),
    ("PROMPT ENGINEER", 15),
]

MAX_SCORE = sum(weight for _, weight in ITEMS)

RAINBOW_COLORS = [
    "#ff3b6b",  # red
    "#ff8c3b",  # orange
    "#ffd426",  # yellow
    "#34d399",  # green
    "#38bdf8",  # blue
    "#c084fc",  # purple
]

THEME = {
    "bg": "#0f1117",
    "surface": "#171a24",
    "surface_alt": "#1e2230",
    "surface_hover": "#24293a",
    "surface_active": "#27233d",
    "border": "#2a3042",
    "accent": "#7c5cff",
    "accent_hover": "#8e73ff",
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "danger": "#ff4d6d",
    "success": "#22c55e",
    "warn": "#f59e0b",
    "info": "#60a5fa",
}


class DetectorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("RETARD DETECTOR // v2.1")
        self.root.geometry("820x620")
        self.root.minsize(680, 480)
        self.root.configure(bg=THEME["bg"])

        self.vars: dict[str, tk.BooleanVar] = {}
        self.weights: dict[str, int] = dict(ITEMS)
        self._row_widgets: dict[str, tuple[tk.Frame, tk.Label, tk.Label]] = {}
        self._can_scroll = False

        self.blink_visible = True
        self.is_blinking = False
        self.blink_text = ""
        self._copy_reset_id: str | None = None

        self._configure_styles()
        self._build_ui()

        self.recalculate()
        self._blink_loop()
        self.root.after(50, self._update_scrollbar_visibility)

    def _configure_styles(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Slim.Vertical.TScrollbar",
            gripcount=0,
            width=8,
            background="#363e57",
            darkcolor="#363e57",
            lightcolor="#363e57",
            troughcolor=THEME["surface"],
            bordercolor=THEME["surface"],
            arrowcolor=THEME["surface"],
            relief="flat",
        )
        style.map(
            "Slim.Vertical.TScrollbar",
            background=[
                ("active", THEME["accent_hover"]),
                ("pressed", THEME["accent"]),
            ],
        )

    def _build_ui(self) -> None:
        # Top header bar
        header = tk.Frame(self.root, bg=THEME["bg"], padx=20, pady=14)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="RETARD DETECTOR",
            font=("Segoe UI", 16, "bold"),
            bg=THEME["bg"],
            fg=THEME["text"],
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text="LIVE DIAGNOSTIC CONSOLE",
            font=("Consolas", 9, "bold"),
            bg=THEME["surface_alt"],
            fg=THEME["accent_hover"],
            padx=10,
            pady=4,
        ).pack(side=tk.LEFT, padx=(12, 0))

        self.reset_btn = tk.Button(
            header,
            text="Clear All",
            command=self.clear_all,
            font=("Segoe UI", 9, "bold"),
            bg=THEME["surface"],
            fg=THEME["muted"],
            activebackground=THEME["surface_hover"],
            activeforeground=THEME["text"],
            relief="flat",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
        )
        self.reset_btn.pack(side=tk.RIGHT)

        # Main split container
        main = tk.Frame(self.root, bg=THEME["bg"], padx=20, pady=4)
        main.pack(fill=tk.BOTH, expand=True)

        # Left card: auto-hiding scrollable criteria list
        left_card = tk.Frame(
            main,
            bg=THEME["surface"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
        )
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14), pady=(0, 16))

        left_top = tk.Frame(left_card, bg=THEME["surface"], padx=16, pady=12)
        left_top.pack(fill=tk.X)

        tk.Label(
            left_top,
            text="TRAIT CHECKLIST",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["surface"],
            fg=THEME["muted"],
        ).pack(side=tk.LEFT)

        self.selected_count_label = tk.Label(
            left_top,
            text="0 selected",
            font=("Consolas", 9),
            bg=THEME["surface"],
            fg=THEME["muted"],
        )
        self.selected_count_label.pack(side=tk.RIGHT)

        tk.Frame(left_card, bg=THEME["border"], height=1).pack(fill=tk.X)

        canvas_wrap = tk.Frame(left_card, bg=THEME["surface"])
        canvas_wrap.pack(fill=tk.BOTH, expand=True, padx=(12, 6), pady=10)

        self.canvas = tk.Canvas(
            canvas_wrap,
            bg=THEME["surface"],
            highlightthickness=0,
            bd=0,
        )
        self.scrollbar = ttk.Scrollbar(
            canvas_wrap,
            orient=tk.VERTICAL,
            command=self.canvas.yview,
            style="Slim.Vertical.TScrollbar",
        )
        self.scrollable_frame = tk.Frame(self.canvas, bg=THEME["surface"])

        self.scrollable_frame.bind(
            "<Configure>",
            self._on_content_configure,
        )
        self._canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw",
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

        for label, _ in ITEMS:
            self._create_item_row(label)

        # Right card: score readout & actions
        right_card = tk.Frame(
            main,
            bg=THEME["surface"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            width=300,
        )
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, pady=(0, 16))
        right_card.pack_propagate(False)

        right_inner = tk.Frame(right_card, bg=THEME["surface"], padx=20, pady=18)
        right_inner.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            right_inner,
            text="SCORE ANALYSIS",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["surface"],
            fg=THEME["muted"],
        ).pack(anchor="w")

        self.status_above_label = tk.Label(
            right_inner,
            text="",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
            wraplength=255,
            justify="center",
        )
        self.status_above_label.pack(pady=(16, 2))

        self.score_label = tk.Label(
            right_inner,
            text="0",
            font=("Segoe UI", 42, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        )
        self.score_label.pack(pady=(0, 2))

        tk.Label(
            right_inner,
            text=f"POINTS  /  {MAX_SCORE} MAX",
            font=("Consolas", 8),
            bg=THEME["surface"],
            fg=THEME["muted"],
        ).pack(pady=(0, 12))

        # Progress bar canvas
        self.meter_canvas = tk.Canvas(
            right_inner,
            height=10,
            bg=THEME["surface_alt"],
            highlightthickness=1,
            highlightbackground=THEME["border"],
            bd=0,
        )
        self.meter_canvas.pack(fill=tk.X, pady=(0, 14))
        self.meter_canvas.bind("<Configure>", lambda _: self._draw_meter())

        self.status_below_label = tk.Label(
            right_inner,
            text="",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
            wraplength=255,
            justify="center",
        )
        self.status_below_label.pack(pady=(2, 12))

        # Container for per-letter rainbow rendering of "GAY RETARD"
        self.nomination_frame = tk.Frame(right_inner, bg=THEME["surface"])
        self.nomination_frame.pack(pady=(4, 12))
        self._nomination_char_labels: list[tk.Label] = []

        self.copy_button = tk.Button(
            right_inner,
            text="Copy for Discord",
            command=self.copy_for_discord,
            font=("Segoe UI", 10, "bold"),
            bg=THEME["accent"],
            fg="#ffffff",
            activebackground=THEME["accent_hover"],
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            pady=10,
            cursor="hand2",
        )
        self.copy_button.pack(side=tk.BOTTOM, fill=tk.X)

    def _create_item_row(self, label: str) -> None:
        var = tk.BooleanVar(value=False)
        var.trace_add("write", lambda *_: self._on_var_change(label))
        self.vars[label] = var

        row = tk.Frame(
            self.scrollable_frame,
            bg=THEME["surface_alt"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=12,
            pady=8,
            cursor="hand2",
        )
        row.pack(fill=tk.X, pady=3)

        box_lbl = tk.Label(
            row,
            text="☐",
            font=("Segoe UI Symbol", 12, "bold"),
            bg=THEME["surface_alt"],
            fg=THEME["muted"],
            width=2,
            cursor="hand2",
        )
        box_lbl.pack(side=tk.LEFT)

        text_lbl = tk.Label(
            row,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=THEME["surface_alt"],
            fg=THEME["text"],
            anchor="w",
            cursor="hand2",
        )
        text_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 4))

        self._row_widgets[label] = (row, box_lbl, text_lbl)

        for widget in (row, box_lbl, text_lbl):
            widget.bind("<Button-1>", lambda _, name=label: self._toggle_item(name))
            widget.bind("<Enter>", lambda _, name=label: self._on_hover(name, True))
            widget.bind("<Leave>", lambda _, name=label: self._on_hover(name, False))

    def _toggle_item(self, name: str) -> None:
        current = self.vars[name].get()
        self.vars[name].set(not current)

    def _on_hover(self, name: str, entering: bool) -> None:
        if self.vars[name].get():
            return
        bg = THEME["surface_hover"] if entering else THEME["surface_alt"]
        row, box_lbl, text_lbl = self._row_widgets[name]
        for w in (row, box_lbl, text_lbl):
            w.config(bg=bg)

    def _sync_row_visual(self, name: str) -> None:
        checked = self.vars[name].get()
        row, box_lbl, text_lbl = self._row_widgets[name]
        bg = THEME["surface_active"] if checked else THEME["surface_alt"]
        border = THEME["accent"] if checked else THEME["border"]

        row.config(bg=bg, highlightbackground=border)
        box_lbl.config(
            text="☑" if checked else "☐",
            bg=bg,
            fg=THEME["accent_hover"] if checked else THEME["muted"],
        )
        text_lbl.config(
            bg=bg,
            fg="#ffffff" if checked else THEME["text"],
        )

    def _on_var_change(self, name: str) -> None:
        self._sync_row_visual(name)
        self.recalculate()

    def clear_all(self) -> None:
        for var in self.vars.values():
            var.set(False)

    def _on_content_configure(self, _: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self._update_scrollbar_visibility()

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfig(self._canvas_window, width=event.width)
        self._update_scrollbar_visibility()

    def _update_scrollbar_visibility(self) -> None:
        self.root.update_idletasks()
        content_h = self.scrollable_frame.winfo_reqheight()
        canvas_h = self.canvas.winfo_height()
        needs_scroll = content_h > canvas_h + 1

        if needs_scroll and not self._can_scroll:
            self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(6, 0))
            self._can_scroll = True
        elif not needs_scroll:
            if self._can_scroll:
                self.scrollbar.pack_forget()
                self._can_scroll = False
            self.canvas.yview_moveto(0.0)

    def _on_mousewheel(self, event: tk.Event) -> None:
        if not self._can_scroll:
            return
        if getattr(event, "num", None) == 4:
            self.canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _draw_meter(self, total: int | None = None) -> None:
        if total is None:
            total, _, _, _ = self._evaluate_score()
        self.meter_canvas.delete("all")
        w = self.meter_canvas.winfo_width()
        h = self.meter_canvas.winfo_height()
        if w <= 2 or h <= 2:
            return

        ratio = min(max(total / MAX_SCORE, 0.0), 1.0)
        fill_w = int(w * ratio)

        if total >= 95:
            color = THEME["danger"]
        elif total >= 80:
            color = THEME["success"]
        elif total >= 50:
            color = THEME["warn"]
        elif total >= 41:
            color = THEME["info"]
        else:
            color = THEME["accent"]

        if fill_w > 0:
            self.meter_canvas.create_rectangle(0, 0, fill_w, h, fill=color, outline="")

    def _set_rainbow_nomination(self, text: str | None) -> None:
        for lbl in self._nomination_char_labels:
            lbl.destroy()
        self._nomination_char_labels.clear()

        if not text:
            return

        color_idx = 0
        for ch in text:
            if ch == " ":
                lbl = tk.Label(
                    self.nomination_frame,
                    text=" ",
                    font=("Segoe UI", 11, "bold"),
                    bg=THEME["surface"],
                )
            else:
                color = RAINBOW_COLORS[color_idx % len(RAINBOW_COLORS)]
                color_idx += 1
                lbl = tk.Label(
                    self.nomination_frame,
                    text=ch,
                    font=("Segoe UI", 11, "bold"),
                    bg=THEME["surface"],
                    fg=color,
                )
            lbl.pack(side=tk.LEFT)
            self._nomination_char_labels.append(lbl)

    def _evaluate_score(self) -> tuple[int, str, str | None, list[str]]:
        checked_names = [name for name, var in self.vars.items() if var.get()]
        total = sum(self.weights[name] for name in checked_names)

        # Change >= to > below if you only want BEYOND RETARDED strictly above 95
        if total >= 95:
            status = "BEYOND RETARDED"
        elif total >= 80:
            status = "RETARD CONFIRMED"
        elif total >= 50:
            status = "SLIGHTLY RETARDED"
        elif total >= 41:
            status = "POTENTIAL RETARD DETECTED"
        else:
            status = "NEED ADDITIONAL INFORMATION"

        has_nomination = self.vars["APPLE USER"].get() or self.vars["GAY"].get()
        nomination = "GAY RETARD" if has_nomination else None

        return total, status, nomination, checked_names

    def format_discord_summary(self) -> str:
        total, status, nomination, checked_names = self._evaluate_score()

        lines = [
            f"**Score:** `{total}`",
            f"**Status:** **{status}**",
        ]
        if nomination:
            lines.append(f"**Tag:** 🏳️‍🌈 **{nomination}** 🏳️‍🌈")

        if checked_names:
            lines.append(f"**Matches:** {', '.join(checked_names)}")
        else:
            lines.append("**Matches:** None")

        return "\n".join(lines)

    def copy_for_discord(self) -> None:
        summary = self.format_discord_summary()
        self.root.clipboard_clear()
        self.root.clipboard_append(summary)
        self.root.update()

        self.copy_button.config(text="Copied!", bg=THEME["success"])
        if self._copy_reset_id is not None:
            self.root.after_cancel(self._copy_reset_id)
        self._copy_reset_id = self.root.after(1500, self._reset_copy_button)

    def _reset_copy_button(self) -> None:
        self._copy_reset_id = None
        self.copy_button.config(text="Copy for Discord", bg=THEME["accent"])

    def recalculate(self) -> None:
        total, status, nomination, checked_names = self._evaluate_score()
        self.score_label.config(text=str(total), fg=THEME["text"])
        self.selected_count_label.config(
            text=f"{len(checked_names)} selected",
            fg=THEME["accent_hover"] if checked_names else THEME["muted"],
        )

        self.is_blinking = False
        self.blink_text = ""
        self.blink_visible = True
        self.status_above_label.config(text="", fg=THEME["text"])
        self.status_below_label.config(text="", fg=THEME["muted"])

        if total >= 95:
            self.is_blinking = True
            self.blink_text = status
            self.status_above_label.config(text=status, fg=THEME["danger"])
            self.score_label.config(fg=THEME["danger"])
        elif total >= 80:
            self.status_above_label.config(text=status, fg=THEME["success"])
            self.score_label.config(fg=THEME["success"])
        elif total >= 50:
            self.status_below_label.config(text=status, fg=THEME["warn"])
        elif total >= 41:
            self.status_below_label.config(text=status, fg=THEME["info"])
        else:
            self.status_below_label.config(text=status, fg=THEME["muted"])

        self._draw_meter(total)
        self._set_rainbow_nomination(nomination)

    def _blink_loop(self) -> None:
        if self.is_blinking:
            self.blink_visible = not self.blink_visible
            self.status_above_label.config(
                text=self.blink_text if self.blink_visible else ""
            )
        else:
            self.blink_visible = True
        self.root.after(450, self._blink_loop)


if __name__ == "__main__":
    app_root = tk.Tk()
    DetectorApp(app_root)
    app_root.mainloop()
