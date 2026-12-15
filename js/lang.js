// Gemeinsame Sprachumschaltung aller Seiten (seit 2026-12-02, 17 Sprachen seit 2026-12-13, Albanisch sq).
// Texte stehen in data-<code> an den Elementen (data-de, data-en, …, data-zh-hans, data-ar); fehlt eine Sprache,
// gilt Englisch. Die Wahl wird in localStorage ('gs-lang') gemerkt. Sprachwahl = Ausklappmenü in <div class="lang-bar">.
// Seiten mit eigener Logik setzen window.onLangChange = lang => { … } (wird nach dem Umschalten aufgerufen).
const LANG_NAMES = {
  de: 'Deutsch', en: 'English', es: 'Español', pt: 'Português', fr: 'Français', ru: 'Русский',
  ja: '日本語', ko: '한국어', 'zh-hans': '简体中文', 'zh-hant': '繁體中文', yue: '粵語',
  tr: 'Türkçe', fa: 'فارسی', hi: 'हिन्दी', id: 'Bahasa Indonesia', ar: 'العربية', sq: 'Shqip',
};
const LANGS = Object.keys(LANG_NAMES);
const LANG_SHORT = { 'zh-hans': 'ZH', 'zh-hant': 'TW', yue: 'HK' };      // Anzeige im Knopf
const LANG_HTML = { 'zh-hans': 'zh-Hans', 'zh-hant': 'zh-Hant-TW', yue: 'yue-Hant-HK' };
const RTL = ['ar', 'fa'];

function langText(el, lang) {
  const t = el.getAttribute('data-' + lang);
  return t !== null ? t : el.getAttribute('data-en');
}

function applyStaticLang(lang) {
  document.documentElement.lang = LANG_HTML[lang] || lang;
  document.documentElement.dir = RTL.includes(lang) ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-de],[data-en]').forEach(el => {
    const text = langText(el, lang);
    if (text !== null) el.textContent = text;
  });
  const cur = document.querySelector('.lang-bar .lang-current');
  if (cur) cur.textContent = (LANG_SHORT[lang] || lang.toUpperCase()) + ' · ' + LANG_NAMES[lang];
  document.querySelectorAll('.lang-bar li').forEach(li =>
    li.setAttribute('aria-selected', li.dataset.lang === lang ? 'true' : 'false'));
}

function setLang(lang) {
  if (!LANG_NAMES[lang]) lang = 'de';
  applyStaticLang(lang);
  if (typeof window.onLangChange === 'function') window.onLangChange(lang);
  try { localStorage.setItem('gs-lang', lang); } catch (e) {}
}

function savedLang() {   // ?lang=ja in der Adresse hat Vorrang (Links je Sprache teilen), dann die gemerkte Wahl
  const q = new URLSearchParams(location.search).get('lang');
  if (q && LANG_NAMES[q]) return q;
  try { return localStorage.getItem('gs-lang') || 'de'; } catch (e) { return 'de'; }
}

// Ausklappmenü in jede .lang-bar bauen
function buildLangMenu() {
  document.querySelectorAll('.lang-bar').forEach(bar => {
    bar.innerHTML = '';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'lang-toggle';
    btn.setAttribute('aria-haspopup', 'listbox');
    btn.setAttribute('aria-expanded', 'false');
    btn.innerHTML = '<span class="lang-current"></span> <span class="lang-caret">▾</span>';
    const list = document.createElement('ul');
    list.setAttribute('role', 'listbox');
    list.hidden = true;
    LANGS.forEach(l => {
      const li = document.createElement('li');
      li.setAttribute('role', 'option');
      li.dataset.lang = l;
      li.tabIndex = 0;
      li.lang = LANG_HTML[l] || l;
      if (RTL.includes(l)) li.dir = 'rtl';
      li.innerHTML = '<span class="lang-code"></span><span class="lang-name"></span>';
      li.querySelector('.lang-code').textContent = LANG_SHORT[l] || l.toUpperCase();
      li.querySelector('.lang-name').textContent = LANG_NAMES[l];
      const pick = () => { close(); setLang(l); btn.focus(); };
      li.addEventListener('click', pick);
      li.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); }
        if (e.key === 'ArrowDown') { e.preventDefault(); (li.nextElementSibling || li).focus(); }
        if (e.key === 'ArrowUp') { e.preventDefault(); (li.previousElementSibling || li).focus(); }
        if (e.key === 'Escape') { close(); btn.focus(); }
      });
      list.appendChild(li);
    });
    function close() { list.hidden = true; btn.setAttribute('aria-expanded', 'false'); }
    btn.addEventListener('click', e => {
      e.stopPropagation();
      list.hidden = !list.hidden;
      btn.setAttribute('aria-expanded', String(!list.hidden));
      if (!list.hidden) (list.querySelector('[aria-selected="true"]') || list.firstChild).focus();
    });
    document.addEventListener('click', e => { if (!bar.contains(e.target)) close(); });
    bar.append(btn, list);
  });
}
buildLangMenu();
