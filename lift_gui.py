"""
Aplikasi GUI Desktop Simulasi Lift Berbasis DFA (Tkinter)
Tidak memerlukan instalasi library eksternal (bawaan standar Python).

Jalankan dengan:
    python lift_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
from lift_dfa import create_elevator_dfa, DFA


class LiftTkinterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simulasi LIFT - Deterministic Finite Automata (DFA)")
        self.root.geometry("980x680")
        self.root.minsize(900, 600)
        self.root.configure(bg="#0f172a")

        self.dfa = create_elevator_dfa()
        self.is_animating = False

        # Posisi Y kabin di Canvas
        # Lantai 3: Y = 60, Lantai 2: Y = 210, Lantai 1: Y = 360
        self.floor_y = {
            3: 60,
            2: 210,
            1: 360
        }

        self.setup_ui()
        self.update_visual_state(initial=True)

    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#1e293b", pady=10)
        header.pack(fill=tk.X)

        title = tk.Label(
            header,
            text="SIMULASI LIFT BERBASIS DETERMINISTIC FINITE AUTOMATA (DFA)",
            font=("Segoe UI", 14, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        )
        title.pack()

        subtitle = tk.Label(
            header,
            text="Model Formal: M = (Q, Σ, δ, q0, F)  |  Teori Bahasa dan Otomata",
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#1e293b"
        )
        subtitle.pack()

        # Main Body (3 Columns)
        main_frame = tk.Frame(self.root, bg="#0f172a", padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. SHAFT LIFT (Canvas Kiri)
        shaft_frame = tk.LabelFrame(
            main_frame, text=" Gedung & Kabin Lift ",
            font=("Segoe UI", 10, "bold"), fg="#f8fafc", bg="#1e293b",
            padx=10, pady=10
        )
        shaft_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))

        self.canvas = tk.Canvas(shaft_frame, width=240, height=480, bg="#090d16", highlightthickness=1, highlightbackground="#334155")
        self.canvas.pack()

        # Gambar struktur gedung di canvas
        self.draw_building_structure()

        # 2. CONTROL PANEL (Kolom Tengah)
        ctrl_frame = tk.LabelFrame(
            main_frame, text=" Panel Kontrol (Alfabet Σ) ",
            font=("Segoe UI", 10, "bold"), fg="#f8fafc", bg="#1e293b",
            padx=12, pady=10
        )
        ctrl_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))

        btn_grid = tk.Frame(ctrl_frame, bg="#1e293b")
        btn_grid.pack(pady=5)

        self.btn_f3 = tk.Button(btn_grid, text="▲ Lantai 3", font=("Segoe UI", 10, "bold"), bg="#1e3a8a", fg="white", activebackground="#2563eb", width=12, height=2, command=lambda: self.on_symbol_press('GO_3'))
        self.btn_f3.grid(row=0, column=0, pady=4, padx=4)

        self.btn_f2 = tk.Button(btn_grid, text="◆ Lantai 2", font=("Segoe UI", 10, "bold"), bg="#1e3a8a", fg="white", activebackground="#2563eb", width=12, height=2, command=lambda: self.on_symbol_press('GO_2'))
        self.btn_f2.grid(row=1, column=0, pady=4, padx=4)

        self.btn_f1 = tk.Button(btn_grid, text="▼ Lantai 1", font=("Segoe UI", 10, "bold"), bg="#1e3a8a", fg="white", activebackground="#2563eb", width=12, height=2, command=lambda: self.on_symbol_press('GO_1'))
        self.btn_f1.grid(row=2, column=0, pady=4, padx=4)

        self.btn_open = tk.Button(btn_grid, text="⯈|⯇ Buka", font=("Segoe UI", 10, "bold"), bg="#065f46", fg="white", activebackground="#059669", width=12, height=2, command=lambda: self.on_symbol_press('OPEN'))
        self.btn_open.grid(row=3, column=0, pady=4, padx=4)

        self.btn_close = tk.Button(btn_grid, text="⯇|⯈ Tutup", font=("Segoe UI", 10, "bold"), bg="#065f46", fg="white", activebackground="#059669", width=12, height=2, command=lambda: self.on_symbol_press('CLOSE'))
        self.btn_close.grid(row=4, column=0, pady=4, padx=4)

        self.btn_reset = tk.Button(btn_grid, text="↺ Reset q0", font=("Segoe UI", 10, "bold"), bg="#881337", fg="white", activebackground="#be123c", width=12, height=2, command=self.reset_system)
        self.btn_reset.grid(row=5, column=0, pady=8, padx=4)

        # Batch presets
        preset_box = tk.LabelFrame(ctrl_frame, text="Skenario Pengujian", font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#1e293b", padx=6, pady=6)
        preset_box.pack(fill=tk.X, pady=10)

        tk.Button(preset_box, text="▶ Normal: 1 ➔ 2 ➔ 3", font=("Segoe UI", 8), bg="#334155", fg="white", command=lambda: self.run_sequence(['OPEN', 'CLOSE', 'GO_2', 'OPEN', 'CLOSE', 'GO_3'])).pack(fill=tk.X, pady=2)
        tk.Button(preset_box, text="⚠ Safety: Buka ➔ Jalan", font=("Segoe UI", 8), bg="#334155", fg="white", command=lambda: self.run_sequence(['OPEN', 'GO_2'])).pack(fill=tk.X, pady=2)
        tk.Button(preset_box, text="▶ Langsung: 1 ➔ 3 ➔ 1", font=("Segoe UI", 8), bg="#334155", fg="white", command=lambda: self.run_sequence(['GO_3', 'OPEN', 'CLOSE', 'GO_1'])).pack(fill=tk.X, pady=2)

        # 3. DFA STATUS, TABLE & LOGS (Kolom Kanan)
        info_frame = tk.LabelFrame(
            main_frame, text=" Status Teori DFA & Trace Eksekusi ",
            font=("Segoe UI", 10, "bold"), fg="#f8fafc", bg="#1e293b",
            padx=12, pady=10
        )
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Status Banner
        status_box = tk.Frame(info_frame, bg="#0f172a", padx=10, pady=8)
        status_box.pack(fill=tk.X, pady=(0, 10))

        self.lbl_state = tk.Label(status_box, text="Current State: L1_CLOSED", font=("Segoe UI", 11, "bold"), fg="#38bdf8", bg="#0f172a")
        self.lbl_state.pack(anchor=tk.W)

        self.lbl_accept = tk.Label(status_box, text="Status: ACCEPT STATE (F) - Stabil", font=("Segoe UI", 9, "bold"), fg="#34d399", bg="#0f172a")
        self.lbl_accept.pack(anchor=tk.W)

        # State Matrix
        states_grid = tk.Frame(info_frame, bg="#1e293b")
        states_grid.pack(fill=tk.X, pady=5)

        self.state_widgets = {}
        for idx, s in enumerate(['L1_CLOSED', 'L2_CLOSED', 'L3_CLOSED', 'L1_OPEN', 'L2_OPEN', 'L3_OPEN']):
            r = 0 if idx < 3 else 1
            c = idx % 3
            lbl = tk.Label(
                states_grid, text=s, font=("Segoe UI", 8, "bold"),
                bg="#090d16", fg="#64748b", relief=tk.SOLID, bd=1, padx=6, pady=4
            )
            lbl.grid(row=r, column=c, padx=3, pady=3, sticky="ew")
            self.state_widgets[s] = lbl
            states_grid.grid_columnconfigure(c, weight=1)

        # Log Box
        tk.Label(info_frame, text="Riwayat Transisi δ(q, a) ➔ q':", font=("Segoe UI", 9, "bold"), fg="#cbd5e1", bg="#1e293b").pack(anchor=tk.W, pady=(10, 2))
        
        self.log_text = tk.Text(info_frame, bg="#090d16", fg="#a5f3fc", font=("Consolas", 8), height=14, relief=tk.SOLID, bd=1)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.insert(tk.END, "[INITIAL] Lift dimulai pada q0 = L1_CLOSED\n")

    def draw_building_structure(self):
        # Garis pembatas lantai
        for f in [3, 2, 1]:
            y = self.floor_y[f]
            self.canvas.create_line(10, y + 90, 230, y + 90, fill="#334155", dash=(4, 4))
            self.canvas.create_text(30, y + 45, text=f"Lt {f}", fill="#64748b", font=("Segoe UI", 12, "bold"))

        # Gambar kabin lift (kotak luar)
        self.cabin_id = self.canvas.create_rectangle(65, 360, 220, 445, fill="#1e293b", outline="#38bdf8", width=2)
        self.door_l = self.canvas.create_rectangle(70, 365, 142, 440, fill="#475569", outline="#334155")
        self.door_r = self.canvas.create_rectangle(142, 365, 215, 440, fill="#475569", outline="#334155")
        self.cabin_text = self.canvas.create_text(142, 400, text="👤", fill="#e2e8f0", font=("Segoe UI", 14))

    def on_symbol_press(self, symbol: str):
        if self.is_animating:
            return

        prev_state = self.dfa.current_state
        prev_floor = int(prev_state[1])
        _, _, next_state = self.dfa.transition(symbol)
        next_floor = int(next_state[1])

        # Logging
        extra = ""
        if prev_state == next_state and symbol.startswith('GO_') and "OPEN" in prev_state:
            extra = " ⚠️ [SAFETY] Pergerakan dicegah: Pintu terbuka!"

        log_line = f"δ({prev_state}, {symbol}) -> {next_state}{extra}\n"
        self.log_text.insert(tk.END, log_line)
        self.log_text.see(tk.END)

        if prev_floor != next_floor and "CLOSED" in prev_state:
            self.animate_cabin_movement(prev_floor, next_floor, next_state)
        else:
            self.update_visual_state()

    def animate_cabin_movement(self, from_f: int, to_f: int, target_state: str):
        self.is_animating = True
        start_y = self.floor_y[from_f]
        target_y = self.floor_y[to_f]
        steps = 25
        dy = (target_y - start_y) / steps

        def step_anim(current_step=0):
            if current_step < steps:
                self.canvas.move(self.cabin_id, 0, dy)
                self.canvas.move(self.door_l, 0, dy)
                self.canvas.move(self.door_r, 0, dy)
                self.canvas.move(self.cabin_text, 0, dy)
                self.root.after(20, lambda: step_anim(current_step + 1))
            else:
                self.is_animating = False
                self.update_visual_state()

        step_anim()

    def update_visual_state(self, initial=False):
        curr_state = self.dfa.current_state
        curr_floor = int(curr_state[1])
        is_open = "OPEN" in curr_state

        # Update Posisi jika inisial
        if initial:
            y = self.floor_y[curr_floor]
            self.canvas.coords(self.cabin_id, 65, y, 220, y + 85)
            self.canvas.coords(self.door_l, 70, y + 5, 142, y + 80)
            self.canvas.coords(self.door_r, 142, y + 5, 215, y + 80)
            self.canvas.coords(self.cabin_text, 142, y + 42)

        # Update Pintu
        y = self.floor_y[curr_floor]
        if is_open:
            self.canvas.coords(self.door_l, 65, y + 5, 80, y + 80)
            self.canvas.coords(self.door_r, 205, y + 5, 220, y + 80)
            self.canvas.itemconfig(self.cabin_text, text="👤 TERBUKA")
        else:
            self.canvas.coords(self.door_l, 70, y + 5, 142, y + 80)
            self.canvas.coords(self.door_r, 142, y + 5, 215, y + 80)
            self.canvas.itemconfig(self.cabin_text, text="👤 TERTUTUP")

        # Update Label
        self.lbl_state.config(text=f"Current State: {curr_state}")
        if self.dfa.is_accepting():
            self.lbl_accept.config(text="Status: ACCEPT STATE (F) - Stabil", fg="#34d399")
        else:
            self.lbl_accept.config(text="Status: NON-ACCEPT (Pintu Terbuka)", fg="#fbbf24")

        # Update State Grid Badges
        for s, widget in self.state_widgets.items():
            if s == curr_state:
                widget.config(bg="#38bdf8", fg="#0f172a")
            else:
                widget.config(bg="#090d16", fg="#64748b")

    def reset_system(self):
        if self.is_animating:
            return
        self.dfa.reset()
        self.log_text.insert(tk.END, f"[RESET] DFA dikembalikan ke q0 ({self.dfa.start_state})\n")
        self.log_text.see(tk.END)
        self.update_visual_state(initial=True)

    def run_sequence(self, sequence):
        if self.is_animating:
            return

        def process_next(idx=0):
            if idx < len(sequence):
                sym = sequence[idx]
                self.on_symbol_press(sym)
                self.root.after(1000, lambda: process_next(idx + 1))

        process_next()


if __name__ == "__main__":
    root = tk.Tk()
    app = LiftTkinterApp(root)
    root.mainloop()
