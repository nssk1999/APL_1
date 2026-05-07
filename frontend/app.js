const API_BASE = 'http://127.0.0.1:8001/api';
let userId = 'Fan_' + Math.floor(Math.random() * 9000 + 1000);
let myScore = 0;
let selectedStrategy = 'aggressive';

document.getElementById('userBadge').innerText = userId;

// ── Elements ─────────────────────────────────────────────
const runsEl = document.getElementById('runsWickets');
const overEl = document.getElementById('currentOver');
const strikerEl = document.getElementById('strikerName');
const nonStrikerEl = document.getElementById('nonStrikerName');
const bowlerEl = document.getElementById('bowlerName');
const statusEl = document.getElementById('matchStatus');
const submitBtn = document.getElementById('submitDecisionBtn');
const feedbackEl = document.getElementById('decisionFeedback');
const lbListEl = document.getElementById('leaderboardList');
const myScoreEl = document.getElementById('myScore');
const pitchLabelEl = document.getElementById('pitch-label');
const streamStatusEl = document.getElementById('streamStatus');
const firebaseStatusEl = document.getElementById('firebaseStatus');
const firestoreInfoEl = document.getElementById('firestoreInfo');

// ── Bowler → Field Position Mapping ─────────────────────
// Maps bowler name + strategy chip to a fielding position key
const BOWLER_FIELD_MAP = {
    'Siraj':       { aggressive: 'slip',          defensive: 'deep_point',     balanced: 'point_back' },
    'Yash Dayal':  { aggressive: 'fine_leg_up',   defensive: 'long_on',        balanced: 'deep_square_leg' },
    'Karn Sharma': { aggressive: 'square_leg',    defensive: 'long_on_back',   balanced: 'mid_on' },
    'Maxwell':     { aggressive: 'mid_off',       defensive: 'long_off',       balanced: 'sweeper_cover' },
};

// ── Chip Strategy Selector ────────────────────────────────
document.getElementById('fieldStrategy').querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => {
        document.getElementById('fieldStrategy').querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        selectedStrategy = chip.dataset.value;
        updateUserPickMarker();
    });
});

document.getElementById('bowlerSelect').addEventListener('change', updateUserPickMarker);

// ── D3.js Cricket Field ───────────────────────────────────
const W = 300, H = 300, CX = W / 2, CY = H / 2, R = 140;

const svg = d3.select('#cricket-field')
    .attr('width', W)
    .attr('height', H);

// Tooltip
const tooltip = d3.select('body').append('div').attr('id', 'd3-tooltip');

// Background oval (grass)
svg.append('ellipse')
    .attr('cx', CX).attr('cy', CY)
    .attr('rx', R).attr('ry', R * 0.88)
    .attr('fill', 'url(#grassGrad)')
    .attr('stroke', 'rgba(255,255,255,0.25)')
    .attr('stroke-width', 2);

// Gradient definition
const defs = svg.append('defs');
const grassGrad = defs.append('radialGradient').attr('id', 'grassGrad');
grassGrad.append('stop').attr('offset', '0%').attr('stop-color', '#1a4731');
grassGrad.append('stop').attr('offset', '100%').attr('stop-color', '#0d2b1d');

// Inner circle (30 yard)
svg.append('ellipse')
    .attr('cx', CX).attr('cy', CY)
    .attr('rx', R * 0.55).attr('ry', R * 0.5)
    .attr('fill', 'none')
    .attr('stroke', 'rgba(255,255,255,0.2)')
    .attr('stroke-width', 1)
    .attr('stroke-dasharray', '4 4');

// Cricket pitch (rectangle in center)
svg.append('rect')
    .attr('x', CX - 12).attr('y', CY - 35)
    .attr('width', 24).attr('height', 70)
    .attr('rx', 3)
    .attr('fill', '#c9a96e')
    .attr('stroke', 'rgba(255,255,255,0.3)')
    .attr('stroke-width', 1);

// Wickets
[[CX, CY - 38], [CX, CY + 38]].forEach(([x, y]) => {
    [-5, 0, 5].forEach(offset => {
        svg.append('line')
            .attr('x1', x + offset).attr('y1', y - 6)
            .attr('x2', x + offset).attr('y2', y + 6)
            .attr('stroke', '#fff')
            .attr('stroke-width', 1.5);
    });
});

// ── Field Position Definitions (all 11 positions) ─────────
const ALL_FIELD_POSITIONS = {
    'deep_point':    { angle: -30, r: 0.85, name: 'Deep Point', player: 'Maxwell' },
    'long_on':       { angle: 210, r: 0.85, name: 'Long On', player: 'du Plessis' },
    'deep_mid_wicket': { angle: 150, r: 0.82, name: 'Deep Mid-Wicket', player: 'Kohli' },
    'sweeper_cover': { angle: -50, r: 0.85, name: 'Sweeper Cover', player: 'Rajat Patidar' },
    'long_off':      { angle: 230, r: 0.85, name: 'Long Off', player: 'Dinesh Karthik' },
    'deep_square_leg': { angle: 130, r: 0.85, name: 'Deep Square Leg', player: 'Cameron Green' },
    'fine_leg_up':   { angle: 110, r: 0.78, name: 'Fine Leg', player: 'Anuj Rawat' },
    'third_man_up':  { angle: -70, r: 0.78, name: 'Third Man', player: 'Tom Curran' },
    'long_on_back':  { angle: 205, r: 0.9, name: 'Long On (Deep)', player: 'du Plessis' },
    'point_back':    { angle: -25, r: 0.75, name: 'Point', player: 'Maxwell' },
    'long_off_up':   { angle: 235, r: 0.78, name: 'Long Off (Up)', player: 'Dinesh Karthik' },
    'slip':          { angle: -10, r: 0.3, name: 'Slip', player: 'Virat Kohli' },
    'mid_on':        { angle: 195, r: 0.4, name: 'Mid On', player: 'Cameron Green' },
    'mid_off':       { angle: 345, r: 0.4, name: 'Mid Off', player: 'Tom Curran' },
    'square_leg':    { angle: 140, r: 0.35, name: 'Square Leg', player: 'Anuj Rawat' },
};

function polarToXY(angleDeg, ratio) {
    const rad = (angleDeg - 90) * Math.PI / 180;
    return {
        x: CX + Math.cos(rad) * R * ratio,
        y: CY + Math.sin(rad) * R * ratio * 0.88
    };
}

// Draw all 11 fielder dots
const fielderGroup = svg.append('g').attr('id', 'fielders');

Object.entries(ALL_FIELD_POSITIONS).forEach(([key, pos]) => {
    const { x, y } = polarToXY(pos.angle, pos.r);
    const g = fielderGroup.append('g')
        .attr('class', 'fielder')
        .attr('data-key', key)
        .attr('transform', `translate(${x},${y})`)
        .style('cursor', 'grab')
        .call(
            d3.drag()
                .on('drag', function(event) {
                    d3.select(this).attr('transform', `translate(${event.x},${event.y})`);
                })
                .on('end', function(event) {
                    const key = d3.select(this).attr('data-key');
                    pitchLabelEl.innerText = `📍 You moved ${pos.name} to a custom position!`;
                })
        )
        .on('mouseover', function(event) {
            tooltip.style('display', 'block')
                .html(`<strong>${pos.name}</strong><br>${pos.player}`);
        })
        .on('mousemove', function(event) {
            tooltip
                .style('left', (event.clientX + 12) + 'px')
                .style('top', (event.clientY - 28) + 'px');
        })
        .on('mouseout', function() { tooltip.style('display', 'none'); });

    // Glow circle
    g.append('circle')
        .attr('r', 9)
        .attr('fill', 'rgba(255,165,0,0.12)')
        .attr('class', 'fielder-glow');

    // Main dot
    g.append('circle')
        .attr('r', 5)
        .attr('fill', '#f97316')
        .attr('stroke', 'rgba(255,255,255,0.5)')
        .attr('stroke-width', 1);

    // Initials label
    g.append('text')
        .attr('y', -9)
        .attr('text-anchor', 'middle')
        .attr('font-size', '7px')
        .attr('fill', 'rgba(255,255,255,0.6)')
        .text(pos.player.split(' ').map(w => w[0]).join(''));
});

// ── Captain's active position marker (orange) ────────────
const captainMarker = svg.append('g').attr('id', 'captain-marker').style('display', 'none');
captainMarker.append('circle').attr('r', 13).attr('fill', 'none').attr('stroke', '#f97316').attr('stroke-width', 2).attr('class', 'captain-ring');
captainMarker.append('circle').attr('r', 6).attr('fill', '#f97316').attr('stroke', '#fff').attr('stroke-width', 1.5);
captainMarker.append('text').attr('y', -16).attr('text-anchor', 'middle').attr('font-size', '8px').attr('fill', '#f97316').text('Captain');

// ── User's pick marker (blue) ─────────────────────────────
const userMarker = svg.append('g').attr('id', 'user-marker').style('display', 'none');
userMarker.append('circle').attr('r', 13).attr('fill', 'none').attr('stroke', '#3b82f6').attr('stroke-width', 2).attr('class', 'user-ring');
userMarker.append('circle').attr('r', 6).attr('fill', '#3b82f6').attr('stroke', '#fff').attr('stroke-width', 1.5);
userMarker.append('text').attr('y', -16).attr('text-anchor', 'middle').attr('font-size', '8px').attr('fill', '#3b82f6').text('Your Pick');

// CSS animations
const styleTag = document.createElement('style');
styleTag.textContent = `
  .captain-ring { animation: captainPulse 1.2s ease-in-out infinite; }
  @keyframes captainPulse { 0%,100% { stroke-opacity:1; } 50% { stroke-opacity:0.3; } }
  .user-ring { animation: userPulse 1.2s ease-in-out infinite; }
  @keyframes userPulse { 0%,100% { stroke-opacity:1; } 50% { stroke-opacity:0.3; } }
  .fielder:hover .fielder-glow { fill: rgba(59,130,246,0.3); }
`;
document.head.appendChild(styleTag);

// ── Highlight Captain's position (orange) ────────────────
function highlightCaptainPosition(posKey) {
    if (!posKey || !ALL_FIELD_POSITIONS[posKey]) {
        captainMarker.style('display', 'none');
        return;
    }
    const pos = ALL_FIELD_POSITIONS[posKey];
    const { x, y } = polarToXY(pos.angle, pos.r);
    captainMarker
        .style('display', null)
        .attr('transform', `translate(${x},${y})`);
    captainMarker.select('text').text(`Captain: ${pos.name}`);
}

// ── Highlight User's pick (blue) ─────────────────────────
function updateUserPickMarker() {
    const bowler = document.getElementById('bowlerSelect').value;
    const strategy = selectedStrategy;
    const posKey = BOWLER_FIELD_MAP[bowler]?.[strategy];

    if (!posKey || !ALL_FIELD_POSITIONS[posKey]) {
        userMarker.style('display', 'none');
        pitchLabelEl.innerText = '';
        return;
    }
    const pos = ALL_FIELD_POSITIONS[posKey];
    const { x, y } = polarToXY(pos.angle, pos.r);
    userMarker
        .style('display', null)
        .attr('transform', `translate(${x},${y})`);
    userMarker.select('text').text(`Your Pick: ${pos.name}`);
    pitchLabelEl.innerText = `🔵 Your pick: ${pos.name} | Change bowler or strategy to move it!`;
}


// ── SSE Stream ────────────────────────────────────────────
function startSSEStream() {
    const evtSource = new EventSource(`${API_BASE}/stream`);
    evtSource.onmessage = (e) => {
        const state = JSON.parse(e.data);
        updateUI(state);
        streamStatusEl.innerText = 'Streaming live ✓';
    };
    evtSource.onerror = () => {
        streamStatusEl.innerText = 'Reconnecting...';
    };
}

// ── Update UI ─────────────────────────────────────────────
function updateUI(state) {
    runsEl.innerText = `${state.runs}/${state.wickets}`;
    overEl.innerText = `Over ${state.over}.${state.ball}`;
    strikerEl.innerText = `${state.batsman_striker} ★`;
    nonStrikerEl.innerText = state.batsman_non_striker;
    bowlerEl.innerText = state.bowler;

    if (state.status === 'match_completed') {
        statusEl.innerText = 'Match Over';
        statusEl.style.color = '#f97316';
    } else {
        statusEl.innerText = '🔴 LIVE';
        statusEl.style.color = '#10b981';
    }

    highlightCaptainPosition(state.current_field_position);
}

// ── Firebase Status Check ─────────────────────────────────
async function checkFirebaseStatus() {
    try {
        const res = await fetch(`${API_BASE}/firebase-status`);
        const data = await res.json();
        if (data.connected) {
            firebaseStatusEl.className = 'badge badge-online';
            firebaseStatusEl.innerText = '🔥 Firebase Connected';
            firestoreInfoEl.innerText = 'Firestore streaming active!';
            firestoreInfoEl.style.color = '#10b981';
        }
    } catch (e) {}
}

// ── Leaderboard ───────────────────────────────────────────
async function fetchLeaderboard() {
    try {
        const res = await fetch(`${API_BASE}/leaderboard`);
        const data = await res.json();
        lbListEl.innerHTML = '';
        data.leaderboard.forEach((entry, i) => {
            const li = document.createElement('li');
            li.innerHTML = `<span><span class="rank">#${i+1}</span>${entry.user_id}</span><span class="pts">${entry.score} pts</span>`;
            lbListEl.appendChild(li);
            if (entry.user_id === userId) {
                myScore = entry.score;
                myScoreEl.innerText = myScore;
            }
        });
    } catch (e) {}
}

// ── Submit Decision ───────────────────────────────────────
submitBtn.addEventListener('click', async () => {
    const over = parseInt(document.getElementById('overSelect').value);
    const bowler = document.getElementById('bowlerSelect').value;
    submitBtn.disabled = true;
    submitBtn.innerText = 'Submitting...';
    feedbackEl.innerText = '';
    feedbackEl.className = 'feedback-msg';

    try {
        const res = await fetch(`${API_BASE}/decision`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: userId,
                decision_type: 'bowler_change',
                decision_value: bowler,
                over_number: over
            })
        });
        const result = await res.json();
        if (result.status === 'success') {
            const pts = result.points_awarded;
            feedbackEl.innerText = pts > 0
                ? `🎯 ${pts} pts earned! Captain chose: ${result.actual_decision}`
                : `❌ 0 pts. Captain chose: ${result.actual_decision}. Try again!`;
            feedbackEl.className = pts > 0 ? 'feedback-msg feedback-success' : 'feedback-msg feedback-error';
            myScoreEl.innerText = result.new_total;
            fetchLeaderboard();
        } else {
            feedbackEl.innerText = result.message || 'Error.';
            feedbackEl.className = 'feedback-msg feedback-error';
        }
    } catch (e) {
        feedbackEl.innerText = 'Network error.';
        feedbackEl.className = 'feedback-msg feedback-error';
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerText = 'Submit Decision';
    }
});

// ── Boot ──────────────────────────────────────────────────
startSSEStream();
checkFirebaseStatus();
fetchLeaderboard();
updateUserPickMarker(); // Show blue user pick on initial load
setInterval(fetchLeaderboard, 8000);
setInterval(checkFirebaseStatus, 10000);
