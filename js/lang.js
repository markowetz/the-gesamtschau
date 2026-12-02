// Gemeinsame Sprachumschaltung aller Seiten (seit 2026-12-02).
// Texte stehen in data-de/-en/-es/-pt/-fr/-ru an den Elementen; die Wahl wird in localStorage ('gs-lang') gemerkt.
// Seiten mit eigener Logik setzen window.onLangChange = lang => { … } (wird nach dem Umschalten aufgerufen).
const LANGS = ['de', 'en', 'es', 'pt', 'fr', 'ru'];

function applyStaticLang(lang) {
  document.documentElement.lang = lang;
  document.querySelectorAll(LANGS.map(l => '[data-' + l + ']').join(',')).forEach(el => {
    const text = el.getAttribute('data-' + lang);
    if (text !== null) el.textContent = text;
  });
  LANGS.forEach(l => {
    const btn = document.getElementById('btn-' + l);
    if (btn) btn.classList.toggle('active', l === lang);
  });
}

function setLang(lang) {
  applyStaticLang(lang);
  if (typeof window.onLangChange === 'function') window.onLangChange(lang);
  try { localStorage.setItem('gs-lang', lang); } catch (e) {}
}

function savedLang() {
  try { return localStorage.getItem('gs-lang') || 'de'; } catch (e) { return 'de'; }
}
