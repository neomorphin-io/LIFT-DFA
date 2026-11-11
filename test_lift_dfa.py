"""
Unit Tests dan Verifikasi Formal DFA untuk Simulasi Lift
Menguji properti matematika otomata:
1. Deterministik (setiap pasangan (state, simbol) terdefinisi tepat 1 transisi)
2. Ketercapaian state (Reachability dari q0)
3. Safety Invariant (Pintu terbuka tidak boleh berpindah lantai)
4. Pengujian Bahasa / String Acceptance
"""

import unittest
from lift_dfa import create_elevator_dfa, DFA


class TestElevatorDFA(unittest.TestCase):
    def setUp(self):
        self.dfa = create_elevator_dfa()

    def test_dfa_definition_completeness(self):
        """Memverifikasi bahwa DFA lengkap: setiap q in Q dan a in Sigma memiliki transisi."""
        for state in self.dfa.states:
            for symbol in self.dfa.alphabet:
                self.assertIn(
                    (state, symbol),
                    self.dfa.transitions,
                    f"Transisi untuk pasangan ({state}, {symbol}) tidak terdefinisi!"
                )
                next_state = self.dfa.transitions[(state, symbol)]
                self.assertIn(
                    next_state,
                    self.dfa.states,
                    f"Next state {next_state} tidak valid dalam himpunan Q!"
                )

    def test_start_and_accept_states(self):
        """Memverifikasi state awal dan accept states."""
        self.assertEqual(self.dfa.start_state, 'L1_CLOSED')
        self.assertTrue(self.dfa.is_accepting(), "State awal harus merupakan accept state.")
        
        # Semua kondisi pintu tertutup adalah accept state
        for state in ['L1_CLOSED', 'L2_CLOSED', 'L3_CLOSED']:
            self.assertIn(state, self.dfa.accept_states)
            
        # Semua kondisi pintu terbuka BUKAN accept state
        for state in ['L1_OPEN', 'L2_OPEN', 'L3_OPEN']:
            self.assertNotIn(state, self.dfa.accept_states)

    def test_safety_invariant_door_open(self):
        """
        Safety Property:
        Ketika pintu sedang terbuka di lantai mana pun, penekanan tombol
        GO_1, GO_2, GO_3 TIDAK boleh memindahkan lift ke lantai lain.
        """
        open_states = ['L1_OPEN', 'L2_OPEN', 'L3_OPEN']
        floor_buttons = ['GO_1', 'GO_2', 'GO_3']

        for state in open_states:
            for btn in floor_buttons:
                next_state = self.dfa.transitions[(state, btn)]
                self.assertEqual(
                    next_state, state,
                    f"Safety violation! Pada {state}, input {btn} menyebabkan transisi ke {next_state}"
                )

    def test_reachability(self):
        """
        Memverifikasi bahwa seluruh state di Q dapat dicapai dari state awal q0 (Tidak ada unreachable state).
        Menggunakan algoritma BFS traversal pada graf DFA.
        """
        visited = set()
        queue = [self.dfa.start_state]

        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                for symbol in self.dfa.alphabet:
                    nxt = self.dfa.transitions.get((current, symbol))
                    if nxt and nxt not in visited:
                        queue.append(nxt)

        self.assertEqual(
            visited, self.dfa.states,
            f"Ada state yang tidak dapat dicapai dari q0! Unreachable: {self.dfa.states - visited}"
        )

    def test_normal_journey_acceptance(self):
        """
        Menguji perjalanan lift valid:
        q0 -> Buka pintu -> Tutup pintu -> Naik ke Lt 2 -> Buka -> Tutup.
        Harus diterima (Accept State).
        """
        self.dfa.reset()
        sequence = ['OPEN', 'CLOSE', 'GO_2', 'OPEN', 'CLOSE']
        for sym in sequence:
            self.dfa.transition(sym)
            
        self.assertEqual(self.dfa.current_state, 'L2_CLOSED')
        self.assertTrue(self.dfa.is_accepting())

    def test_incomplete_journey_rejection(self):
        """
        Menguji perjalanan yang berhenti dengan pintu masih terbuka:
        Harus ditolak (Bukan Accept State).
        """
        self.dfa.reset()
        sequence = ['GO_3', 'OPEN']
        for sym in sequence:
            self.dfa.transition(sym)

        self.assertEqual(self.dfa.current_state, 'L3_OPEN')
        self.assertFalse(self.dfa.is_accepting())


if __name__ == '__main__':
    unittest.main()

