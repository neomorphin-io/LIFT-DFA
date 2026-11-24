# Simulasi Lift Menggunakan Deterministic Finite Automata (DFA)

Proyek ini mengimplementasikan simulasi sistem kontrol lift (elevator) berbasis konsep **Deterministic Finite Automata (DFA)** dari mata kuliah **Teori Bahasa dan Otomata (TBO)**.

Tersedia dalam dua mode:
1. **Python CLI Simulator** (`lift_dfa.py`): Implementasi formal Python dengan visualisasi grafis ASCII dan menu interaktif.
2. **Web GUI Visualizer** (`index.html`): Antarmuka web interaktif yang menampilkan pergerakan fisik kabin lift, animasi buka/tutup pintu, penyorotan state DFA secara langsung, dan tabel transisi delta.

---

## 1. Definisi Formal DFA

Secara matematis, sistem lift ini dimodelkan sebagai 5-tuple:

$$M = (Q, \Sigma, \delta, q_0, F)$$

### A. Himpunan State ($Q$)
Lift dimodelkan pada gedung 3 lantai dengan 2 kondisi pintu (Tertutup / Terbuka):
* $Q = \{ L1\_CLOSED, L1\_OPEN, L2\_CLOSED, L2\_OPEN, L3\_CLOSED, L3\_OPEN \}$
* Jumlah state: $|Q| = 6$.

### B. Alfabet Input ($\Sigma$)
Himpunan simbol input mewakili tombol perintah dari pengguna:
* $\Sigma = \{ GO\_1, GO\_2, GO\_3, OPEN, CLOSE \}$
  * `GO_1`: Tekan tombol ke Lantai 1
  * `GO_2`: Tekan tombol ke Lantai 2
  * `GO_3`: Tekan tombol ke Lantai 3
  * `OPEN`: Tekan tombol Buka Pintu
  * `CLOSE`: Tekan tombol Tutup Pintu

### C. State Awal ($q_0$)
* $q_0 = L1\_CLOSED$ (Lift berada di Lantai 1 dalam kondisi pintu tertutup).

### D. Himpunan State Akhir / Accept States ($F$)
* $F = \{ L1\_CLOSED, L2\_CLOSED, L3\_CLOSED \}$
* State di mana lift berada dalam kondisi stabil (pintu tertutup rapat dan siap menerima panggilan berikutnya). State dengan pintu terbuka ($L_x\_OPEN$) bukan merupakan accept state karena lift belum menyelesaikan siklus pelayanannya.

---

## 2. Tabel Transisi State ($\delta$)

Fungsi transisi $\delta: Q \times \Sigma \to Q$ didefinisikan sebagai berikut:

| Current State ($Q$) | Input `GO_1` | Input `GO_2` | Input `GO_3` | Input `OPEN` | Input `CLOSE` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **L1_CLOSED** *(q₀, F)* | L1_CLOSED | L2_CLOSED | L3_CLOSED | L1_OPEN | L1_CLOSED |
| **L1_OPEN** | L1_OPEN | L1_OPEN | L1_OPEN | L1_OPEN | L1_CLOSED |
| **L2_CLOSED** *(F)* | L1_CLOSED | L2_CLOSED | L3_CLOSED | L2_OPEN | L2_CLOSED |
| **L2_OPEN** | L2_OPEN | L2_OPEN | L2_OPEN | L2_OPEN | L2_CLOSED |
| **L3_CLOSED** *(F)* | L1_CLOSED | L2_CLOSED | L3_CLOSED | L3_OPEN | L3_CLOSED |
| **L3_OPEN** | L3_OPEN | L3_OPEN | L3_OPEN | L3_OPEN | L3_CLOSED |

### Aturan Keselamatan (Safety Invariants):
1. **Door Interlock**: Jika pintu sedang terbuka (`OPEN`), penekanan tombol lantai (`GO_X`) **tidak akan menggerakkan lift**. Mesin tetap berada di state `OPEN` di lantai tersebut sampai pengguna mengirim perintah `CLOSE`.
2. **Deterministic Guarantee**: Untuk setiap state $q \in Q$ dan simbol $a \in \Sigma$, selalu terdapat tepat satu next state $q' \in Q$.

---

## 3. Diagram Transisi State (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> L1_CLOSED: Mulai (q0)

    state "Lantai 1" as F1 {
        L1_CLOSED --> L1_OPEN: OPEN
        L1_OPEN --> L1_CLOSED: CLOSE
        L1_OPEN --> L1_OPEN: GO_1 / GO_2 / GO_3
    }

    state "Lantai 2" as F2 {
        L2_CLOSED --> L2_OPEN: OPEN
        L2_OPEN --> L2_CLOSED: CLOSE
        L2_OPEN --> L2_OPEN: GO_1 / GO_2 / GO_3
    }

    state "Lantai 3" as F3 {
        L3_CLOSED --> L3_OPEN: OPEN
        L3_OPEN --> L3_CLOSED: CLOSE
        L3_OPEN --> L3_OPEN: GO_1 / GO_2 / GO_3
    }

    %% Transisi Antar Lantai
    L1_CLOSED --> L2_CLOSED: GO_2
    L1_CLOSED --> L3_CLOSED: GO_3
    
    L2_CLOSED --> L1_CLOSED: GO_1
    L2_CLOSED --> L3_CLOSED: GO_3

    L3_CLOSED --> L1_CLOSED: GO_1
    L3_CLOSED --> L2_CLOSED: GO_2
```

---

## 4. Cara Menjalankan

### A. Menjalankan CLI Python
Pastikan Python 3 sudah terinstal:
```bash
python python/lift_dfa.py
```

Fitur CLI:
- Visualisasi kabin lift ASCII bergerak naik-turun dan pintu terbuka/tertutup.
- Pelacakan transisi $\delta(q, a) \to q'$.
- Mode pengetesan sekuens simbol / string (Batch Test).
- Pemeriksaan apakah status akhir merupakan Accept State ($F$).

### B. Menjalankan Web GUI Simulator
Cukup buka file `index.html` langsung di browser Anda (Google Chrome, Firefox, Edge):
- Double click file `index.html`, atau
- Jalankan via terminal:
  ```powershell
  Start-Process index.html
  ```
  atau jalankan server lokal:
  ```bash
  python -m http.server 8000
  ```
  Lalu buka `http://localhost:8000` di browser.

---

## 5. Pengujian Formal DFA (Unit Testing)

Tersedia unit test menggunakan framework `unittest` bawaan Python untuk memverifikasi kaidah matematika automata:
- **Completeness & Determinism**: Memastikan setiap $(q, \sigma) \in Q \times \Sigma$ memiliki tepat 1 transisi valid.
- **Reachability (Ketercapaian State)**: Menggunakan algoritma BFS untuk memverifikasi bahwa tidak ada unreachable/dead states.
- **Safety Invariant**: Memastikan lift tidak pernah berpindah lantai ketika pintu terbuka.
- **Language Acceptance**: Memverifikasi acceptance status perjalanan lift normal vs incomplete.

Jalankan test suite:
```bash
python -m unittest discover -s python
```

---

## 6. Ekspor Diagram (DOT & Mermaid)

Untuk menyertakan diagram state pada laporan atau presentasi, jalankan:
```bash
python python/export_graphviz.py
```
Perintah ini akan menghasilkan:
- `diagrams/lift_dfa.dot` (Format Graphviz untuk dirender menjadi PNG/SVG/PDF).
- `diagrams/lift_dfa.mmd` (Format Mermaid untuk Markdown/Notion/GitHub).

---

## 7. Struktur Berkas Lengkap
- **Web Simulator (Root — siap untuk GitHub Pages):**
  - `index.html`: Berkas HTML utama simulator visual web.
  - `style.css`: Stylesheet Tactile Hardware (Teenage Engineering / Braun style).
  - `script.js`: Logika otomata JavaScript (DFA engine, handler input, simulasi penumpang).
- **Python CLI, GUI & Testing (`python/`):**
  - `python/lift_dfa.py`: Implementasi formal kelas DFA dan simulator CLI interaktif berbasis Python.
  - `python/lift_gui.py`: Aplikasi GUI desktop interaktif Python berbasis Tkinter bawaan.
  - `python/test_lift_dfa.py`: Pengujian unit test dan verifikasi matematis automata (completeness, reachability, safety).
  - `python/export_graphviz.py`: Generator diagram Graphviz (`.dot`) dan Mermaid (`.mmd`).
- **Diagram Output (`diagrams/`):**
  - `diagrams/lift_dfa.dot` & `diagrams/lift_dfa.mmd`: File diagram state otomata.
- `README.md`: Dokumentasi teori dan panduan penggunaan lengkap.

