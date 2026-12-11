/* NGULI admin: bottom navigation bar for phones. Loaded through UNFOLD["SCRIPTS"]. */
(function () {
  function init() {
  if (document.querySelector('.kw-bnav') || !document.getElementById('main')) return;
  // forms have their own sticky Save bar at the bottom
  if (/\/(add|change|password_change|delete)\/$/.test(location.pathname)) return;
  var base = '/admin/tours/';
  var items = [
    { href: '/admin/', icon: 'space_dashboard', label: 'Home', exact: true },
    { href: base + 'package/', icon: 'landscape', label: 'Tours' },
    { href: base + 'package/add/', icon: 'add', label: 'New', fab: true },
    { href: base + 'galleryphoto/', icon: 'photo_library', label: 'Photos' },
    { menu: true, icon: 'menu', label: 'Menu' }
  ];
  var path = location.pathname;
  var nav = document.createElement('nav');
  nav.className = 'kw-bnav';
  nav.setAttribute('aria-label', 'Quick navigation');
  items.forEach(function (it) {
    var el = document.createElement(it.menu ? 'button' : 'a');
    if (it.menu) {
      el.type = 'button';
      el.addEventListener('click', function () {
        var t = document.querySelector('[x-on\\:click="sidebarToggle()"]');
        if (t) t.click();
      });
    } else {
      el.href = it.href;
      var active = it.exact ? path === it.href : path.indexOf(it.href) === 0 && path.indexOf('/add/') < 0;
      if (active && !it.fab) el.className = 'on';
    }
    if (it.fab) el.className = 'fab';
    el.innerHTML = '<span class="material-symbols-outlined">' + it.icon + '</span><small>' + it.label + '</small>';
    nav.appendChild(el);
  });
  document.body.appendChild(nav);
  document.documentElement.classList.add('kw-has-bnav');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
