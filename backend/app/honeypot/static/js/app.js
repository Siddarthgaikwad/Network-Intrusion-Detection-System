/* CorpNet Enterprise Portal — App JS v3.0 */
'use strict';

document.addEventListener('DOMContentLoaded', () => {

  /* ── Animate stat counters ── */
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count, 10);
    const prefix = el.dataset.prefix || '';
    const suffix = el.dataset.suffix || '';
    let start = null;
    const duration = 1200;
    const step = (ts) => {
      if (!start) start = ts;
      const progress = Math.min((ts - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = prefix + Math.floor(eased * target).toLocaleString() + suffix;
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });

  /* ── Progress bars: animate width on load ── */
  document.querySelectorAll('[data-progress]').forEach(el => {
    el.style.width = '0%';
    setTimeout(() => { el.style.width = el.dataset.progress + '%'; }, 100);
  });

  /* ── Live clock ── */
  const clockEl = document.getElementById('live-clock');
  if (clockEl) {
    const tick = () => {
      const d = new Date();
      clockEl.textContent = d.toUTCString().replace('GMT', 'UTC');
    };
    tick();
    setInterval(tick, 1000);
  }

  /* ── LOGIN FORM ── */
  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    const passwordInput = document.getElementById('password');
    const pwToggle = document.getElementById('pw-toggle');
    if (pwToggle && passwordInput) {
      pwToggle.addEventListener('click', () => {
        const isText = passwordInput.type === 'text';
        passwordInput.type = isText ? 'password' : 'text';
        pwToggle.textContent = isText ? '👁' : '🙈';
      });
    }

    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = document.getElementById('login-btn');
      const errorBox = document.getElementById('login-error');
      const username = document.getElementById('username').value.trim();
      const password = document.getElementById('password').value;

      if (!username || !password) return;

      btn.disabled = true;
      btn.innerHTML = '<span class="spinner"></span> Signing in…';
      errorBox && errorBox.classList.remove('show');

      let resStatus = 401;
      let resData = {};
      try {
        const resp = await fetch('/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username, password }),
        });
        resStatus = resp.status;
        resData = await resp.json().catch(() => ({}));
      } catch (_) {}

      /* Fake 1.2–1.8s delay for realism */
      await sleep(1000 + Math.random() * 500);

      if (resStatus === 200 || resData.status === 'success') {
        btn.innerHTML = '<span class="spinner"></span> Redirecting to workspace…';
        setTimeout(() => {
          window.location.href = resData.redirect_url || '/dashboard';
        }, 600);
        return;
      }

      btn.disabled = false;
      btn.innerHTML = 'Sign In &nbsp;→';

      if (errorBox) {
        errorBox.classList.add('show');
        const errMsgEl = errorBox.querySelector('.err-msg');
        if (errMsgEl) {
          errMsgEl.textContent = `Login failed for "${username}". Invalid credentials.`;
        } else {
          errorBox.textContent = `Login failed for "${username}". Invalid credentials.`;
        }
      }
      document.getElementById('password').value = '';
      document.getElementById('password').focus();
    });
  }

  /* ── LIVE ACTIVITY FEED ── */
  const feed = document.getElementById('activity-feed');
  if (feed) {
    const events = [
      { icon: '🔑', cls: 'ti-blue',   text: 'User <strong>jsmith</strong> authenticated from 10.0.1.52',      time: 'Just now' },
      { icon: '📄', cls: 'ti-green',  text: '<strong>Q4-Finance.pdf</strong> downloaded by carol.p',           time: '1 min ago' },
      { icon: '🔒', cls: 'ti-purple', text: 'Password changed for <strong>bmartin</strong>',                   time: '2 min ago' },
      { icon: '⚙️', cls: 'ti-amber',  text: 'Config deployed to <strong>srv-prod-02</strong>',                 time: '5 min ago' },
      { icon: '👤', cls: 'ti-blue',   text: 'User <strong>temp.contractor</strong> created by admin',          time: '8 min ago' },
      { icon: '🚨', cls: 'ti-red',    text: 'Brute-force attempt detected from <strong>198.51.100.4</strong>', time: '12 min ago' },
      { icon: '📊', cls: 'ti-green',  text: 'Monthly report generated: <strong>Nov-Ops-2024.pdf</strong>',    time: '20 min ago' },
      { icon: '🔑', cls: 'ti-purple', text: 'API key rotated for <strong>webhook-integration</strong>',        time: '32 min ago' },
    ];
    let idx = 0;
    setInterval(() => {
      const ev = events[idx % events.length];
      const li = document.createElement('li');
      li.className = 'timeline-item anim-in';
      li.innerHTML = `
        <div class="timeline-icon ${ev.cls}">${ev.icon}</div>
        <div class="timeline-body">
          <div class="timeline-title">${ev.text}</div>
          <div class="timeline-time">${ev.time}</div>
        </div>`;
      feed.prepend(li);
      if (feed.children.length > 7) feed.lastElementChild.remove();
      idx++;
    }, 6000);
  }

  /* ── NOTIFICATIONS DROPDOWN ── */
  const notifBtn = document.getElementById('notif-btn');
  if (notifBtn) {
    notifBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const panel = document.getElementById('notif-panel');
      if (panel) panel.classList.toggle('open');
    });
    document.addEventListener('click', () => {
      const panel = document.getElementById('notif-panel');
      if (panel) panel.classList.remove('open');
    });
  }

  /* ── CONFIRM DANGEROUS ACTIONS ── */
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', (e) => {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  /* ── LOGOUT ── */
  document.querySelectorAll('.logout-link').forEach(el => {
    el.addEventListener('click', async (e) => {
      e.preventDefault();
      await fetch('/logout', { method: 'POST' }).catch(() => {});
      window.location.href = '/login?session=expired';
    });
  });

  /* ── SESSION TIMER (fake countdown) ── */
  const timerEl = document.getElementById('session-timer');
  if (timerEl) {
    let secs = 29 * 60 + 48;
    const fmt = (s) => `${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;
    timerEl.textContent = fmt(secs);
    setInterval(() => {
      if (secs > 0) secs--;
      timerEl.textContent = fmt(secs);
      if (secs < 300) timerEl.style.color = '#dc2626';
    }, 1000);
  }

  /* ── TOAST NOTIFICATIONS ── */
  window.showToast = (msg, type = 'info') => {
    const colors = { info: '#0f4c81', success: '#059669', warning: '#d97706', error: '#dc2626' };
    const toast = document.createElement('div');
    toast.style.cssText = `position:fixed;bottom:24px;right:24px;background:${colors[type]};
      color:#fff;padding:12px 20px;border-radius:8px;font-size:14px;font-weight:500;
      box-shadow:0 8px 24px rgba(0,0,0,.2);z-index:9999;animation:fadeSlideIn .3s ease both;
      display:flex;align-items:center;gap:10px;max-width:360px;`;
    toast.textContent = msg;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
  };

  /* ── FAKE INLINE SPARKLINE BARS ── */
  document.querySelectorAll('.sparkline').forEach(sl => {
    const heights = [30,45,25,60,40,55,35,65,45,70,55,80,60,75,65];
    const vals = Array.from({length: 15}, (_,i) => heights[i % heights.length]);
    const max = Math.max(...vals);
    vals.forEach((v, i) => {
      const bar = document.createElement('div');
      bar.className = 'bar' + (i === vals.length - 1 ? ' active' : '');
      bar.style.height = `${(v/max*100)}%`;
      sl.appendChild(bar);
    });
  });

  /* ── ACTIVE NAV STATE ── */
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar-link').forEach(a => {
    if (a.getAttribute('href') === path) a.classList.add('active');
  });

  /* ── TABLE ROW CLICK ── */
  document.querySelectorAll('[data-href]').forEach(tr => {
    tr.style.cursor = 'pointer';
    tr.addEventListener('click', () => window.location.href = tr.dataset.href);
  });
});

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
