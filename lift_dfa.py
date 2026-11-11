"""
Model dan Simulasi Lift Berbasis Deterministic Finite Automata (DFA)
Teori Bahasa dan Otomata (TBO)

Definisi Formal DFA:
M = (Q, Σ, δ, q0, F)
- Q: Himpunan berhingga state
- Σ: Himpunan simbol input (alfabet)
- δ: Fungsi transisi δ: Q × Σ -> Q
- q0: State awal (q0 ∈ Q)
- F: Himpunan state akhir / accept state (F ⊆ Q)
"""

import os
import sys
import time
from typing import Dict, Set, Tuple, List, Optional


class DFA:
    """
    Kelas generik representasi Deterministic Finite Automaton (DFA).
    """
    def __init__(
        self,
        states: Set[str],
        alphabet: Set[str],
        transition_function: Dict[Tuple[str, str], str],
        start_state: str,
        accept_states: Set[str]
    ):
        self.states = states
        self.alphabet = alphabet
        self.transitions = transition_function
        self.start_state = start_state
        self.accept_states = accept_states
        self.current_state = start_state
        
        self.validate()

    def validate(self):
        """Memvalidasi integritas formal DFA."""
        if self.start_state not in self.states:
            raise ValueError(f"Start state '{self.start_state}' bukan anggota Q.")
        
        for acc in self.accept_states:
            if acc not in self.states:
                raise ValueError(f"Accept state '{acc}' bukan anggota Q.")

        for (state, symbol), next_state in self.transitions.items():
            if state not in self.states:
                raise ValueError(f"State '{state}' dalam transisi tidak terdaftar di Q.")
            if symbol not in self.alphabet:
                raise ValueError(f"Simbol '{symbol}' dalam transisi tidak terdaftar di Σ.")
            if next_state not in self.states:
                raise ValueError(f"Next state '{next_state}' tidak terdaftar di Q.")

    def reset(self):
        """Mengembalikan DFA ke state awal."""
        self.current_state = self.start_state

    def transition(self, symbol: str) -> Tuple[str, str, str]:
        """
        Melakukan transisi state berdasarkan simbol input.
        Returns: (state_sebelum, simbol, state_sesudah)
        """
        if symbol not in self.alphabet:
            raise ValueError(f"Simbol input '{symbol}' tidak valid (bukan bagian dari alfabet Σ).")
        
        prev_state = self.current_state
        key = (prev_state, symbol)
        
        if key in self.transitions:
            self.current_state = self.transitions[key]
        else:
            # Sifat DFA: Jika tidak didefinisikan secara eksplisit, tetap di state semula (self-loop)
            # atau trap state. Di sini default-nya mempertahankan state jika aksi tidak dapat dilakukan.
            self.current_state = prev_state

        return prev_state, symbol, self.current_state

    def is_accepting(self) -> bool:
        """Mengecek apakah state sekarang adalah accept state."""
        return self.current_state in self.accept_states


def create_elevator_dfa() -> DFA:
    """
    Membuat instance DFA untuk Lift 3 Lantai.
    
    Q = {
        'L1_CLOSED', 'L1_OPEN',
        'L2_CLOSED', 'L2_OPEN',
        'L3_CLOSED', 'L3_OPEN'
    }
    
    Σ = {
        'GO_1', 'GO_2', 'GO_3',
        'OPEN', 'CLOSE'
    }
    
    Aturan Keselamatan (Safety Invariant):
    - Lift hanya dapat bergerak jika pintu tertutup (CLOSED).
    - Jika pintu sedang terbuka (OPEN), penekanan tombol lantai (GO_X) diabaikan 
      (lift tetap di tempat dengan pintu terbuka, menunggu perintah CLOSE).
    """
    states = {
        'L1_CLOSED', 'L1_OPEN',
        'L2_CLOSED', 'L2_OPEN',
        'L3_CLOSED', 'L3_OPEN'
    }

    alphabet = {'GO_1', 'GO_2', 'GO_3', 'OPEN', 'CLOSE'}

    # δ: Q × Σ -> Q
    transitions = {
        # --- LANTAI 1 ---
        ('L1_CLOSED', 'OPEN'): 'L1_OPEN',
        ('L1_CLOSED', 'CLOSE'): 'L1_CLOSED',
        ('L1_CLOSED', 'GO_1'): 'L1_CLOSED',
        ('L1_CLOSED', 'GO_2'): 'L2_CLOSED',
        ('L1_CLOSED', 'GO_3'): 'L3_CLOSED',

        ('L1_OPEN', 'OPEN'): 'L1_OPEN',
        ('L1_OPEN', 'CLOSE'): 'L1_CLOSED',
        ('L1_OPEN', 'GO_1'): 'L1_OPEN',  # Tidak bergerak jika pintu terbuka
        ('L1_OPEN', 'GO_2'): 'L1_OPEN',
        ('L1_OPEN', 'GO_3'): 'L1_OPEN',

        # --- LANTAI 2 ---
        ('L2_CLOSED', 'OPEN'): 'L2_OPEN',
        ('L2_CLOSED', 'CLOSE'): 'L2_CLOSED',
        ('L2_CLOSED', 'GO_1'): 'L1_CLOSED',
        ('L2_CLOSED', 'GO_2'): 'L2_CLOSED',
        ('L2_CLOSED', 'GO_3'): 'L3_CLOSED',

        ('L2_OPEN', 'OPEN'): 'L2_OPEN',
        ('L2_OPEN', 'CLOSE'): 'L2_CLOSED',
        ('L2_OPEN', 'GO_1'): 'L2_OPEN',
        ('L2_OPEN', 'GO_2'): 'L2_OPEN',
        ('L2_OPEN', 'GO_3'): 'L2_OPEN',

        # --- LANTAI 3 ---
        ('L3_CLOSED', 'OPEN'): 'L3_OPEN',
        ('L3_CLOSED', 'CLOSE'): 'L3_CLOSED',
        ('L3_CLOSED', 'GO_1'): 'L1_CLOSED',
        ('L3_CLOSED', 'GO_2'): 'L2_CLOSED',
        ('L3_CLOSED', 'GO_3'): 'L3_CLOSED',

        ('L3_OPEN', 'OPEN'): 'L3_OPEN',
        ('L3_OPEN', 'CLOSE'): 'L3_CLOSED',
        ('L3_OPEN', 'GO_1'): 'L3_OPEN',
        ('L3_OPEN', 'GO_2'): 'L3_OPEN',
        ('L3_OPEN', 'GO_3'): 'L3_OPEN',
    }

    start_state = 'L1_CLOSED'
    
    # Semua state dengan pintu tertutup dan lift diam adalah kondisi valid/accept
    accept_states = {'L1_CLOSED', 'L2_CLOSED', 'L3_CLOSED'}

    return DFA(states, alphabet, transitions, start_state, accept_states)


class ElevatorSimulator:
    """Simulator visual untuk Lift berbasis DFA."""
    def __init__(self, dfa: DFA):
        self.dfa = dfa
        self.history: List[Tuple[str, str, str]] = []

    def get_floor_and_door(self, state: str) -> Tuple[int, str]:
        floor = int(state[1])
        door = "OPEN" if "OPEN" in state else "CLOSED"
        return floor, door

    def render_ascii(self, message: str = ""):
        curr_floor, door_status = self.get_floor_and_door(self.dfa.current_state)
        
        door_view = "[       ]" if door_status == "OPEN" else "[ | | | ]"
        
        print("\n" + "=" * 50)
        print("         SIMULASI LIFT BERBASIS DFA")
        print("=" * 50)
        print(f" Current State DFA: {self.dfa.current_state}")
        print(f" Accept State?    : {'YA (Stabil)' if self.dfa.is_accepting() else 'TIDAK (Pintu Terbuka)'}")
        print("-" * 50)
        
        # Render Gedung 3 Lantai
        for f in [3, 2, 1]:
            floor_label = f"Lt {f}"
            if f == curr_floor:
                cabin = f"|=== {door_view} ===|"
                indicator = "◄-- [LIFT DISINI]"
            else:
                cabin = "|                   |"
                indicator = ""
            print(f" {floor_label} {cabin} {indicator}")
        
        print("=" * 50)
        if message:
            print(f" Info: {message}")
            print("-" * 50)

    def trigger(self, symbol: str, animate: bool = True):
        prev_floor, _ = self.get_floor_and_door(self.dfa.current_state)
        prev_state, sym, next_state = self.dfa.transition(symbol)
        next_floor, next_door = self.get_floor_and_door(next_state)
        
        self.history.append((prev_state, sym, next_state))
        
        # Efek animasi jika berpindah lantai
        if animate and prev_floor != next_floor and "CLOSED" in prev_state:
            step = 1 if next_floor > prev_floor else -1
            direction = "NAIK ▲" if step == 1 else "TURUN ▼"
            
            print(f"\n[MESIN] Bergerak {direction} dari Lantai {prev_floor} menuju Lantai {next_floor}...")
            time.sleep(0.6)
        
        msg = f"Transisi: δ({prev_state}, {sym}) -> {next_state}"
        self.render_ascii(msg)


def print_formal_definition(dfa: DFA):
    """Menampilkan definisi formal 5-tuple matematika DFA."""
    print("==================================================")
    print("       DEFINISI FORMAL ELEVATOR DFA 5-TUPLE       ")
    print("==================================================")
    print("M = (Q, Σ, δ, q0, F)")
    print("\n1. Q (Himpunan State):")
    for s in sorted(list(dfa.states)):
        print(f"   - {s}")
    
    print("\n2. Σ (Alfabet Input):")
    for a in sorted(list(dfa.alphabet)):
        print(f"   - {a}")
        
    print(f"\n3. q0 (State Awal): {dfa.start_state}")
    
    print("\n4. F (Himpunan Accept States):")
    for f in sorted(list(dfa.accept_states)):
        print(f"   - {f}")
        
    print("\n5. δ (Tabel Transisi State):")
    headers = ["State (Q)"] + sorted(list(dfa.alphabet))
    print(f"{headers[0]:<12} | " + " | ".join(f"{h:<8}" for h in headers[1:]))
    print("-" * 65)
    for s in sorted(list(dfa.states)):
        row = [f"{s:<12}"]
        for a in sorted(list(dfa.alphabet)):
            nxt = dfa.transitions.get((s, a), "-")
            row.append(f"{nxt:<8}")
        print(" | ".join(row))
    print("=" * 65)


def run_batch_simulation(dfa: DFA, sequence: List[str]):
    """Menjalankan serangkaian input berurutan (String testing)."""
    print(f"\n--- Menguji Rangkaian Simbol Input: {' -> '.join(sequence)} ---")
    dfa.reset()
    sim = ElevatorSimulator(dfa)
    sim.render_ascii("Kondisi Awal")
    
    for symbol in sequence:
        print(f"\n>> Menjalankan Input: {symbol}")
        time.sleep(0.5)
        sim.trigger(symbol, animate=True)
    
    print("\n--- Hasil Pengujian String ---")
    print(f"State Akhir     : {dfa.current_state}")
    print(f"Status Diterima : {'DITERIMA (Accept State)' if dfa.is_accepting() else 'DITOLAK (Bukan Accept State)'}")


def interactive_cli():
    dfa = create_elevator_dfa()
    sim = ElevatorSimulator(dfa)
    
    while True:
        sim.render_ascii()
        print("PILIHAN AKSI / INPUT SIMBOL:")
        print(" [1] GO_1   (Tekan tombol Lantai 1)")
        print(" [2] GO_2   (Tekan tombol Lantai 2)")
        print(" [3] GO_3   (Tekan tombol Lantai 3)")
        print(" [O] OPEN   (Tekan tombol Buka Pintu)")
        print(" [C] CLOSE  (Tekan tombol Tutup Pintu)")
        print(" [T] Tampilkan Teori & Tabel Transisi Formal")
        print(" [B] Uji Rangkaian String (Batch Test)")
        print(" [R] Reset Lift ke q0 (L1_CLOSED)")
        print(" [Q] Keluar")
        print("-" * 50)
        
        choice = input("Masukkan pilihan Anda: ").strip().upper()
        
        action_map = {
            '1': 'GO_1',
            '2': 'GO_2',
            '3': 'GO_3',
            'O': 'OPEN',
            'C': 'CLOSE'
        }
        
        if choice in action_map:
            sim.trigger(action_map[choice])
            input("\nTekan [Enter] untuk melanjutkan...")
        elif choice == 'T':
            print_formal_definition(dfa)
            input("\nTekan [Enter] untuk kembali...")
        elif choice == 'B':
            print("\nContoh skenario pengujian string (String Test):")
            print("1. Normal   : OPEN -> CLOSE -> GO_2 -> OPEN -> CLOSE -> GO_3")
            print("2. Safety   : OPEN -> GO_2 (Pintu terbuka saat tombol lantai ditekan)")
            print("3. Langsung : GO_3 -> OPEN -> CLOSE -> GO_1 (Langsung ke Lt 3)")
            sub_c = input("Pilih skenario (1/2/3) atau ketik simbol dipisah spasi: ").strip()
            if sub_c == '1':
                run_batch_simulation(dfa, ['OPEN', 'CLOSE', 'GO_2', 'OPEN', 'CLOSE', 'GO_3'])
            elif sub_c == '2':
                run_batch_simulation(dfa, ['OPEN', 'GO_2'])
            elif sub_c == '3':
                run_batch_simulation(dfa, ['GO_3', 'OPEN', 'CLOSE', 'GO_1'])
            else:
                custom_seq = [s.strip().upper() for s in sub_c.split() if s.strip()]
                if custom_seq:
                    try:
                        run_batch_simulation(dfa, custom_seq)
                    except Exception as e:
                        print(f"Error: {e}")
            input("\nTekan [Enter] untuk kembali...")
        elif choice == 'R':
            dfa.reset()
            sim.history.clear()
            print("Lift berhasil di-reset ke State Awal.")
            time.sleep(0.5)
        elif choice == 'Q':
            print("\nTerima kasih telah menggunakan simulasi Lift DFA!")
            break
        else:
            print("Pilihan tidak valid, silakan coba lagi.")
            time.sleep(0.8)


if __name__ == "__main__":
    interactive_cli()

