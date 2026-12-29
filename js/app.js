/* ============================================================
   Il nostro Natale — logica del sito
   ============================================================ */
(function () {
  'use strict';

  const C = window.CONTENUTI || {};
  const G = window.GALLERIA || { foto: [], video: [], musica: [] };

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const escapeHtml = (s) => String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  const riduciMovimento = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ------------------------------------------------------------
     TESTI
     ------------------------------------------------------------ */
  function applicaTesti() {
    const set = (id, testo) => {
      const el = document.getElementById(id);
      if (el && testo != null) el.textContent = testo;
    };

    set('hero-anno', C.dataHero || C.anno || '');
    set('hero-script', C.titoloScript || 'Il nostro');
    set('hero-grande', C.titoloGrande || 'Natale');
    set('hero-frase', C.fraseHero || '');

    const A = C.accesso || {};
    set('accesso-occhiello', A.occhiello);
    set('accesso-titolo', A.titolo);
    set('accesso-testo', A.testo);

    const nomi = $('#hero-nomi');
    if (nomi) {
      nomi.innerHTML =
        `<span>${escapeHtml(C.nomeLui || '')}</span>` +
        `<span class="hero__cuore" aria-hidden="true"><svg class="icona"><use href="#i-heart"/></svg></span>` +
        `<span>${escapeHtml(C.nomeLei || '')}</span>`;
    }

    const L = C.lettera || {};
    set('lettera-titolo', L.titolo || '');
    set('lettera-testo', L.testo || '');
    set('lettera-firma', L.firma || '');

    const GA = C.galleria || {};
    set('galleria-occhiello', GA.occhiello || '');
    set('galleria-titolo', GA.titolo || '');
    set('galleria-intro', GA.intro || '');

    const D = C.dedica || {};
    set('dedica-occhiello', D.occhiello || '');
    set('dedica-titolo', D.titolo || '');
    set('dedica-testo', D.testo || '');
    set('dedica-firma', D.firma || '');

    set('footer-firma', [C.firmaFooter, C.anno].filter(Boolean).join(' · '));
  }

  /* ------------------------------------------------------------
     GALLERIA
     ------------------------------------------------------------ */
  const elementi = []; // { tipo, src, titolo, didascalia, data, nodo }
  let listaAttiva = []; // indici visibili col filtro corrente
  let filtroCorrente = 'tutti';

  function creaElementi() {
    const foto = (G.foto || []).map((f) => Object.assign({ tipo: 'foto' }, f));
    const video = (G.video || []).map((v) => Object.assign({ tipo: 'video' }, v));
    return foto.concat(video);
  }

  function mediaCard(el) {
    const media = document.createElement('div');
    media.className = 'polaroid__media';

    if (el.tipo === 'foto') {
      const img = document.createElement('img');
      img.src = el.src;
      img.alt = el.titolo ? `${el.titolo}${el.didascalia ? ' — ' + el.didascalia : ''}` : 'Ricordo di Natale';
      img.loading = 'lazy';
      img.decoding = 'async';
      media.appendChild(img);
    } else {
      const v = document.createElement('video');
      v.src = el.src + '#t=0.1';
      v.muted = true;
      v.playsInline = true;
      v.preload = 'metadata';
      v.setAttribute('muted', '');
      v.setAttribute('playsinline', '');
      v.setAttribute('aria-label', el.titolo || 'Video');
      media.appendChild(v);
    }

    if (el.tipo === 'video') {
      const badge = document.createElement('span');
      badge.className = 'play-badge';
      badge.innerHTML = '<svg class="icona"><use href="#i-play"/></svg>';
      media.appendChild(badge);

      const tipo = document.createElement('span');
      tipo.className = 'etichetta-tipo';
      tipo.innerHTML = '<svg class="icona"><use href="#i-play"/></svg>Video';
      media.appendChild(tipo);
    }

    return media;
  }

  function costruisciGalleria() {
    const griglia = $('#griglia');
    if (!griglia) return;
    griglia.innerHTML = '';

    elementi.length = 0;
    creaElementi().forEach((el, indice) => {
      elementi.push(el);

      const cella = document.createElement('div');
      cella.className = 'cella';
      cella.dataset.tipo = el.tipo;
      cella.dataset.indice = String(indice);

      const card = document.createElement('article');
      card.className = 'polaroid';
      card.tabIndex = 0;
      card.setAttribute('role', 'button');
      card.setAttribute('aria-label', `Apri ${el.tipo === 'video' ? 'il video' : 'la foto'}: ${el.titolo || ''}`.trim());

      card.appendChild(mediaCard(el));

      const did = document.createElement('div');
      did.className = 'polaroid__didascalia';
      if (el.data) {
        const d = document.createElement('span');
        d.className = 'polaroid__data';
        d.textContent = el.data;
        did.appendChild(d);
      }
      if (el.titolo) {
        const h = document.createElement('h3');
        h.className = 'polaroid__titolo';
        h.textContent = el.titolo;
        did.appendChild(h);
      }
      if (el.didascalia) {
        const p = document.createElement('p');
        p.className = 'polaroid__testo';
        p.textContent = el.didascalia;
        did.appendChild(p);
      }
      card.appendChild(did);

      card.addEventListener('click', () => apriLightbox(indice));
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          apriLightbox(indice);
        }
      });

      cella.appendChild(card);
      griglia.appendChild(cella);
      el.nodo = cella;

      osservaCella(cella, indice);
    });

    if (!elementi.length) {
      const vuota = $('#galleria-vuota');
      if (vuota) vuota.hidden = false;
    }

    aggiornaFiltriVisibili();
    applicaFiltro(filtroCorrente, true);
  }

  function aggiornaFiltriVisibili() {
    const barra = $('.filtri');
    if (!barra) return;
    const haFoto = elementi.some((el) => el.tipo === 'foto');
    const haVideo = elementi.some((el) => el.tipo === 'video');
    const bFoto = $('.filtro[data-filtro="foto"]', barra);
    const bVideo = $('.filtro[data-filtro="video"]', barra);
    if (bFoto) bFoto.hidden = !haFoto;
    if (bVideo) bVideo.hidden = !haVideo;
    barra.hidden = !(haFoto && haVideo);
  }

  /* rivelazione progressiva delle card */
  let observerCelle = null;
  if ('IntersectionObserver' in window && !riduciMovimento) {
    observerCelle = new IntersectionObserver((voci, obs) => {
      voci.forEach((voce) => {
        if (voce.isIntersecting) {
          voce.target.classList.add('visibile');
          obs.unobserve(voce.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });
  }

  function osservaCella(cella, indice) {
    if (!observerCelle) {
      cella.classList.add('visibile');
      return;
    }
    cella.style.setProperty('--ritardo', `${(indice % 6) * 75}ms`);
    observerCelle.observe(cella);
  }

  function aggiornaListaAttiva() {
    listaAttiva = [];
    elementi.forEach((el, i) => {
      const visibile = filtroCorrente === 'tutti' || el.tipo === filtroCorrente;
      if (visibile) listaAttiva.push(i);
    });
  }

  function applicaFiltro(filtro, primoAvvio) {
    filtroCorrente = filtro;
    $$('.filtro').forEach((b) => {
      const attivo = b.dataset.filtro === filtro;
      b.classList.toggle('attivo', attivo);
      b.setAttribute('aria-pressed', attivo ? 'true' : 'false');
    });

    let visibili = 0;
    elementi.forEach((el) => {
      if (!el.nodo) return;
      const mostra = filtro === 'tutti' || el.tipo === filtro;
      el.nodo.classList.toggle('nascosto', !mostra);
      if (mostra) {
        visibili++;
        if (!primoAvvio) el.nodo.classList.add('visibile');
      }
    });

    aggiornaListaAttiva();
    const vuota = $('#galleria-vuota');
    if (vuota) vuota.hidden = visibili > 0;
  }

  function inizializzaFiltri() {
    $$('.filtro').forEach((btn) => {
      btn.addEventListener('click', () => applicaFiltro(btn.dataset.filtro || 'tutti', false));
    });
  }

  /* ------------------------------------------------------------
     LIGHTBOX
     ------------------------------------------------------------ */
  const lb = {
    root: null, media: null, data: null, titolo: null, testo: null,
    chiudi: null, prec: null, succ: null,
    posizione: 0, aperto: false, ultimoFocus: null,
  };

  function inizializzaLightbox() {
    lb.root = $('#lightbox');
    if (!lb.root) return;
    lb.media = $('#lb-media');
    lb.data = $('#lb-data');
    lb.titolo = $('#lb-titolo');
    lb.testo = $('#lb-testo');
    lb.chiudi = $('#lb-chiudi');
    lb.prec = $('#lb-prec');
    lb.succ = $('#lb-succ');

    lb.chiudi.addEventListener('click', chiudiLightbox);
    lb.prec.addEventListener('click', () => vaiLightbox(-1));
    lb.succ.addEventListener('click', () => vaiLightbox(1));
    lb.root.addEventListener('click', (e) => {
      if (e.target === lb.root) chiudiLightbox();
    });

    document.addEventListener('keydown', (e) => {
      if (!lb.aperto) return;
      if (e.key === 'Escape') { e.preventDefault(); chiudiLightbox(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); vaiLightbox(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); vaiLightbox(1); }
      else if (e.key === 'Tab') { intrappolaFocus(e); }
    });

    /* swipe */
    let inizioX = 0, inizioY = 0, traccia = false;
    lb.root.addEventListener('touchstart', (e) => {
      if (e.touches.length !== 1) return;
      const t = e.touches[0];
      inizioX = t.clientX; inizioY = t.clientY;
      traccia = !e.target.closest('video');
    }, { passive: true });
    lb.root.addEventListener('touchend', (e) => {
      if (!traccia || !e.changedTouches.length) return;
      traccia = false;
      const t = e.changedTouches[0];
      const dx = t.clientX - inizioX;
      const dy = t.clientY - inizioY;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.3) {
        vaiLightbox(dx < 0 ? 1 : -1);
      }
    }, { passive: true });
  }

  function intrappolaFocus(e) {
    const focalizzabili = $$('button:not([disabled]), video[controls], [tabindex="0"]', lb.root)
      .filter((el) => el.offsetParent !== null);
    if (!focalizzabili.length) return;
    const primo = focalizzabili[0];
    const ultimo = focalizzabili[focalizzabili.length - 1];
    if (e.shiftKey && document.activeElement === primo) {
      e.preventDefault(); ultimo.focus();
    } else if (!e.shiftKey && document.activeElement === ultimo) {
      e.preventDefault(); primo.focus();
    }
  }

  function apriLightbox(indiceElemento) {
    if (!lb.root) return;
    let pos = listaAttiva.indexOf(indiceElemento);
    if (pos === -1) {
      aggiornaListaAttiva();
      pos = listaAttiva.indexOf(indiceElemento);
      if (pos === -1) return;
    }
    lb.posizione = pos;
    lb.ultimoFocus = document.activeElement;
    lb.aperto = true;
    mostraLightbox();
    lb.root.hidden = false;
    document.body.classList.add('senza-scroll');
    lb.chiudi.focus({ preventScroll: true });
  }

  function chiudiLightbox() {
    if (!lb.root || !lb.aperto) return;
    lb.aperto = false;
    fermaVideoLightbox();
    lb.root.hidden = true;
    document.body.classList.remove('senza-scroll');
    if (lb.ultimoFocus && lb.ultimoFocus.focus) lb.ultimoFocus.focus({ preventScroll: true });
  }

  function fermaVideoLightbox() {
    const v = lb.media && lb.media.querySelector('video');
    if (v) { try { v.pause(); } catch (_) {} }
    if (lb.media) lb.media.innerHTML = '';
  }

  function vaiLightbox(passo) {
    if (!listaAttiva.length) return;
    lb.posizione = (lb.posizione + passo + listaAttiva.length) % listaAttiva.length;
    mostraLightbox();
  }

  function mostraLightbox() {
    const indice = listaAttiva[lb.posizione];
    const el = elementi[indice];
    if (!el) return;

    fermaVideoLightbox();

    if (el.tipo === 'video') {
      const v = document.createElement('video');
      v.src = el.src;
      v.controls = true;
      v.autoplay = true;
      v.playsInline = true;
      v.setAttribute('playsinline', '');
      v.setAttribute('controlsList', 'nodownload');
      v.setAttribute('aria-label', el.titolo || 'Video');
      const prova = v.play();
      if (prova && prova.catch) prova.catch(() => {});
      lb.media.appendChild(v);
    } else {
      const img = document.createElement('img');
      img.src = el.src;
      img.alt = el.titolo || 'Ricordo di Natale';
      lb.media.appendChild(img);
    }

    lb.data.textContent = el.data || '';
    lb.data.hidden = !el.data;
    lb.titolo.textContent = el.titolo || '';
    lb.titolo.hidden = !el.titolo;
    lb.testo.textContent = el.didascalia || '';
    lb.testo.hidden = !el.didascalia;

    const sola = listaAttiva.length <= 1;
    lb.prec.disabled = sola;
    lb.succ.disabled = sola;
  }

  /* ------------------------------------------------------------
     MUSICA
     ------------------------------------------------------------ */
  const musica = {
    brani: [],
    indice: 0,
    audio: null,
    player: null,
    titolo: null,
    riempimento: null,
    progresso: null,
    playlist: null,
    playlistLista: null,
    btnPlay: null,
    btnLista: null,
    btnHero: null,
    heroTesto: null,
    avviata: false,
  };

  function inizializzaMusica() {
    musica.brani = (G.musica || []).filter((b) => b && b.src);
    musica.player = $('#player');
    musica.audio = $('#audio');
    musica.titolo = $('#player-titolo');
    musica.riempimento = $('#player-riempimento');
    musica.progresso = $('#player-progresso');
    musica.playlist = $('#playlist');
    musica.playlistLista = $('#playlist-lista');
    musica.btnPlay = $('#player-play');
    musica.btnLista = $('#player-lista-btn');
    musica.btnHero = $('#btn-musica-hero');
    musica.heroTesto = $('#btn-musica-testo');

    if (!musica.brani.length || !musica.player || !musica.audio) {
      if (musica.btnHero) musica.btnHero.hidden = true;
      if (musica.player) musica.player.hidden = true;
      return;
    }

    musica.player.hidden = false;
    musica.player.classList.toggle('singolo', musica.brani.length === 1);
    document.body.classList.add('con-player');

    renderizzaPlaylist();
    caricaBrano(0, false);

    musica.btnPlay.addEventListener('click', alternaRiproduzione);
    $('#player-prev').addEventListener('click', branoPrecedente);
    $('#player-next').addEventListener('click', () => cambiaBrano(1, true));
    musica.btnLista.addEventListener('click', (e) => {
      e.stopPropagation();
      const apri = musica.playlist.hidden;
      musica.playlist.hidden = !apri;
      musica.btnLista.setAttribute('aria-expanded', apri ? 'true' : 'false');
    });

    if (musica.btnHero) {
      musica.btnHero.addEventListener('click', (e) => {
        e.stopPropagation();
        if (musica.audio.paused) suona();
        else musica.audio.pause();
      });
    }

    document.addEventListener('click', (e) => {
      if (!musica.playlist.hidden && !musica.player.contains(e.target)) {
        musica.playlist.hidden = true;
        musica.btnLista.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !musica.playlist.hidden) {
        musica.playlist.hidden = true;
        musica.btnLista.setAttribute('aria-expanded', 'false');
      }
    });

    /* eventi audio */
    musica.audio.addEventListener('play', () => {
      musica.player.classList.add('riproduzione');
      document.body.classList.add('in-riproduzione');
      aggiornaEtichette();
    });
    musica.audio.addEventListener('pause', () => {
      musica.player.classList.remove('riproduzione');
      document.body.classList.remove('in-riproduzione');
      aggiornaEtichette();
    });
    musica.audio.addEventListener('timeupdate', aggiornaProgresso);
    musica.audio.addEventListener('loadedmetadata', aggiornaProgresso);
    musica.audio.addEventListener('durationchange', aggiornaProgresso);
    musica.audio.addEventListener('ended', () => {
      if (musica.brani.length === 1) {
        musica.audio.currentTime = 0;
        suona();
      } else {
        cambiaBrano(1, true);
      }
    });
    musica.audio.addEventListener('error', () => {
      if (musica.titolo) musica.titolo.textContent = `${titoloBrano(musica.indice)} (non disponibile)`;
    });

    /* barra di avanzamento: click, trascinamento e tastiera */
    const vaiA = (clientX) => {
      const rect = musica.progresso.getBoundingClientRect();
      if (rect.width <= 0) return;
      const frazione = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
      const durata = musica.audio.duration;
      if (isFinite(durata) && durata > 0) {
        musica.audio.currentTime = frazione * durata;
        aggiornaProgresso();
      }
    };

    let trascinando = false;
    musica.progresso.addEventListener('pointerdown', (e) => {
      trascinando = true;
      if (musica.progresso.setPointerCapture) {
        try { musica.progresso.setPointerCapture(e.pointerId); } catch (_) {}
      }
      vaiA(e.clientX);
    });
    musica.progresso.addEventListener('pointermove', (e) => {
      if (trascinando) vaiA(e.clientX);
    });
    const fine = () => { trascinando = false; };
    musica.progresso.addEventListener('pointerup', fine);
    musica.progresso.addEventListener('pointercancel', fine);
    musica.progresso.addEventListener('keydown', (e) => {
      const durata = musica.audio.duration;
      if (!isFinite(durata) || durata <= 0) return;
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        musica.audio.currentTime = Math.min(durata, musica.audio.currentTime + 5);
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        musica.audio.currentTime = Math.max(0, musica.audio.currentTime - 5);
      } else if (e.key === 'Home') {
        e.preventDefault(); musica.audio.currentTime = 0;
      } else if (e.key === 'End') {
        e.preventDefault(); musica.audio.currentTime = durata;
      }
    });

    /* Media Session (controlli nella schermata di blocco) */
    if ('mediaSession' in navigator) {
      try {
        navigator.mediaSession.setActionHandler('play', suona);
        navigator.mediaSession.setActionHandler('pause', () => musica.audio.pause());
        navigator.mediaSession.setActionHandler('previoustrack', branoPrecedente);
        navigator.mediaSession.setActionHandler('nexttrack', () => cambiaBrano(1, true));
      } catch (_) {}
    }

    /* autoplay al primo gesto dell'utente (i controlli del player e
       l'invito nell'hero gestiscono la riproduzione da soli) */
    if (C.autoplayMusica !== false) {
      const pulisci = () => {
        ['pointerdown', 'keydown', 'touchstart'].forEach((ev) =>
          document.removeEventListener(ev, sblocca, true));
      };
      const sblocca = (ev) => {
        const t = ev && ev.target;
        if (t && t.closest && t.closest('#player, #btn-musica-hero, #lightbox')) return;
        pulisci();
        if (!musica.avviata && musica.audio.paused) {
          const p = suona();
          if (p && p.catch) p.catch(() => {});
        }
      };
      ['pointerdown', 'keydown', 'touchstart'].forEach((ev) =>
        document.addEventListener(ev, sblocca, { capture: true, passive: true }));
    }
  }

  function titoloBrano(i) {
    const b = musica.brani[i];
    if (!b) return '—';
    return b.artista ? `${b.titolo} — ${b.artista}` : (b.titolo || 'Brano');
  }

  function renderizzaPlaylist() {
    if (!musica.playlistLista) return;
    musica.playlistLista.innerHTML = '';
    musica.brani.forEach((b, i) => {
      const li = document.createElement('li');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'playlist__voce';
      btn.dataset.indice = String(i);
      const num = document.createElement('span');
      num.className = 'playlist__numero';
      num.textContent = String(i + 1).padStart(2, '0');
      const nome = document.createElement('span');
      nome.className = 'playlist__nome';
      nome.textContent = b.artista ? `${b.titolo} — ${b.artista}` : (b.titolo || 'Brano');
      btn.appendChild(num);
      btn.appendChild(nome);
      btn.addEventListener('click', () => {
        caricaBrano(i, true);
        musica.playlist.hidden = true;
        musica.btnLista.setAttribute('aria-expanded', 'false');
      });
      li.appendChild(btn);
      musica.playlistLista.appendChild(li);
    });
    evidenziaPlaylist();
  }

  function evidenziaPlaylist() {
    if (!musica.playlistLista) return;
    $$('.playlist__voce', musica.playlistLista).forEach((b) => {
      b.classList.toggle('attiva', Number(b.dataset.indice) === musica.indice);
    });
  }

  function caricaBrano(i, riproduci) {
    if (!musica.brani.length) return;
    musica.indice = (i + musica.brani.length) % musica.brani.length;
    const b = musica.brani[musica.indice];
    musica.audio.src = b.src;
    musica.audio.loop = musica.brani.length === 1;
    if (musica.titolo) musica.titolo.textContent = titoloBrano(musica.indice);
    if (musica.riempimento) musica.riempimento.style.width = '0%';
    if (musica.progresso) musica.progresso.setAttribute('aria-valuenow', '0');
    evidenziaPlaylist();
    aggiornaMediaSession(b);
    if (riproduci) {
      musica.audio.load();
      suona();
    }
  }

  function aggiornaMediaSession(b) {
    if (!('mediaSession' in navigator) || !window.MediaMetadata || !b) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: b.titolo || 'Brano',
        artist: b.artista || (C.nomeLui && C.nomeLei ? `${C.nomeLui} & ${C.nomeLei}` : 'Il nostro Natale'),
        album: C.anno || 'Il nostro Natale',
      });
    } catch (_) {}
  }

  function suona() {
    if (!musica.brani.length || !musica.audio) return Promise.resolve();
    const p = musica.audio.play();
    musica.avviata = true;
    if (p && p.catch) p.catch(() => {});
    return p;
  }

  function alternaRiproduzione() {
    if (!musica.brani.length) return;
    if (musica.audio.paused) suona();
    else musica.audio.pause();
  }

  function branoPrecedente() {
    if (!musica.brani.length) return;
    if (musica.audio.currentTime > 3) {
      musica.audio.currentTime = 0;
      suona();
    } else {
      cambiaBrano(-1, true);
    }
  }

  function cambiaBrano(passo, riproduci) {
    if (!musica.brani.length) return;
    caricaBrano(musica.indice + passo, riproduci);
  }

  function aggiornaProgresso() {
    const a = musica.audio;
    if (!a) return;
    const durata = a.duration;
    let frazione = 0;
    if (isFinite(durata) && durata > 0) frazione = Math.min(1, Math.max(0, a.currentTime / durata));
    if (musica.riempimento) musica.riempimento.style.width = `${(frazione * 100).toFixed(2)}%`;
    if (musica.progresso) musica.progresso.setAttribute('aria-valuenow', String(Math.round(frazione * 100)));
  }

  function aggiornaEtichette() {
    const inCorso = musica.audio && !musica.audio.paused;
    if (musica.btnPlay) musica.btnPlay.setAttribute('aria-label', inCorso ? 'Metti in pausa' : 'Riproduci');
    if (musica.heroTesto) musica.heroTesto.textContent = inCorso ? 'Musica accesa' : 'Accendi la musica';
  }

  /* ------------------------------------------------------------
     NEVE
     ------------------------------------------------------------ */
  function inizializzaNeve() {
    if (C.mostraNeve === false || riduciMovimento) return;
    const canvas = $('#neve');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let larghezza = 0, altezza = 0, dpr = 1;
    let fiocchi = [];
    let raf = null;
    let ultimo = 0;

    function creaFiocco(casuale) {
      return {
        x: Math.random() * larghezza,
        y: casuale ? Math.random() * altezza : -10 - Math.random() * 40,
        r: 0.7 + Math.random() * 2.2,
        vy: 16 + Math.random() * 34,
        vx: -6 + Math.random() * 12,
        fase: Math.random() * Math.PI * 2,
        oscillazione: 8 + Math.random() * 18,
        alpha: 0.25 + Math.random() * 0.5,
      };
    }

    function ridimensiona() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      larghezza = window.innerWidth;
      altezza = window.innerHeight;
      canvas.width = Math.round(larghezza * dpr);
      canvas.height = Math.round(altezza * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const quanti = Math.max(24, Math.min(85, Math.round(larghezza / 18)));
      fiocchi = Array.from({ length: quanti }, () => creaFiocco(true));
    }

    function disegna(tempo) {
      const dt = ultimo ? Math.min(0.05, (tempo - ultimo) / 1000) : 0.016;
      ultimo = tempo;
      ctx.clearRect(0, 0, larghezza, altezza);
      ctx.fillStyle = '#ffffff';

      for (let i = 0; i < fiocchi.length; i++) {
        const f = fiocchi[i];
        f.fase += dt * 0.7;
        f.y += f.vy * dt;
        f.x += (f.vx + Math.sin(f.fase) * f.oscillazione) * dt;

        if (f.y > altezza + 12) {
          fiocchi[i] = creaFiocco(false);
          fiocchi[i].x = Math.random() * larghezza;
          continue;
        }
        if (f.x < -20) f.x = larghezza + 15;
        if (f.x > larghezza + 20) f.x = -15;

        ctx.globalAlpha = f.alpha;
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      raf = requestAnimationFrame(disegna);
    }

    function avvia() {
      if (raf == null) {
        ultimo = 0;
        raf = requestAnimationFrame(disegna);
      }
    }

    function ferma() {
      if (raf != null) { cancelAnimationFrame(raf); raf = null; }
    }

    ridimensiona();
    avvia();

    let attesa = null;
    window.addEventListener('resize', () => {
      clearTimeout(attesa);
      attesa = setTimeout(ridimensiona, 150);
    });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) ferma(); else avvia();
    });
  }

  /* ------------------------------------------------------------
     RIVELAZIONE SEZIONI
     ------------------------------------------------------------ */
  function inizializzaRivelazioni() {
    const nodi = $$('.rivelare');
    if (!nodi.length) return;
    if (!('IntersectionObserver' in window) || riduciMovimento) {
      nodi.forEach((n) => n.classList.add('visibile'));
      return;
    }
    const obs = new IntersectionObserver((voci, o) => {
      voci.forEach((voce) => {
        if (voce.isIntersecting) {
          voce.target.classList.add('visibile');
          o.unobserve(voce.target);
        }
      });
    }, { threshold: 0.14, rootMargin: '0px 0px -40px 0px' });
    nodi.forEach((n) => obs.observe(n));
  }

  /* ------------------------------------------------------------
     ACCESSO — cancello d'ingresso con la data speciale
     ------------------------------------------------------------ */
  const CHIAVE_ACCESSO = 'natale-accesso-ok';
  let sitoAvviato = false;

  function normalizzaCodice(valore) {
    const cifre = String(valore == null ? '' : valore).replace(/\D/g, '');
    if (cifre.length === 8) {
      return cifre.slice(0, 2) + '/' + cifre.slice(2, 4) + '/' + cifre.slice(4);
    }
    return String(valore == null ? '' : valore).trim();
  }

  function formattaData(cifre) {
    if (cifre.length <= 2) return cifre;
    if (cifre.length <= 4) return cifre.slice(0, 2) + '/' + cifre.slice(2);
    return cifre.slice(0, 2) + '/' + cifre.slice(2, 4) + '/' + cifre.slice(4);
  }

  function soloCifre(valore) {
    return String(valore == null ? '' : valore).replace(/\D/g, '').slice(0, 8);
  }

  function inizializzaAccesso() {
    const A = C.accesso || {};
    const codiceGiusto = normalizzaCodice(A.codice);
    const attivo = A.attivo !== false && codiceGiusto !== '';
    const html = document.documentElement;
    const overlay = $('#accesso');
    const form = $('#accesso-form');
    const input = $('#accesso-codice');
    const campo = $('#accesso-campo');
    const errore = $('#accesso-errore');

    const daBloccare = [$('.hero'), $('main'), $('.footer'), $('#player'), $('#lightbox')].filter(Boolean);
    daBloccare.forEach((el) => el.setAttribute('inert', ''));

    function avviaSito() {
      if (sitoAvviato) return;
      sitoAvviato = true;
      inizializzaLightbox();
      costruisciGalleria();
      inizializzaFiltri();
      inizializzaMusica();
      inizializzaNeve();
      inizializzaRivelazioni();
    }

    if (!attivo || !overlay || !form || !input || !campo || !errore) {
      html.classList.remove('accesso-bloccato');
      daBloccare.forEach((el) => el.removeAttribute('inert'));
      if (overlay) {
        overlay.setAttribute('aria-hidden', 'true');
        overlay.hidden = true;
      }
      avviaSito();
      return;
    }

    let salvato = null;
    try { salvato = localStorage.getItem(CHIAVE_ACCESSO); } catch (e) { salvato = null; }
    if (salvato && normalizzaCodice(decodeURIComponent(salvato)) === codiceGiusto) {
      html.classList.remove('accesso-bloccato');
      daBloccare.forEach((el) => el.removeAttribute('inert'));
      overlay.setAttribute('aria-hidden', 'true');
      overlay.hidden = true;
      avviaSito();
      return;
    }

    /* Da qui in poi il sito resta bloccato finché non si inserisce la data. */
    overlay.hidden = false;
    html.classList.add('accesso-bloccato');
    overlay.removeAttribute('aria-hidden');

    let timerScossa = null;

    function messaggioErrore(testo) {
      errore.textContent = testo || A.errore || 'Mmm... non è questa. Riprova!';
      errore.hidden = false;
      campo.classList.remove('scossa');
      void campo.offsetWidth;
      campo.classList.add('scossa');
      clearTimeout(timerScossa);
      timerScossa = setTimeout(() => campo.classList.remove('scossa'), 500);
      input.setAttribute('aria-invalid', 'true');
    }

    function sblocca() {
      try {
        localStorage.setItem(CHIAVE_ACCESSO, encodeURIComponent(codiceGiusto));
      } catch (e) { /* niente memoria: chiederà di nuovo il codice */ }
      errore.hidden = true;
      input.removeAttribute('aria-invalid');
      input.blur();
      daBloccare.forEach((el) => el.removeAttribute('inert'));
      overlay.setAttribute('aria-hidden', 'true');
      html.classList.remove('accesso-bloccato');
      setTimeout(() => { overlay.hidden = true; }, 700);
      avviaSito();
    }

    function posDopoCifre(testo, quante) {
      let viste = 0;
      let pos = 0;
      while (pos < testo.length && viste < quante) {
        if (/\d/.test(testo[pos])) viste += 1;
        pos += 1;
      }
      return pos;
    }

    input.addEventListener('input', () => {
      const grezzo = input.value;
      const caret = input.selectionStart == null ? grezzo.length : input.selectionStart;
      const cifrePrima = grezzo.slice(0, caret).replace(/\D/g, '').length;
      const cifre = soloCifre(grezzo);
      const formattato = formattaData(cifre);

      input.value = formattato;
      const posizione = posDopoCifre(formattato, Math.min(cifrePrima, cifre.length));
      input.setSelectionRange(posizione, posizione);

      errore.hidden = true;
      input.removeAttribute('aria-invalid');

      if (cifre.length === 8) {
        if (normalizzaCodice(formattato) === codiceGiusto) sblocca();
        else messaggioErrore();
      }
    });

    input.addEventListener('keydown', (e) => {
      if (e.key !== 'Backspace') return;
      if (input.selectionStart !== input.selectionEnd) return;
      const pos = input.selectionStart;
      if (pos !== 3 && pos !== 6) return;
      e.preventDefault();
      const cifre = soloCifre(input.value);
      const indice = pos === 3 ? 1 : 3;
      const nuove = cifre.slice(0, indice) + cifre.slice(indice + 1);
      const formattato = formattaData(nuove);
      input.value = formattato;
      const nuovaPos = Math.min(formattato.length, pos - 2);
      input.setSelectionRange(nuovaPos, nuovaPos);
      errore.hidden = true;
      input.removeAttribute('aria-invalid');
    });

    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (soloCifre(input.value).length < 8) {
        messaggioErrore('Scrivi la data completa: gg/mm/aaaa.');
        input.focus();
        return;
      }
      if (normalizzaCodice(input.value) === codiceGiusto) sblocca();
      else messaggioErrore();
    });

    /* Su computer col mouse il cursore è già pronto; su iPad niente tastiera a sorpresa. */
    if (window.matchMedia && window.matchMedia('(hover: hover)').matches) {
      setTimeout(() => { if (html.classList.contains('accesso-bloccato')) input.focus(); }, 450);
    }
  }

  /* ------------------------------------------------------------
     AVVIO
     ------------------------------------------------------------ */
  function avvia() {
    applicaTesti();
    inizializzaAccesso();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', avvia);
  } else {
    avvia();
  }
})();
