document.addEventListener('DOMContentLoaded', async () => {
    const API_BASE = '/alerts';
    let polling = true;
    let pollInterval = 5000;
    let pollHandle = null;

    function fmtTs(ts) {
        try {
            const ms = Math.floor(ts * 1000);
            return new Date(ms).toLocaleString();
        } catch (e) {
            return String(ts);
        }
    }

    function scoreToSeverity(score) {
        if (score <= -0.5) return { label: 'High', cls: 'severity-high' };
        if (score <= -0.2) return { label: 'Medium', cls: 'badge' };
        return { label: 'Low', cls: 'severity-low' };
    }

    function escapeHtml(s) {
        return String(s).replace(/[&<>\"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": "&#39;" })[c]);
    }

    async function fetchAlerts() {
        try {
            const res = await fetch(API_BASE);
            if (!res.ok) throw new Error('Bad response: ' + res.status);
            const data = await res.json();
            return Array.isArray(data.alerts) ? data.alerts : [];
        } catch (err) {
            console.error('fetchAlerts failed', err);
            return [];
        }
    }

    function makeSensorHtml(s) {
        try {
            return `<div><strong>${escapeHtml(s.sensor_id || 'sensor')}</strong> · motion_count: ${s.payload?.motion_count ?? '-'} · person_count: ${s.payload?.person_count ?? '-'} · suspicious: ${s.payload?.suspicious_flag ?? '-'}</div>`;
        } catch (e) {
            return '';
        }
    }

    function renderAlerts(alerts) {
        const grid = document.getElementById('grid');
        const empty = document.getElementById('empty');
        grid.innerHTML = '';
        if (!alerts || alerts.length === 0) { empty.style.display = 'block'; return; }
        empty.style.display = 'none';

        alerts.sort((a, b) => b.timestamp - a.timestamp);

        for (const a of alerts) {
            const card = document.createElement('div');
            card.className = 'card';

            const ts = fmtTs(a.timestamp || (a.audit?.[0]?.ts ?? ''));
            const location = a.location ? `${a.location.building || ''}/${a.location.zone || ''}` : '—';

            card.innerHTML = `
                <div class="row" style="justify-content:space-between">
                    <div>
                        <div style="font-weight:800">Incident: ${escapeHtml(a.incident_id || '—')}</div>
                        <div class="meta">${escapeHtml(location)} · ${escapeHtml(ts)}</div>
                    </div>
                    <div style="text-align:right">
                        <div class="badge ${a.status === 'open' ? 'severity-high' : 'severity-low'}">${escapeHtml(a.status || 'open').toUpperCase()}</div>
                        <div style="margin-top:6px;font-size:12px;color:var(--muted)">Score: ${Number(a.anomaly?.score ?? 0).toFixed(3)}</div>
                    </div>
                </div>
                <div class="sensor-list">
                    ${(a.sensors || []).map(makeSensorHtml).join('')}
                </div>
                <div style="margin-top:8px;color:var(--muted);font-size:13px">Fused: ${escapeHtml(JSON.stringify(a.fused_features || {}, null, 0)).slice(0, 200)}${JSON.stringify(a.fused_features || {}, null, 0).length > 200 ? '...' : ''}</div>
                <div class="actions">
                    <input type="text" placeholder="Assign to (guard name)" class="assignInput" />
                    <button class="btn assignBtn">Assign</button>
                    <button class="btn secondary resolveBtn">Resolve</button>
                </div>
            `;

            const assignBtn = card.querySelector('.assignBtn');
            const resolveBtn = card.querySelector('.resolveBtn');
            const assignInput = card.querySelector('.assignInput');

            assignBtn.addEventListener('click', () => doAssign(a, assignInput.value.trim(), card));
            resolveBtn.addEventListener('click', () => doResolve(a, card));

            grid.appendChild(card);
        }
    }

    async function doAssign(alertObj, assignee, card) {
        if (!assignee) { window.alert('Please enter a name to assign'); return; }
        const badge = card.querySelector('.badge');
        badge.textContent = 'ASSIGNED';
        badge.className = 'badge';
        console.log('Assigned', alertObj.incident_id, '->', assignee);
    }

    async function doResolve(alertObj, card) {
        if (!confirm('Mark this alert as resolved?')) return;
        const badge = card.querySelector('.badge');
        badge.textContent = 'RESOLVED';
        badge.className = 'badge severity-low';
        console.log('Resolved', alertObj.incident_id);
    }

    async function runPoll() {
        const alerts = await fetchAlerts();
        renderAlerts(alerts);
    }

    document.getElementById('refresh').addEventListener('click', runPoll);
    const toggle = document.getElementById('togglePoll');
    toggle.addEventListener('click', () => {
        polling = !polling;
        toggle.textContent = polling ? 'Pause' : 'Resume';
        polling ? startPolling() : stopPolling();
    });

    function startPolling() { if (pollHandle) clearInterval(pollHandle); pollHandle = setInterval(runPoll, pollInterval); runPoll(); }
    function stopPolling() { if (pollHandle) clearInterval(pollHandle); pollHandle = null; }

    startPolling();
});
