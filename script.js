/**
 * ELEVATOR DFA SIMULATOR — Tactile Hardware Edition (Teenage Engineering / Braun Style)
 * Memadukan Dinamika Penumpang Gedung & Otomata Formal M = (Q, Σ, δ, q0, F)
 */

// ==================== 1. DEFINISI FORMAL DFA ====================
const DFA = {
  states: ['L1_CLOSED', 'L1_OPEN', 'L2_CLOSED', 'L2_OPEN', 'L3_CLOSED', 'L3_OPEN'],
  alphabet: ['GO_1', 'GO_2', 'GO_3', 'OPEN', 'CLOSE'],
  startState: 'L1_CLOSED',
  acceptStates: ['L1_CLOSED', 'L2_CLOSED', 'L3_CLOSED'],
  stateCodes: {
    'L1_CLOSED': 'q0',
    'L1_OPEN': 'q1',
    'L2_CLOSED': 'q2',
    'L2_OPEN': 'q3',
    'L3_CLOSED': 'q4',
    'L3_OPEN': 'q5'
  },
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
let isPaused = false;
let simSpeed = 1; // 1x, 2x, 3x
let autoTrafficEnabled = false;
let trafficInterval = null;

// ==================== 2. DATA PENUMPANG & STATISTIK ====================
let passengerIdCounter = 1;
const passengers = []; // Semua penumpang aktif
const MAX_CABIN_CAPACITY = 4;

let stats = {
  served: 0,
  totalWaitTime: 0,
  cycleCount: 0
};

const shirtColors = ['#ff6b00', '#3b82f6', '#10b981', '#eab308', '#6366f1', '#ec4899', '#14b8a6'];

// Posisi visual CSS (bottom) per lantai
const floorPositions = {
  1: 12,
  2: 172,
  3: 332
};

function parseState(state) {
  const floor = parseInt(state.charAt(1));
  const isDoorOpen = state.includes('OPEN');
  return { floor, isDoorOpen };
}

// ==================== 3. EKSEKUSI DFA & UI SYNC ====================
function executeTransition(symbol) {
  const prevState = currentState;
  const key = `${prevState},${symbol}`;
  const nextState = DFA.transitions[key] || prevState;

  currentState = nextState;
  stats.cycleCount++;

  updateUI(prevState, symbol, nextState);
  checkPassengerBoardingAndExiting();

  return { prevState, nextState };
}

function triggerTransition(symbol) {
  if (isProcessing) return;
  executeTransition(symbol);
}

function handleNodeClick(targetState) {
  if (isProcessing) return;
  const { floor: currentFloor, isDoorOpen } = parseState(currentState);
  const { floor: targetFloor, isDoorOpen: targetOpen } = parseState(targetState);

  if (targetOpen) {
    triggerTransition('OPEN');
  } else if (isDoorOpen && currentFloor === targetFloor) {
    triggerTransition('CLOSE');
  } else {
    triggerTransition(`GO_${targetFloor}`);
  }
}

function updateUI(prevState, symbol, nextState) {
  const { floor, isDoorOpen } = parseState(nextState);
  const prevInfo = parseState(prevState);

  // 1. Update Posisi Kabin & Pulley
  const car = document.getElementById('elevator-car');
  const pulley = document.getElementById('pulley-wheel');
  const cable = document.getElementById('suspension-cable');

  if (car) {
    car.style.transition = `bottom ${0.8 / simSpeed}s cubic-bezier(0.4, 0, 0.2, 1)`;
    car.style.bottom = `${floorPositions[floor]}px`;
  }

  if (cable) {
    cable.style.transition = `height ${0.8 / simSpeed}s cubic-bezier(0.4, 0, 0.2, 1)`;
    const shaftHeight = 480;
    const carTopFromBottom = floorPositions[floor] + 135;
    const cableLength = shaftHeight - carTopFromBottom + 48;
    cable.style.height = `${cableLength}px`;
  }

  if (pulley) {
    if (prevInfo.floor !== floor) {
      pulley.classList.add('spinning');
      setTimeout(() => pulley.classList.remove('spinning'), 800 / simSpeed);
    }
  }

  // 2. Update Pintu & Status Text
  const doorsWrapper = document.getElementById('doors-wrapper');
  if (doorsWrapper) {
    const doorElems = doorsWrapper.querySelectorAll('.door');
    doorElems.forEach(d => {
      d.style.transition = `transform ${0.6 / simSpeed}s ease-in-out`;
    });

    if (isDoorOpen) {
      doorsWrapper.classList.add('open');
    } else {
      doorsWrapper.classList.remove('open');
    }
  }

  const doorStatusText = document.getElementById('door-status-text');
  if (doorStatusText) {
    doorStatusText.innerText = isDoorOpen ? 'TERBUKA (INTERLOCK LOCKED)' : 'TERTUTUP (SAFE)';
    doorStatusText.style.color = isDoorOpen ? '#d95300' : '#1b1d20';
  }

  // 3. Update Cabin Roof LED & Hardware Pod Dot-Matrix LED Screen
  const carLed = document.getElementById('car-led');
  const dir = floor > prevInfo.floor ? '▲' : (floor < prevInfo.floor ? '▼' : '◆');
  if (carLed) {
    carLed.innerText = `FL ${floor} ${dir}`;
  }

  const ledFloorDigit = document.getElementById('led-floor-digit');
  const ledArrowUp = document.getElementById('led-arrow-up');
  const ledArrowDown = document.getElementById('led-arrow-down');
  const ledStateReadout = document.getElementById('led-state-readout');
  const ledDoorReadout = document.getElementById('led-door-readout');

  if (ledFloorDigit) ledFloorDigit.innerText = `${floor}`;
  if (ledArrowUp) {
    ledArrowUp.classList.toggle('lit', floor > prevInfo.floor || (floor === prevInfo.floor && !isDoorOpen));
  }
  if (ledArrowDown) {
    ledArrowDown.classList.toggle('lit', floor < prevInfo.floor || isDoorOpen);
  }
  if (ledStateReadout) {
    ledStateReadout.innerText = `${DFA.stateCodes[nextState]}:${nextState}`;
  }
  if (ledDoorReadout) {
    ledDoorReadout.innerText = isDoorOpen ? 'DOOR:OPEN' : 'DOOR:CLSD';
  }

  // 4. Update Tactile Keypad Orange LED Rings & Toggle Switch Pins
  ['GO_1', 'GO_2', 'GO_3', 'OPEN', 'CLOSE'].forEach(sym => {
    const well = document.getElementById(`well-${sym}`);
    if (!well) return;
    const isActiveFloor = sym === `GO_${floor}`;
    const isActiveDoor = (sym === 'OPEN' && isDoorOpen) || (sym === 'CLOSE' && !isDoorOpen);
    well.classList.toggle('active-ring', isActiveFloor || isActiveDoor || sym === symbol);
  });

  const pinOpen = document.getElementById('toggle-pin-open');
  const pinClose = document.getElementById('toggle-pin-close');
  if (pinOpen) pinOpen.classList.toggle('active', isDoorOpen);
  if (pinClose) pinClose.classList.toggle('active', !isDoorOpen);

  // 5. Update Badge Accept State & Live Delta Pill
  const isAccept = DFA.acceptStates.includes(nextState);
  const badge = document.getElementById('accept-badge');
  if (badge) {
    if (isAccept) {
      badge.className = 'status-badge badge-accept';
      badge.innerText = 'Accept State (F)';
    } else {
      badge.className = 'status-badge badge-non-accept';
      badge.innerText = 'Non-Accept (Door Open)';
    }
  }

  const liveDeltaPill = document.getElementById('live-delta-pill');
  if (liveDeltaPill) {
    if (symbol) {
      liveDeltaPill.innerText = `δ(${DFA.stateCodes[prevState]}, ${symbol}) ➔ ${DFA.stateCodes[nextState]} (${nextState})`;
    } else {
      liveDeltaPill.innerText = `q₀ = ${nextState}`;
    }
  }

  // 6. Update State Cards, SVG Nodes, and Transition Table Rows & Action Cell
  const colIndexMap = { 'GO_1': 2, 'GO_2': 3, 'GO_3': 4, 'OPEN': 5, 'CLOSE': 6 };

  DFA.states.forEach(s => {
    const card = document.getElementById(`card-${s}`);
    if (card) {
      card.classList.toggle('active', s === nextState);
    }

    const row = document.getElementById(`row-${s}`);
    if (row) {
      const isCurrent = s === nextState;
      row.classList.toggle('current-row', isCurrent);

      // Clear previous cell highlights
      Array.from(row.cells).forEach(cell => cell.classList.remove('highlighted-cell'));

      if (isCurrent && symbol && colIndexMap[symbol] !== undefined) {
        const targetCell = row.cells[colIndexMap[symbol]];
        if (targetCell) targetCell.classList.add('highlighted-cell');
      }

      const actionCell = row.querySelector('.action-cell');
      if (actionCell) {
        if (isCurrent && symbol) {
          if (prevState === nextState && symbol.startsWith('GO_') && prevInfo.isDoorOpen) {
            actionCell.innerText = 'Blocked (Door Open)';
          } else {
            actionCell.innerText = `Current: ${DFA.stateCodes[prevState]} ➔ ${symbol} ➔ ${DFA.stateCodes[nextState]}`;
          }
        } else if (isCurrent) {
          actionCell.innerText = 'Current active state';
        } else {
          actionCell.innerText = s.includes('OPEN') ? 'Door interlock lock' : `Standby Floor ${s.charAt(1)} [F]`;
        }
      }
    }

    const svgNode = document.getElementById(`svg-node-${s}`);
    if (svgNode) {
      svgNode.classList.toggle('active-state', s === nextState);
    }
  });

  // 7. Log Entry
  if (symbol) {
    const logBox = document.getElementById('log-box');
    if (logBox) {
      const entry = document.createElement('div');
      entry.className = 'log-entry';

      let extraNote = "";
      if (prevState === nextState && symbol.startsWith('GO_') && prevInfo.isDoorOpen) {
        extraNote = " ⚠️ [INTERLOCK] Blocked: Door is OPEN!";
      } else if (prevState === nextState) {
        extraNote = " (Self-loop)";
      }

      entry.innerHTML = `δ(<span class="state">${prevState}</span>, <span class="sym">${symbol}</span>) <span class="arrow">➔</span> <span class="state">${nextState}</span>${extraNote}`;
      logBox.appendChild(entry);
      logBox.scrollTop = logBox.scrollHeight;
    }
  }

  updateStatsDisplay();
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
    entry.style.color = '#fb923c';
    entry.innerText = `[RESET] System reset to initial state q₀ (${DFA.startState})`;
    logBox.appendChild(entry);
    logBox.scrollTop = logBox.scrollHeight;
  }

  updateUI(prevState, null, currentState);
}

// ==================== 4. SISTEM PENUMPANG ====================
class Passenger {
  constructor(id, fromFloor, toFloor) {
    this.id = id;
    this.fromFloor = fromFloor;
    this.toFloor = toFloor;
    this.state = 'WAITING'; // 'WAITING', 'RIDING', 'EXITING', 'DONE'
    this.waitTime = 0;
    this.color = shirtColors[Math.floor(Math.random() * shirtColors.length)];
    this.elem = this.createDOM();
  }

  createDOM() {
    const el = document.createElement('div');
    el.id = `passenger-${this.id}`;
    el.className = 'passenger';
    el.innerHTML = `
      <div class="passenger-bubble">➔F${this.toFloor}</div>
      <div class="passenger-body">
        <div class="p-head"></div>
        <div class="p-torso" style="background: ${this.color}"></div>
        <div class="p-legs">
          <div class="p-leg"></div>
          <div class="p-leg"></div>
        </div>
      </div>
    `;
    return el;
  }
}

function spawnPassenger(from = null, to = null) {
  if (from === null) {
    from = Math.floor(Math.random() * 3) + 1;
  }
  if (to === null) {
    do {
      to = Math.floor(Math.random() * 3) + 1;
    } while (to === from);
  }

  const p = new Passenger(passengerIdCounter++, from, to);
  passengers.push(p);

  const waitingLine = document.getElementById(`waiting-line-${from}`);
  if (waitingLine) {
    waitingLine.appendChild(p.elem);
  }

  // Nyalakan tombol panggil di dinding lantai
  const wallBtn = document.getElementById(`wall-btn-${from}`);
  if (wallBtn) wallBtn.classList.add('active');

  updateStatsDisplay();

  // Jika simulasi aktif, trigger auto-dispatcher untuk melayani penumpang
  if (!isProcessing && !isPaused) {
    dispatchElevator();
  }
}

function checkPassengerBoardingAndExiting() {
  const { floor, isDoorOpen } = parseState(currentState);
  if (!isDoorOpen) return;

  const cabinInterior = document.getElementById('cabin-interior');
  const waitingLine = document.getElementById(`waiting-line-${floor}`);

  // 1. Penumpang turun di lantai tujuan
  const exiting = passengers.filter(p => p.state === 'RIDING' && p.toFloor === floor);
  exiting.forEach(p => {
    p.state = 'EXITING';
    if (p.elem.parentNode === cabinInterior) {
      cabinInterior.removeChild(p.elem);
    }
    if (waitingLine) {
      waitingLine.appendChild(p.elem);
      p.elem.style.transform = 'translateX(35px)';
      p.elem.style.opacity = '0';
      setTimeout(() => {
        if (p.elem.parentNode) p.elem.parentNode.removeChild(p.elem);
        const idx = passengers.indexOf(p);
        if (idx !== -1) passengers.splice(idx, 1);
      }, 500);
    }
    stats.served++;
    stats.totalWaitTime += p.waitTime;
  });

  // 2. Penumpang naik dari lantai ini jika ada kapasitas
  const currentRiders = passengers.filter(p => p.state === 'RIDING').length;
  let availableSlots = MAX_CABIN_CAPACITY - currentRiders;

  const waitingOnFloor = passengers.filter(p => p.state === 'WAITING' && p.fromFloor === floor);
  for (let i = 0; i < Math.min(availableSlots, waitingOnFloor.length); i++) {
    const p = waitingOnFloor[i];
    p.state = 'RIDING';
    if (p.elem.parentNode) p.elem.parentNode.removeChild(p.elem);
    if (cabinInterior) cabinInterior.appendChild(p.elem);
  }

  // Matikan tombol panggil jika tidak ada lagi yang menunggu di lantai ini
  const remainingWait = passengers.filter(p => p.state === 'WAITING' && p.fromFloor === floor).length;
  if (remainingWait === 0) {
    const wallBtn = document.getElementById(`wall-btn-${floor}`);
    if (wallBtn) wallBtn.classList.remove('active');
  }

  updateStatsDisplay();
}

function updateStatsDisplay() {
  const waitingCount = passengers.filter(p => p.state === 'WAITING').length;
  const ridingCount = passengers.filter(p => p.state === 'RIDING').length;

  const elServed = document.getElementById('stat-served');
  const elWaiting = document.getElementById('stat-waiting');
  const elLoad = document.getElementById('stat-load');
  const elAvgWait = document.getElementById('stat-avg-wait');
  const carCapTag = document.getElementById('car-capacity-tag');

  if (elServed) elServed.innerText = stats.served;
  if (elWaiting) elWaiting.innerText = waitingCount;
  if (elLoad) elLoad.innerText = `${ridingCount}/${MAX_CABIN_CAPACITY}`;
  if (carCapTag) carCapTag.innerText = `[${ridingCount}/${MAX_CABIN_CAPACITY}]`;

  if (elAvgWait) {
    const avg = stats.served > 0 ? (stats.totalWaitTime / stats.served).toFixed(1) : '0.0';
    elAvgWait.innerText = `${avg}s`;
  }
}

// ==================== 5. AUTO DISPATCHER ====================
async function dispatchElevator() {
  if (isProcessing || isPaused) return;

  const waitingPassengers = passengers.filter(p => p.state === 'WAITING');
  const ridingPassengers = passengers.filter(p => p.state === 'RIDING');

  if (waitingPassengers.length === 0 && ridingPassengers.length === 0) return;

  const { floor: currentFloor, isDoorOpen } = parseState(currentState);

  let targetFloor = currentFloor;
  if (ridingPassengers.length > 0) {
    targetFloor = ridingPassengers[0].toFloor;
  } else if (waitingPassengers.length > 0) {
    targetFloor = waitingPassengers[0].fromFloor;
  }

  isProcessing = true;

  try {
    if (isDoorOpen) {
      executeTransition('CLOSE');
      await new Promise(r => setTimeout(r, 800 / simSpeed));
    }

    if (targetFloor !== currentFloor) {
      executeTransition(`GO_${targetFloor}`);
      await new Promise(r => setTimeout(r, 1000 / simSpeed));
    }

    executeTransition('OPEN');
    await new Promise(r => setTimeout(r, 900 / simSpeed));

    executeTransition('CLOSE');
    await new Promise(r => setTimeout(r, 800 / simSpeed));
  } finally {
    isProcessing = false;
  }

  if (!isPaused && (passengers.some(p => p.state === 'WAITING' || p.state === 'RIDING'))) {
    setTimeout(dispatchElevator, 300 / simSpeed);
  }
}

// ==================== 6. KONTROL SIMULASI (PLAY/PAUSE/SPEED) ====================
function togglePlayPause() {
  isPaused = !isPaused;
  const btn = document.getElementById('btn-play-pause');
  if (btn) {
    btn.innerText = isPaused ? '▶ RESUME' : 'RUN / PAUSE';
    btn.classList.toggle('paused', isPaused);
  }
  if (!isPaused) {
    dispatchElevator();
  }
}

function setSpeed(multiplier) {
  simSpeed = multiplier;
  [1, 2, 3].forEach(s => {
    const b = document.getElementById(`speed-btn-${s}`);
    if (b) {
      b.classList.toggle('active', s === multiplier);
    }
  });
}

function toggleAutoTraffic() {
  autoTrafficEnabled = !autoTrafficEnabled;
  const btn = document.getElementById('btn-auto-traffic');
  if (btn) {
    btn.classList.toggle('active', autoTrafficEnabled);
    btn.innerText = autoTrafficEnabled ? 'AUTO: ON' : 'AUTO: OFF';
  }

  if (autoTrafficEnabled) {
    trafficInterval = setInterval(() => {
      if (!isPaused && passengers.filter(p => p.state === 'WAITING').length < 6) {
        spawnPassenger();
      }
    }, 3500 / simSpeed);
  } else if (trafficInterval) {
    clearInterval(trafficInterval);
    trafficInterval = null;
  }
}

setInterval(() => {
  if (!isPaused) {
    passengers.forEach(p => {
      if (p.state === 'WAITING') {
        p.waitTime++;
      }
    });
  }
}, 1000);

// ==================== 7. PRESET STRING TESTING (DFA) ====================
async function runPreset(sequence, title = "Scenario") {
  if (isProcessing) return;
  isProcessing = true;

  const statusEl = document.getElementById('preset-status');
  const buttons = document.querySelectorAll('.mech-key, .btn-preset');
  buttons.forEach(b => b.disabled = true);

  const logBox = document.getElementById('log-box');
  if (logBox) {
    const startEntry = document.createElement('div');
    startEntry.className = 'log-entry';
    startEntry.style.color = '#ff851b';
    startEntry.innerText = `[BATCH] ${title}: (${sequence.join(' ➔ ')})`;
    logBox.appendChild(startEntry);
    logBox.scrollTop = logBox.scrollHeight;
  }

  for (let i = 0; i < sequence.length; i++) {
    const symbol = sequence[i];
    if (statusEl) {
      statusEl.innerText = `STEP [${i + 1}/${sequence.length}]: ${symbol}`;
    }

    executeTransition(symbol);
    await new Promise(resolve => setTimeout(resolve, 1100 / simSpeed));
  }

  const isAccept = DFA.acceptStates.includes(currentState);
  if (statusEl) {
    statusEl.innerText = `DONE: ${currentState} (${isAccept ? 'ACCEPT' : 'NON-ACCEPT'})`;
    statusEl.style.color = isAccept ? '#15803d' : '#b84a00';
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

  runPreset(tokens, `Custom [${tokens.join(' ')}]`);
}

// ==================== 8. SHORTCUT KEYBOARD ====================
window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;

  if (e.code === 'Space') {
    e.preventDefault();
    togglePlayPause();
  } else if (e.key === '1') {
    setSpeed(1);
  } else if (e.key === '2') {
    setSpeed(2);
  } else if (e.key === '3') {
    setSpeed(3);
  } else if (e.key.toLowerCase() === 'r') {
    resetDFA();
  } else if (e.key.toLowerCase() === 'p') {
    spawnPassenger();
  }
});

// Inisialisasi awal saat DOM siap
document.addEventListener('DOMContentLoaded', () => {
  updateUI(DFA.startState, null, DFA.startState);

  // Spawn 2 penumpang awal untuk demo
  setTimeout(() => spawnPassenger(1, 3), 500);
  setTimeout(() => spawnPassenger(2, 1), 1200);
});
