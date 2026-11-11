/**
 * Simulasi Lift Berbasis Deterministic Finite Automata (DFA)
 * Modul Logika JavaScript & State Machine
 */

// DEFINISI FORMAL DFA DI JAVASCRIPT
const DFA = {
  states: ['L1_CLOSED', 'L1_OPEN', 'L2_CLOSED', 'L2_OPEN', 'L3_CLOSED', 'L3_OPEN'],
  alphabet: ['GO_1', 'GO_2', 'GO_3', 'OPEN', 'CLOSE'],
  startState: 'L1_CLOSED',
  acceptStates: ['L1_CLOSED', 'L2_CLOSED', 'L3_CLOSED'],
  transitions: {
    // Lantai 1
    'L1_CLOSED,OPEN': 'L1_OPEN',
    'L1_CLOSED,CLOSE': 'L1_CLOSED',
    'L1_CLOSED,GO_1': 'L1_CLOSED',
    'L1_CLOSED,GO_2': 'L2_CLOSED',
    'L1_CLOSED,GO_3': 'L3_CLOSED',

    'L1_OPEN,OPEN': 'L1_OPEN',
    'L1_OPEN,CLOSE': 'L1_CLOSED',
    'L1_OPEN,GO_1': 'L1_OPEN',
    'L1_OPEN,GO_2': 'L1_OPEN',
    'L1_OPEN,GO_3': 'L1_OPEN',

    // Lantai 2
    'L2_CLOSED,OPEN': 'L2_OPEN',
    'L2_CLOSED,CLOSE': 'L2_CLOSED',
    'L2_CLOSED,GO_1': 'L1_CLOSED',
    'L2_CLOSED,GO_2': 'L2_CLOSED',
    'L2_CLOSED,GO_3': 'L3_CLOSED',

    'L2_OPEN,OPEN': 'L2_OPEN',
    'L2_OPEN,CLOSE': 'L2_CLOSED',
    'L2_OPEN,GO_1': 'L2_OPEN',
    'L2_OPEN,GO_2': 'L2_OPEN',
    'L2_OPEN,GO_3': 'L2_OPEN',

    // Lantai 3
    'L3_CLOSED,OPEN': 'L3_OPEN',
    'L3_CLOSED,CLOSE': 'L3_CLOSED',
    'L3_CLOSED,GO_1': 'L1_CLOSED',
    'L3_CLOSED,GO_2': 'L2_CLOSED',
    'L3_CLOSED,GO_3': 'L3_CLOSED',

    'L3_OPEN,OPEN': 'L3_OPEN',
    'L3_OPEN,CLOSE': 'L3_CLOSED',
    'L3_OPEN,GO_1': 'L3_OPEN',
    'L3_OPEN,GO_2': 'L3_OPEN',
    'L3_OPEN,GO_3': 'L3_OPEN',
  }
};

let currentState = DFA.startState;
let isProcessing = false;

// Posisi visual CSS (bottom) per lantai
const floorPositions = {
  1: 10,
  2: 170,
  3: 330
};

function parseState(state) {
  const floor = parseInt(state.charAt(1));
  const isDoorOpen = state.includes('OPEN');
  return { floor, isDoorOpen };
}

function updateUI(prevState, symbol, nextState) {
  const { floor, isDoorOpen } = parseState(nextState);
  const prevInfo = parseState(prevState);

  // 1. Update Posisi Kabin
  const car = document.getElementById('elevator-car');
  if (car) car.style.bottom = `${floorPositions[floor]}px`;

  // 2. Update Pintu
  const doorsWrapper = document.getElementById('doors-wrapper');
  if (doorsWrapper) {
    if (isDoorOpen) {
      doorsWrapper.classList.add('open');
    } else {
      doorsWrapper.classList.remove('open');
    }
  }

  // 3. Update Text Label
  const dispFloor = document.getElementById('display-floor');
  if (dispFloor) dispFloor.innerText = `Lantai ${floor}`;

  const carTag = document.getElementById('car-tag');
  if (carTag) carTag.innerText = `STATE: ${nextState}`;

  const doorStatus = document.getElementById('door-status-text');
  if (doorStatus) {
    doorStatus.innerText = isDoorOpen ? 'TERBUKA' : 'TERTUTUP';
    doorStatus.style.color = isDoorOpen ? '#fbbf24' : '#cbd5e1';
  }

  // 4. Update Badge Accept State
  const isAccept = DFA.acceptStates.includes(nextState);
  const badge = document.getElementById('accept-badge');
  if (badge) {
    if (isAccept) {
      badge.className = 'status-badge badge-accept';
      badge.innerText = 'Accept State (F)';
    } else {
      badge.className = 'status-badge badge-non-accept';
      badge.innerText = 'Non-Accept (Pintu Terbuka)';
    }
  }

  // 5. Update State Cards Highlighting & Table Rows
  DFA.states.forEach(s => {
    const card = document.getElementById(`card-${s}`);
    if (card) {
      if (s === nextState) card.classList.add('active');
      else card.classList.remove('active');
    }

    const row = document.getElementById(`row-${s}`);
    if (row) {
      if (s === nextState) row.classList.add('current-row');
      else row.classList.remove('current-row');
    }
  });

  // 6. Log Entry
  if (symbol) {
    const logBox = document.getElementById('log-box');
    if (logBox) {
      const entry = document.createElement('div');
      entry.className = 'log-entry';
      
      let extraNote = "";
      if (prevState === nextState && symbol.startsWith('GO_') && prevInfo.isDoorOpen) {
        extraNote = " ⚠️ [SAFETY] Pergerakan dicegah: Pintu sedang terbuka!";
      } else if (prevState === nextState) {
        extraNote = " (Tidak ada perubahan state)";
      }

      entry.innerHTML = `δ(<span class="state">${prevState}</span>, <span class="sym">${symbol}</span>) <span class="arrow">➔</span> <span class="state">${nextState}</span>${extraNote}`;
      logBox.appendChild(entry);
      logBox.scrollTop = logBox.scrollHeight;
    }
  }
}

function executeTransition(symbol) {
  const prevState = currentState;
  const key = `${prevState},${symbol}`;
  const nextState = DFA.transitions[key] || prevState;

  currentState = nextState;
  updateUI(prevState, symbol, nextState);
  return { prevState, nextState };
}

function triggerTransition(symbol) {
  if (isProcessing) return;
  executeTransition(symbol);
}

function resetDFA() {
  if (isProcessing) return;
  const prevState = currentState;
  currentState = DFA.startState;
  
  const statusEl = document.getElementById('preset-status');
  if (statusEl) statusEl.innerText = "";

  const logBox = document.getElementById('log-box');
  if (logBox) {
    const entry = document.createElement('div');
    entry.className = 'log-entry';
    entry.style.color = '#f87171';
    entry.innerText = `[RESET] DFA di-reset kembali ke q₀ (${DFA.startState})`;
    logBox.appendChild(entry);
    logBox.scrollTop = logBox.scrollHeight;
  }

  updateUI(prevState, null, currentState);
}

async function runPreset(sequence, title = "Skenario") {
  if (isProcessing) return;
  isProcessing = true;

  const statusEl = document.getElementById('preset-status');
  const buttons = document.querySelectorAll('.btn, .btn-preset');
  buttons.forEach(b => b.disabled = true);

  // Log awal skenario
  const logBox = document.getElementById('log-box');
  if (logBox) {
    const startEntry = document.createElement('div');
    startEntry.className = 'log-entry';
    startEntry.style.color = '#fbbf24';
    startEntry.innerText = `[BATCH TEST] Memulai: ${title} (${sequence.join(' ➔ ')})`;
    logBox.appendChild(startEntry);
    logBox.scrollTop = logBox.scrollHeight;
  }

  for (let i = 0; i < sequence.length; i++) {
    const symbol = sequence[i];
    if (statusEl) {
      statusEl.innerText = `⏳ Menjalankan [${i + 1}/${sequence.length}]: ${symbol}...`;
    }

    executeTransition(symbol);
    await new Promise(resolve => setTimeout(resolve, 1200));
  }

  const isAccept = DFA.acceptStates.includes(currentState);
  if (statusEl) {
    statusEl.innerHTML = `✅ <strong>Selesai!</strong> State: ${currentState} (${isAccept ? 'Accept State' : 'Non-Accept'})`;
    statusEl.style.color = isAccept ? '#34d399' : '#fbbf24';
  }

  buttons.forEach(b => b.disabled = false);
  isProcessing = false;
}

function runCustomString() {
  const input = document.getElementById('custom-string-input');
  if (!input || !input.value.trim()) return;

  const raw = input.value.trim().toUpperCase().replace(/,/g, ' ');
  const tokens = raw.split(/\s+/).filter(t => t.length > 0);

  const invalid = tokens.filter(t => !DFA.alphabet.includes(t));
  if (invalid.length > 0) {
    alert(`Simbol tidak valid: ${invalid.join(', ')}\nSimbol yang valid: ${DFA.alphabet.join(', ')}`);
    return;
  }

  runPreset(tokens, `Kustom: [${tokens.join(' ')}]`);
}

// Inisialisasi awal saat DOM siap
document.addEventListener('DOMContentLoaded', () => {
  updateUI(DFA.startState, null, DFA.startState);
});

