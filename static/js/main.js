/* ─── Navbar scroll effect ─────────────────────────────────── */
const navbar = document.querySelector('.navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 20);
  });
}

/* ─── Mobile menu toggle ────────────────────────────────────── */
const mobileToggle = document.querySelector('.nav-mobile-toggle');
const navLinks = document.querySelector('.nav-links');
if (mobileToggle && navLinks) {
  mobileToggle.addEventListener('click', () => {
    navLinks.classList.toggle('open');
    mobileToggle.textContent = navLinks.classList.contains('open') ? '✕' : '☰';
  });
  document.addEventListener('click', (e) => {
    if (!navbar.contains(e.target)) {
      navLinks.classList.remove('open');
      mobileToggle.textContent = '☰';
    }
  });
}

/* ─── Live Search ───────────────────────────────────────────── */
const searchInput = document.getElementById('nav-search-input');
const searchDropdown = document.getElementById('search-dropdown');

let searchTimeout = null;

if (searchInput && searchDropdown) {
  searchInput.addEventListener('input', (e) => {
    clearTimeout(searchTimeout);
    const q = e.target.value.trim();
    if (q.length < 2) {
      searchDropdown.classList.remove('active');
      searchDropdown.innerHTML = '';
      return;
    }
    searchTimeout = setTimeout(async () => {
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
        const data = await res.json();
        if (data.length === 0) {
          searchDropdown.innerHTML = '<div class="search-result-item"><span class="sri-title" style="color:var(--text-muted)">No results found.</span></div>';
        } else {
          searchDropdown.innerHTML = data.map(p => `
            <div class="search-result-item" onclick="location.href='/post/${p.slug}'">
              <div class="sri-title">${escapeHtml(p.title)}</div>
              <div class="sri-excerpt">${escapeHtml(p.excerpt)}</div>
            </div>
          `).join('');
        }
        searchDropdown.classList.add('active');
      } catch (err) { /* ignore */ }
    }, 280);
  });

  searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const q = searchInput.value.trim();
      if (q) window.location.href = `/search?q=${encodeURIComponent(q)}`;
    }
  });

  document.addEventListener('click', (e) => {
    if (!e.target.closest('.nav-search')) {
      searchDropdown.classList.remove('active');
    }
  });
}

function escapeHtml(text) {
  const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
  return String(text).replace(/[&<>"']/g, m => map[m]);
}

/* ─── Flash message auto-dismiss ───────────────────────────── */
document.querySelectorAll('.flash').forEach(flash => {
  setTimeout(() => fadeOut(flash), 5000);
  flash.addEventListener('click', () => fadeOut(flash));
});
function fadeOut(el) {
  el.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
  el.style.opacity = '0';
  el.style.transform = 'translateX(30px)';
  setTimeout(() => el.remove(), 400);
}

/* ─── Intersection Observer (scroll-reveal) ─────────────────── */
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.08 });

document.querySelectorAll('.post-card, .stat-card, .search-item, .comment-card').forEach(el => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(24px)';
  el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
  observer.observe(el);
});

document.addEventListener('animationend', () => {}, { once: true });

// Triggered when visible class added
const visibleStyle = document.createElement('style');
visibleStyle.textContent = '.visible { opacity: 1 !important; transform: none !important; }';
document.head.appendChild(visibleStyle);

/* ─── Delete confirmation ───────────────────────────────────── */
document.querySelectorAll('[data-confirm]').forEach(btn => {
  btn.addEventListener('click', (e) => {
    if (!confirm(btn.dataset.confirm)) e.preventDefault();
  });
});

/* ─── Typing hero animation ─────────────────────────────────── */
const typingEl = document.getElementById('hero-typed');
if (typingEl) {
  const words = ['Ideas', 'Stories', 'Insights', 'Thoughts', 'Experiences'];
  let wi = 0, ci = 0, deleting = false;
  function typeLoop() {
    const word = words[wi];
    typingEl.textContent = deleting ? word.slice(0, ci--) : word.slice(0, ci++);
    let delay = deleting ? 60 : 100;
    if (!deleting && ci > word.length) { deleting = true; delay = 1400; }
    else if (deleting && ci < 0) { deleting = false; ci = 0; wi = (wi + 1) % words.length; delay = 300; }
    setTimeout(typeLoop, delay);
  }
  typeLoop();
}

/* ─── Smooth counter animation (dashboard stats) ────────────── */
document.querySelectorAll('.stat-value[data-count]').forEach(el => {
  const target = parseInt(el.dataset.count, 10);
  let current = 0;
  const step = Math.ceil(target / 50);
  const interval = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current.toLocaleString();
    if (current >= target) clearInterval(interval);
  }, 30);
});

/* ─── Category filter (client-side) on index ────────────────── */
const filterBtns = document.querySelectorAll('.category-pill[data-filter]');
const postCards  = document.querySelectorAll('.post-card[data-category]');
filterBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    filterBtns.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const filter = btn.dataset.filter;
    postCards.forEach(card => {
      const match = filter === 'all' || card.dataset.category === filter;
      card.style.display = match ? '' : 'none';
    });
  });
});

/* ─── Quill editor word count ───────────────────────────────── */
const wordCountEl = document.getElementById('word-count');
if (wordCountEl && window.Quill) {
  document.addEventListener('quill-ready', (e) => {
    e.detail.on('text-change', () => {
      const text = e.detail.getText().trim();
      const words = text ? text.split(/\s+/).length : 0;
      wordCountEl.textContent = `${words} words`;
    });
  });
}
