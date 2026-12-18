import difflib
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class Colors:
    BG_MAIN = "#1e1e1e"
    BG_PANEL = "#252526"
    BG_TOOLBAR = "#2d2d30"
    BG_INPUT = "#3c3c3c"
    FG_TEXT = "#d4d4d4"
    FG_MUTED = "#858585"
    BORDER = "#3e3e42"
    ACCENT = "#0e639c"
    ACCENT_HOVER = "#1177bb"
    BTN_BG = "#3a3d41"
    BTN_HOVER = "#45494e"

    # Git diff colors (VS Code / JetBrains Dark)
    DEL_LINE_BG = "#3c1e1e"
    DEL_WORD_BG = "#7a2b2b"
    DEL_GUTTER_FG = "#f14c4c"

    ADD_LINE_BG = "#1e3a24"
    ADD_WORD_BG = "#2e6b3a"
    ADD_GUTTER_FG = "#89d185"

    FILLER_BG = "#262629"
    FILLER_FG = "#404045"
    HIGHLIGHT_JUMP = "#4d4d1a"


class DiffToolApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Python Diff Tool - Dark Mode")
        self.root.geometry("1400x820")
        self.root.minsize(950, 550)
        self.root.configure(bg=Colors.BG_MAIN)

        self.mode = "edit"  # "edit" or "diff"
        self.raw_text_a = ""
        self.raw_text_b = ""
        self.file_path_a = None
        self.file_path_b = None

        self.diff_positions = []  # line indices (1-based) in diff view
        self.current_diff_idx = -1

        self.ignore_ws_var = tk.BooleanVar(value=False)
        self.from_a_var = tk.StringVar()
        self.to_a_var = tk.StringVar()
        self.from_b_var = tk.StringVar()
        self.to_b_var = tk.StringVar()

        self._setup_styles()
        self._build_ui()
        self._bind_shortcuts()

        # Sample text để test nhanh
        self._load_sample_hint()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Dark.Vertical.TScrollbar",
            gripcount=0,
            background="#424242",
            darkcolor=Colors.BG_MAIN,
            lightcolor=Colors.BG_MAIN,
            troughcolor=Colors.BG_MAIN,
            bordercolor=Colors.BG_MAIN,
            arrowcolor=Colors.FG_MUTED,
        )
        style.map(
            "Dark.Vertical.TScrollbar",
            background=[("active", "#5a5a5a"), ("!active", "#424242")],
        )

        style.configure(
            "Dark.Horizontal.TScrollbar",
            gripcount=0,
            background="#424242",
            darkcolor=Colors.BG_MAIN,
            lightcolor=Colors.BG_MAIN,
            troughcolor=Colors.BG_MAIN,
            bordercolor=Colors.BG_MAIN,
            arrowcolor=Colors.FG_MUTED,
        )
        style.map(
            "Dark.Horizontal.TScrollbar",
            background=[("active", "#5a5a5a"), ("!active", "#424242")],
        )

    def _make_btn(self, parent, text, command, accent=False, width=None):
        bg = Colors.ACCENT if accent else Colors.BTN_BG
        hover = Colors.ACCENT_HOVER if accent else Colors.BTN_HOVER
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg="#ffffff" if accent else Colors.FG_TEXT,
            activebackground=hover,
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold" if accent else "normal"),
            cursor="hand2",
            width=width,
        )
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        return btn

    def _make_entry(self, parent, textvariable, width=5):
        return tk.Entry(
            parent,
            textvariable=textvariable,
            width=width,
            bg=Colors.BG_INPUT,
            fg=Colors.FG_TEXT,
            insertbackground=Colors.FG_TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=Colors.BORDER,
            highlightcolor=Colors.ACCENT,
            font=("Consolas", 10),
            justify="center",
        )

    def _build_ui(self):
        # ===== TOP TOOLBAR =====
        toolbar = tk.Frame(self.root, bg=Colors.BG_TOOLBAR, pady=7, padx=10)
        toolbar.pack(fill="x", side="top")

        # Left controls (File A)
        left_ctrl = tk.Frame(toolbar, bg=Colors.BG_TOOLBAR)
        left_ctrl.pack(side="left")

        self._make_btn(left_ctrl, "Open File A", lambda: self.open_file("A")).pack(side="left", padx=(0, 4))
        self._make_btn(left_ctrl, "Clear A", lambda: self.clear_side("A")).pack(side="left", padx=(0, 10))

        tk.Label(left_ctrl, text="Lines A [", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left")
        self._make_entry(left_ctrl, self.from_a_var, width=5).pack(side="left", padx=2)
        tk.Label(left_ctrl, text=":", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left")
        self._make_entry(left_ctrl, self.to_a_var, width=5).pack(side="left", padx=2)
        tk.Label(left_ctrl, text="]", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(0, 4))
        self._make_btn(left_ctrl, "Use Sel", lambda: self.use_selection("A")).pack(side="left")

        # Center action controls
        center_ctrl = tk.Frame(toolbar, bg=Colors.BG_TOOLBAR)
        center_ctrl.pack(side="left", expand=True)

        self.btn_compare = self._make_btn(center_ctrl, "▶ Compare (F5)", self.compare_diff, accent=True)
        self.btn_compare.pack(side="left", padx=4)

        self.btn_edit = self._make_btn(center_ctrl, "✎ Edit Mode (Esc)", self.switch_to_edit)
        self.btn_edit.pack(side="left", padx=4)

        self._make_btn(center_ctrl, "⇄ Swap", self.swap_sides).pack(side="left", padx=4)
        self._make_btn(center_ctrl, "▲ Prev", lambda: self.jump_diff(-1)).pack(side="left", padx=(10, 2))
        self._make_btn(center_ctrl, "▼ Next", lambda: self.jump_diff(1)).pack(side="left", padx=2)

        chk = tk.Checkbutton(
            center_ctrl,
            text="Ignore Space",
            variable=self.ignore_ws_var,
            command=self._on_option_change,
            bg=Colors.BG_TOOLBAR,
            fg=Colors.FG_TEXT,
            selectcolor=Colors.BG_INPUT,
            activebackground=Colors.BG_TOOLBAR,
            activeforeground=Colors.FG_TEXT,
            font=("Segoe UI", 9),
            cursor="hand2",
        )
        chk.pack(side="left", padx=(8, 0))

        # Right controls (File B)
        right_ctrl = tk.Frame(toolbar, bg=Colors.BG_TOOLBAR)
        right_ctrl.pack(side="right")

        self._make_btn(right_ctrl, "Use Sel", lambda: self.use_selection("B")).pack(side="left", padx=(0, 4))
        tk.Label(right_ctrl, text="Lines B [", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left")
        self._make_entry(right_ctrl, self.from_b_var, width=5).pack(side="left", padx=2)
        tk.Label(right_ctrl, text=":", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left")
        self._make_entry(right_ctrl, self.to_b_var, width=5).pack(side="left", padx=2)
        tk.Label(right_ctrl, text="]", bg=Colors.BG_TOOLBAR, fg=Colors.FG_MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(0, 10))

        self._make_btn(right_ctrl, "Clear B", lambda: self.clear_side("B")).pack(side="left", padx=(0, 4))
        self._make_btn(right_ctrl, "Open File B", lambda: self.open_file("B")).pack(side="left")

        # ===== STATUS / SUMMARY BAR =====
        status_bar = tk.Frame(self.root, bg=Colors.BG_PANEL, pady=4, padx=10, highlightthickness=1, highlightbackground=Colors.BORDER)
        status_bar.pack(fill="x", side="top")

        self.label_status_a = tk.Label(
            status_bar, text="A: Untitled (Paste text or Open File)", bg=Colors.BG_PANEL, fg=Colors.FG_MUTED, font=("Segoe UI", 9)
        )
        self.label_status_a.pack(side="left")

        self.label_diff_summary = tk.Label(
            status_bar, text="Mode: EDIT", bg=Colors.BG_PANEL, fg="#4fc1ff", font=("Segoe UI", 9, "bold")
        )
        self.label_diff_summary.pack(side="left", expand=True)

        self.label_status_b = tk.Label(
            status_bar, text="B: Untitled (Paste text or Open File)", bg=Colors.BG_PANEL, fg=Colors.FG_MUTED, font=("Segoe UI", 9)
        )
        self.label_status_b.pack(side="right")

        # ===== MAIN EDITOR / DIFF AREA =====
        main_frame = tk.Frame(self.root, bg=Colors.BG_MAIN)
        main_frame.pack(fill="both", expand=True)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=0)
        main_frame.grid_columnconfigure(2, weight=1)
        main_frame.grid_columnconfigure(3, weight=0)

        # Left Pane
        self.left_pane, self.gutter_a, self.text_a, self.hscroll_a = self._create_text_pane(main_frame)
        self.left_pane.grid(row=0, column=0, sticky="nsew")

        # Divider
        divider = tk.Frame(main_frame, width=3, bg=Colors.BORDER)
        divider.grid(row=0, column=1, sticky="ns")

        # Right Pane
        self.right_pane, self.gutter_b, self.text_b, self.hscroll_b = self._create_text_pane(main_frame)
        self.right_pane.grid(row=0, column=2, sticky="nsew")

        # Shared Vertical Scrollbar
        self.vscroll = ttk.Scrollbar(main_frame, orient="vertical", command=self._on_vscroll, style="Dark.Vertical.TScrollbar")
        self.vscroll.grid(row=0, column=3, sticky="ns")

        # Sync scrolling
        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.configure(yscrollcommand=self._on_text_yscroll)
            w.bind("<MouseWheel>", self._on_mousewheel)
            w.bind("<Button-4>", self._on_mousewheel_linux)
            w.bind("<Button-5>", self._on_mousewheel_linux)

        # Update gutter line numbers in edit mode
        self.text_a.bind("<KeyRelease>", lambda e: self._update_edit_gutter("A"))
        self.text_b.bind("<KeyRelease>", lambda e: self._update_edit_gutter("B"))
        self.text_a.bind("<<Paste>>", lambda e: self.root.after(10, lambda: self._update_edit_gutter("A")))
        self.text_b.bind("<<Paste>>", lambda e: self.root.after(10, lambda: self._update_edit_gutter("B")))

        self._configure_tags()

    def _create_text_pane(self, parent):
        frame = tk.Frame(parent, bg=Colors.BG_MAIN)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)

        gutter = tk.Text(
            frame,
            width=8,
            bg=Colors.BG_MAIN,
            fg=Colors.FG_MUTED,
            font=("Consolas", 10),
            padx=4,
            pady=4,
            bd=0,
            highlightthickness=0,
            wrap="none",
            state="disabled",
            takefocus=0,
            cursor="arrow",
        )
        gutter.grid(row=0, column=0, sticky="ns")

        text = tk.Text(
            frame,
            bg=Colors.BG_MAIN,
            fg=Colors.FG_TEXT,
            insertbackground="#ffffff",
            selectbackground="#264f78",
            font=("Consolas", 10),
            padx=6,
            pady=4,
            bd=0,
            highlightthickness=0,
            wrap="none",
            undo=True,
        )
        text.grid(row=0, column=1, sticky="nsew")

        # Allow clicking to focus even when disabled in diff mode (for Ctrl+C copy)
        text.bind("<Button-1>", lambda e: text.focus_set())

        hscroll = ttk.Scrollbar(frame, orient="horizontal", command=text.xview, style="Dark.Horizontal.TScrollbar")
        hscroll.grid(row=1, column=0, columnspan=2, sticky="ew")
        text.configure(xscrollcommand=hscroll.set)

        return frame, gutter, text, hscroll

    def _configure_tags(self):
        for txt in (self.text_a, self.text_b):
            txt.tag_configure("del_line", background=Colors.DEL_LINE_BG)
            txt.tag_configure("del_word", background=Colors.DEL_WORD_BG, foreground="#ffffff")
            txt.tag_configure("add_line", background=Colors.ADD_LINE_BG)
            txt.tag_configure("add_word", background=Colors.ADD_WORD_BG, foreground="#ffffff")
            txt.tag_configure("filler", background=Colors.FILLER_BG, foreground=Colors.FILLER_FG)
            txt.tag_configure("jump_hl", background=Colors.HIGHLIGHT_JUMP)

        for gut in (self.gutter_a, self.gutter_b):
            gut.tag_configure("del_gut", background=Colors.DEL_LINE_BG, foreground=Colors.DEL_GUTTER_FG)
            gut.tag_configure("add_gut", background=Colors.ADD_LINE_BG, foreground=Colors.ADD_GUTTER_FG)
            gut.tag_configure("filler_gut", background=Colors.FILLER_BG, foreground=Colors.FILLER_FG)
            gut.tag_configure("jump_hl", background=Colors.HIGHLIGHT_JUMP)

    def _bind_shortcuts(self):
        self.root.bind("<F5>", lambda e: self.compare_diff())
        self.root.bind("<Escape>", lambda e: self.switch_to_edit())

    # ===== SCROLL SYNCHRONIZATION =====
    def _on_vscroll(self, *args):
        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.yview(*args)

    def _on_text_yscroll(self, first, last):
        self.vscroll.set(first, last)
        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.yview_moveto(first)

    def _on_mousewheel(self, event):
        delta = -1 * (event.delta // 120) if abs(event.delta) >= 120 else (-1 if event.delta > 0 else 1)
        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.yview_scroll(delta * 3, "units")
        return "break"

    def _on_mousewheel_linux(self, event):
        delta = -3 if event.num == 4 else 3
        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.yview_scroll(delta, "units")
        return "break"

    # ===== FILE & EDIT HELPERS =====
    def open_file(self, side):
        path = filedialog.askopenfilename(
            title=f"Select File {side}",
            filetypes=[("All Files", "*.*"), ("Text / Code", "*.txt *.py *.md *.c *.cpp *.h *.js *.ts *.json *.html *.css")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file:\n{e}")
            return

        if self.mode == "diff":
            self.switch_to_edit()

        if side == "A":
            self.file_path_a = path
            self.text_a.delete("1.0", "end")
            self.text_a.insert("1.0", content)
            self.from_a_var.set("")
            self.to_a_var.set("")
            self._update_edit_gutter("A")
        else:
            self.file_path_b = path
            self.text_b.delete("1.0", "end")
            self.text_b.insert("1.0", content)
            self.from_b_var.set("")
            self.to_b_var.set("")
            self._update_edit_gutter("B")

    def clear_side(self, side):
        if self.mode == "diff":
            self.switch_to_edit()
        if side == "A":
            self.file_path_a = None
            self.text_a.delete("1.0", "end")
            self.from_a_var.set("")
            self.to_a_var.set("")
            self._update_edit_gutter("A")
        else:
            self.file_path_b = None
            self.text_b.delete("1.0", "end")
            self.from_b_var.set("")
            self.to_b_var.set("")
            self._update_edit_gutter("B")

    def swap_sides(self):
        if self.mode == "diff":
            self.switch_to_edit()

        txt_a = self.text_a.get("1.0", "end-1c")
        txt_b = self.text_b.get("1.0", "end-1c")
        self.text_a.delete("1.0", "end")
        self.text_a.insert("1.0", txt_b)
        self.text_b.delete("1.0", "end")
        self.text_b.insert("1.0", txt_a)

        self.file_path_a, self.file_path_b = self.file_path_b, self.file_path_a
        fa, ta = self.from_a_var.get(), self.to_a_var.get()
        fb, tb = self.from_b_var.get(), self.to_b_var.get()
        self.from_a_var.set(fb)
        self.to_a_var.set(tb)
        self.from_b_var.set(fa)
        self.to_b_var.set(ta)

        self._update_edit_gutter("A")
        self._update_edit_gutter("B")

    def use_selection(self, side):
        if self.mode != "edit":
            messagebox.showinfo("Info", "Switch to Edit Mode (Esc) to select lines from the original text.")
            return
        txt = self.text_a if side == "A" else self.text_b
        try:
            start_idx = txt.index("sel.first")
            end_idx = txt.index("sel.last")
        except tk.TclError:
            messagebox.showinfo("No Selection", f"Please highlight some lines in side {side} first.")
            return

        start_line = int(start_idx.split(".")[0])
        end_line, end_col = map(int, end_idx.split("."))
        if end_col == 0 and end_line > start_line:
            end_line -= 1

        if side == "A":
            self.from_a_var.set(str(start_line))
            self.to_a_var.set(str(end_line))
        else:
            self.from_b_var.set(str(start_line))
            self.to_b_var.set(str(end_line))

    def _update_edit_gutter(self, side):
        if self.mode != "edit":
            return
        txt = self.text_a if side == "A" else self.text_b
        gut = self.gutter_a if side == "A" else self.gutter_b
        label = self.label_status_a if side == "A" else self.label_status_b
        fpath = self.file_path_a if side == "A" else self.file_path_b

        content = txt.get("1.0", "end-1c")
        num_lines = content.count("\n") + 1 if content else 1

        gut.configure(state="normal")
        gut.delete("1.0", "end")
        gut.insert("1.0", "\n".join(f"{i:>5}  " for i in range(1, num_lines + 1)))
        gut.configure(state="disabled")

        name = os.path.basename(fpath) if fpath else "Pasted Text"
        label.configure(text=f"{side}: {name} ({num_lines} lines)")

    def switch_to_edit(self):
        if self.mode == "edit":
            return
        self.mode = "edit"
        self.diff_positions.clear()
        self.current_diff_idx = -1

        self.text_a.configure(state="normal")
        self.text_b.configure(state="normal")
        self.text_a.delete("1.0", "end")
        self.text_a.insert("1.0", self.raw_text_a)
        self.text_b.delete("1.0", "end")
        self.text_b.insert("1.0", self.raw_text_b)

        self._update_edit_gutter("A")
        self._update_edit_gutter("B")
        self.label_diff_summary.configure(text="Mode: EDIT (Press F5 or Compare to diff)", fg="#4fc1ff")

    # ===== DIFF ENGINE =====
    def _parse_range(self, from_str, to_str, total_lines, side_name):
        f_str = from_str.strip()
        t_str = to_str.strip()
        try:
            start = int(f_str) if f_str else 1
            end = int(t_str) if t_str else total_lines
        except ValueError:
            raise ValueError(f"Line range for {side_name} must be valid integers.")

        if start < 1:
            start = 1
        if end > total_lines:
            end = total_lines
        if total_lines == 0:
            return 1, 0
        if start > end:
            raise ValueError(f"Invalid range for {side_name}: start ({start}) > end ({end}).")
        return start, end

    def _on_option_change(self):
        if self.mode == "diff":
            self.compare_diff()

    def compare_diff(self):
        if self.mode == "edit":
            self.raw_text_a = self.text_a.get("1.0", "end-1c")
            self.raw_text_b = self.text_b.get("1.0", "end-1c")

        lines_a_all = self.raw_text_a.splitlines()
        lines_b_all = self.raw_text_b.splitlines()

        try:
            start_a, end_a = self._parse_range(self.from_a_var.get(), self.to_a_var.get(), len(lines_a_all), "Side A")
            start_b, end_b = self._parse_range(self.from_b_var.get(), self.to_b_var.get(), len(lines_b_all), "Side B")
        except ValueError as err:
            messagebox.showwarning("Invalid Range", str(err))
            return

        sub_a = lines_a_all[start_a - 1 : end_a] if end_a >= start_a else []
        sub_b = lines_b_all[start_b - 1 : end_b] if end_b >= start_b else []

        if self.ignore_ws_var.get():
            cmp_a = [" ".join(line.split()) for line in sub_a]
            cmp_b = [" ".join(line.split()) for line in sub_b]
        else:
            cmp_a = sub_a
            cmp_b = sub_b

        matcher = difflib.SequenceMatcher(None, cmp_a, cmp_b, autojunk=False)
        opcodes = matcher.get_opcodes()

        self.mode = "diff"
        self.diff_positions.clear()
        self.current_diff_idx = -1

        for w in (self.text_a, self.text_b, self.gutter_a, self.gutter_b):
            w.configure(state="normal")
            w.delete("1.0", "end")

        added_cnt = 0
        deleted_cnt = 0
        changed_cnt = 0
        view_line = 1

        def append_row(gut_a_str, gut_a_tag, txt_a_str, txt_a_tag, inline_a,
                       gut_b_str, gut_b_tag, txt_b_str, txt_b_tag, inline_b):
            nonlocal view_line
            prefix = "" if view_line == 1 else "\n"

            # Gutter A
            pos_ga = self.gutter_a.index("end-1c")
            self.gutter_a.insert("end", prefix + gut_a_str)
            if gut_a_tag:
                line_start = f"{view_line}.0"
                line_end = f"{view_line}.end"
                self.gutter_a.tag_add(gut_a_tag, line_start, line_end)

            # Text A
            self.text_a.insert("end", prefix + txt_a_str)
            if txt_a_tag:
                self.text_a.tag_add(txt_a_tag, f"{view_line}.0", f"{view_line}.end + 1c")
            for s_col, e_col, tag in inline_a:
                self.text_a.tag_add(tag, f"{view_line}.{s_col}", f"{view_line}.{e_col}")

            # Gutter B
            self.gutter_b.insert("end", prefix + gut_b_str)
            if gut_b_tag:
                self.gutter_b.tag_add(gut_b_tag, f"{view_line}.0", f"{view_line}.end")

            # Text B
            self.text_b.insert("end", prefix + txt_b_str)
            if txt_b_tag:
                self.text_b.tag_add(txt_b_tag, f"{view_line}.0", f"{view_line}.end + 1c")
            for s_col, e_col, tag in inline_b:
                self.text_b.tag_add(tag, f"{view_line}.{s_col}", f"{view_line}.{e_col}")

            view_line += 1

        filler_text = "░" * 45

        for tag, i1, i2, j1, j2 in opcodes:
            if tag == "equal":
                for k in range(i2 - i1):
                    la = sub_a[i1 + k]
                    lb = sub_b[j1 + k]
                    no_a = start_a + i1 + k
                    no_b = start_b + j1 + k
                    append_row(
                        f"{no_a:>5}  ", None, la, None, [],
                        f"{no_b:>5}  ", None, lb, None, [],
                    )
            else:
                self.diff_positions.append(view_line)
                if tag == "delete":
                    for k in range(i1, i2):
                        deleted_cnt += 1
                        no_a = start_a + k
                        append_row(
                            f"{no_a:>5} -", "del_gut", sub_a[k], "del_line", [],
                            "       ", "filler_gut", filler_text, "filler", [],
                        )
                elif tag == "insert":
                    for k in range(j1, j2):
                        added_cnt += 1
                        no_b = start_b + k
                        append_row(
                            "       ", "filler_gut", filler_text, "filler", [],
                            f"{no_b:>5} +", "add_gut", sub_b[k], "add_line", [],
                        )
                elif tag == "replace":
                    len_a = i2 - i1
                    len_b = j2 - j1
                    max_len = max(len_a, len_b)
                    for k in range(max_len):
                        if k < len_a and k < len_b:
                            changed_cnt += 1
                            la = sub_a[i1 + k]
                            lb = sub_b[j1 + k]
                            no_a = start_a + i1 + k
                            no_b = start_b + j1 + k

                            # Inline diff inside the paired lines
                            inline_a, inline_b = self._compute_inline_diff(la, lb)
                            append_row(
                                f"{no_a:>5} -", "del_gut", la, "del_line", inline_a,
                                f"{no_b:>5} +", "add_gut", lb, "add_line", inline_b,
                            )
                        elif k < len_a:
                            deleted_cnt += 1
                            no_a = start_a + i1 + k
                            append_row(
                                f"{no_a:>5} -", "del_gut", sub_a[i1 + k], "del_line", [],
                                "       ", "filler_gut", filler_text, "filler", [],
                            )
                        else:
                            added_cnt += 1
                            no_b = start_b + j1 + k
                            append_row(
                                "       ", "filler_gut", filler_text, "filler", [],
                                f"{no_b:>5} +", "add_gut", sub_b[j1 + k], "add_line", [],
                            )

        for w in (self.text_a, self.text_b, self.gutter_a, self.gutter_b):
            w.configure(state="disabled")

        # Update status labels
        name_a = os.path.basename(self.file_path_a) if self.file_path_a else "Text A"
        name_b = os.path.basename(self.file_path_b) if self.file_path_b else "Text B"
        self.label_status_a.configure(text=f"A: {name_a} [Lines {start_a}:{end_a}]")
        self.label_status_b.configure(text=f"B: {name_b} [Lines {start_b}:{end_b}]")

        total_blocks = len(self.diff_positions)
        if total_blocks == 0:
            self.label_diff_summary.configure(text="✓ No differences found (Identical)", fg=Colors.ADD_GUTTER_FG)
        else:
            self.label_diff_summary.configure(
                text=f"Diffs: {total_blocks} blocks | +{added_cnt} added  -{deleted_cnt} removed  ~{changed_cnt} modified",
                fg="#cca700",
            )

    def _compute_inline_diff(self, line_a: str, line_b: str):
        sm = difflib.SequenceMatcher(None, line_a, line_b, autojunk=False)
        inline_a = []
        inline_b = []
        for tag, a1, a2, b1, b2 in sm.get_opcodes():
            if tag in ("replace", "delete") and a2 > a1:
                inline_a.append((a1, a2, "del_word"))
            if tag in ("replace", "insert") and b2 > b1:
                inline_b.append((b1, b2, "add_word"))
        return inline_a, inline_b

    def jump_diff(self, direction: int):
        if self.mode != "diff" or not self.diff_positions:
            return
        if self.current_diff_idx == -1:
            self.current_diff_idx = 0 if direction > 0 else len(self.diff_positions) - 1
        else:
            self.current_diff_idx = (self.current_diff_idx + direction) % len(self.diff_positions)

        target_line = self.diff_positions[self.current_diff_idx]
        total_lines = int(self.text_a.index("end-1c").split(".")[0])
        frac = max(0.0, (target_line - 4) / max(1, total_lines))

        for w in (self.gutter_a, self.text_a, self.gutter_b, self.text_b):
            w.yview_moveto(frac)
            w.tag_remove("jump_hl", "1.0", "end")
            w.tag_add("jump_hl", f"{target_line}.0", f"{target_line}.end")

    def _load_sample_hint(self):
        return


if __name__ == "__main__":
    root = tk.Tk()
    app = DiffToolApp(root)
    root.mainloop()