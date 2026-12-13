/* Ce qui bouge dans le gabarit d'auroraapp.ca (12/12/2026, la refonte du site) : le menu ☰ du téléphone, sur la page
   d'une application la section où l'on est soulignée dans sa barre, et le bouton « Remonter en haut » (13/12/2026). Le
   choix de la langue reste dans le code de chaque page (ses boutons FR et EN sont dans la barre du haut). */
(function () {
  // Le menu du téléphone : le bouton ☰ ouvre et ferme la liste ; un lien choisi la referme.
  var bouton = document.querySelector('.site-menu');
  var tiroir = document.getElementById('site-tiroir');
  if (bouton && tiroir) {
    var fermer = function () {
      tiroir.classList.remove('ouvert');
      bouton.setAttribute('aria-expanded', 'false');
    };
    bouton.addEventListener('click', function () {
      bouton.setAttribute('aria-expanded', String(tiroir.classList.toggle('ouvert')));
    });
    tiroir.addEventListener('click', function (e) { if (e.target.closest('a')) { fermer(); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { fermer(); } });
  }

  // La barre d'une application.
  var nav = document.querySelector('.app-barre nav');
  if (!nav) { return; }

  // Des liens cachés au bout de la barre : un fondu du côté où il en reste, pour qu'on devine qu'elle glisse.
  function bouts() {
    var reste = nav.scrollWidth - nav.clientWidth - nav.scrollLeft;
    nav.classList.toggle('site-suite-a-droite', reste > 1);
    nav.classList.toggle('site-suite-a-gauche', nav.scrollLeft > 1);
  }
  nav.addEventListener('scroll', bouts, { passive: true });
  window.addEventListener('resize', bouts);
  bouts();

  // Une page à part (les versions) : son lien souligné, glissé à la vue si la barre est trop étroite.
  var ici = nav.querySelector('a.site-ici');
  if (ici && nav.scrollWidth > nav.clientWidth) { nav.scrollLeft = ici.offsetLeft + ici.offsetWidth - nav.clientWidth; bouts(); }

  // La section où l'on est, soulignée : la dernière dont le haut est passé sous la barre.
  var liens = Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]'));
  var sections = liens.map(function (lien) { return document.getElementById(lien.getAttribute('href').slice(1)); });
  if (!liens.length) { return; }
  var attendu = false;
  var avant = -1;
  function suivre() {
    attendu = false;
    var courant = -1;
    var plusBas = -Infinity;
    sections.forEach(function (section, i) {
      if (!section) { return; }
      var haut = section.getBoundingClientRect().top;
      if (haut <= 90 && haut > plusBas) { plusBas = haut; courant = i; }
    });
    liens.forEach(function (lien, i) { lien.classList.toggle('site-ici', i === courant); });
    // Quand la barre est trop étroite pour tous ses liens, celui de la section où l'on est glisse à la vue.
    if (courant !== avant && courant >= 0 && nav.scrollWidth > nav.clientWidth) {
      var lien = liens[courant];
      if (lien.offsetLeft < nav.scrollLeft) {
        nav.scrollLeft = lien.offsetLeft;
      } else if (lien.offsetLeft + lien.offsetWidth > nav.scrollLeft + nav.clientWidth) {
        nav.scrollLeft = lien.offsetLeft + lien.offsetWidth - nav.clientWidth;
      }
    }
    avant = courant;
  }
  window.addEventListener('scroll', function () {
    if (!attendu) { attendu = true; requestAnimationFrame(suivre); }
  }, { passive: true });
  suivre();
})();

/* Le bouton « Remonter en haut », sur toutes les pages : il n'apparaît qu'après un écran et demi de défilement, donc
   jamais sur une page courte. */
(function () {
  var bouton = document.createElement('button');
  bouton.type = 'button';
  bouton.className = 'site-remonter';
  bouton.innerHTML =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>' +
    '<span class="site-cache"><span class="fr">Remonter en haut</span><span class="en">Back to top</span></span>';
  document.body.appendChild(bouton);

  bouton.addEventListener('click', function () {
    var doux = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: doux ? 'smooth' : 'auto' });
    // Le clavier repart du haut, lui aussi.
    var haut = document.querySelector('.site-marque');
    if (haut) { haut.focus({ preventScroll: true }); }
  });

  // La pastille « English version → » (posée par le code de la page, avant celui-ci) est dans le même coin : le bouton
  // se place au-dessus.
  var pastille = document.querySelector('body > a[lang]');
  if (pastille && getComputedStyle(pastille).position === 'fixed') { bouton.classList.add('au-dessus'); }

  var attendu = false;
  function regarder() {
    attendu = false;
    bouton.classList.toggle('visible', window.scrollY > window.innerHeight * 1.5);
  }
  window.addEventListener('scroll', function () {
    if (!attendu) { attendu = true; requestAnimationFrame(regarder); }
  }, { passive: true });
  regarder();
})();
