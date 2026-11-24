"""
Ekspor Diagram DFA ke Format Graphviz (.dot) dan Mermaid (.mmd)
Berguna untuk laporan, skripsi, tugas kuliah, atau presentasi.
"""

from pathlib import Path
from lift_dfa import create_elevator_dfa


def export_dot(dfa, filename="lift_dfa.dot"):
    lines = [
        "digraph ElevatorDFA {",
        '    rankdir="LR";',
        '    node [fontname="Helvetica", fontsize=11, style=filled, fillcolor="#f8fafc"];',
        '    edge [fontname="Helvetica", fontsize=9, color="#475569"];',
        "",
        '    // State Awal (q0)',
        '    __start [shape=none, label="", width=0, height=0];',
        f'    __start -> "{dfa.start_state}" [label="start", color="#2563eb", penwidth=2];',
        ""
    ]

    # Node styling
    for s in sorted(list(dfa.states)):
        shape = "doublecircle" if s in dfa.accept_states else "circle"
        color = "#10b981" if s in dfa.accept_states else "#f59e0b"
        fill = "#ecfdf5" if s in dfa.accept_states else "#fffbeb"
        lines.append(f'    "{s}" [shape={shape}, color="{color}", fillcolor="{fill}", penwidth=2];')

    lines.append("")
    lines.append("    // Transisi delta")

    # Kelompokkan transisi antar state
    grouped = {}
    for (state, sym), nxt in dfa.transitions.items():
        # Opsional: Jangan tampilkan self-loop yang tidak penting jika ingin diagram ringkas,
        # tapi untuk formal DFA kita sertakan
        key = (state, nxt)
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(sym)

    for (src, dst), symbols in sorted(grouped.items()):
        label = ", ".join(symbols)
        if src == dst:
            lines.append(f'    "{src}" -> "{dst}" [label="{label}", style=dashed, color="#94a3b8"];')
        else:
            lines.append(f'    "{src}" -> "{dst}" [label="{label}"];')

    lines.append("}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Diagram DOT berhasil diekspor ke: {filename}")


def export_mermaid(dfa, filename="lift_dfa.mmd"):
    lines = [
        "stateDiagram-v2",
        f"    [*] --> {dfa.start_state}: Mulai (q0)",
        ""
    ]

    grouped = {}
    for (state, sym), nxt in dfa.transitions.items():
        key = (state, nxt)
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(sym)

    for (src, dst), symbols in sorted(grouped.items()):
        label = " / ".join(symbols)
        lines.append(f"    {src} --> {dst}: {label}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Diagram Mermaid berhasil diekspor ke: {filename}")


if __name__ == "__main__":
    diagrams_dir = Path(__file__).resolve().parent.parent / "diagrams"
    diagrams_dir.mkdir(exist_ok=True)
    dfa = create_elevator_dfa()
    export_dot(dfa, str(diagrams_dir / "lift_dfa.dot"))
    export_mermaid(dfa, str(diagrams_dir / "lift_dfa.mmd"))

