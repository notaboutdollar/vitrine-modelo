/* Comportamento da vitrine: menu do lado, pastas, busca, prévia, janela e visor. Sem servidor e sem gravar resposta. */
(function () {
  'use strict';
  var H = document.documentElement;
  var EMBUTIDO = H.classList.contains('embutido');
  var HOME = document.body.classList.contains('home');
  var HOVER = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var SVG = {
    x: "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M6 6l12 12M18 6L6 18' stroke='currentColor' stroke-width='2.2' stroke-linecap='round'/></svg>",
    esq: "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M15 4l-8 8 8 8' fill='none' stroke='currentColor' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/></svg>",
    dir: "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M9 4l8 8-8 8' fill='none' stroke='currentColor' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/></svg>",
    play: "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M6 4l15 8-15 8z' fill='currentColor'/></svg>"
  };

  function ehVideo(u) { return /\.(mp4|mov|webm|m4v)([?#].*)?$/i.test(u); }
  function nomeDe(u) {
    var n = u.split(/[?#]/)[0].split('/').pop();
    try { return decodeURIComponent(n); } catch (e) { return n; }
  }
  function semAcento(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }

  var visor = null, palco, vsCont, vsNome, lista = [], idx = 0;

  function montarVisor() {
    if (visor) return;
    visor = document.createElement('div');
    visor.className = 'visor';
    visor.hidden = true;
    visor.setAttribute('role', 'dialog');
    visor.setAttribute('aria-modal', 'true');
    visor.innerHTML = "<button class='vs-fechar' type='button' aria-label='fechar'>" + SVG.x + "</button>" +
      "<button class='vs-ant' type='button' aria-label='anterior'>" + SVG.esq + "</button>" +
      "<div class='vs-palco'></div>" +
      "<button class='vs-prox' type='button' aria-label='próximo'>" + SVG.dir + "</button>" +
      "<div class='vs-rodape'><span class='vs-cont'></span><span class='vs-nome'></span></div>";
    document.body.appendChild(visor);
    palco = visor.querySelector('.vs-palco');
    vsCont = visor.querySelector('.vs-cont');
    vsNome = visor.querySelector('.vs-nome');
    visor.querySelector('.vs-fechar').addEventListener('click', fecharVisor);
    visor.querySelector('.vs-ant').addEventListener('click', function () { passo(-1); });
    visor.querySelector('.vs-prox').addEventListener('click', function () { passo(1); });
    visor.addEventListener('click', function (e) { if (e.target === visor || e.target === palco) fecharVisor(); });
    var x0 = null;
    visor.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    visor.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      x0 = null;
      if (Math.abs(dx) > 40) passo(dx < 0 ? 1 : -1);
    });
  }

  function mostrar() {
    var u = lista[idx], el;
    palco.innerHTML = '';
    if (ehVideo(u)) {
      el = document.createElement('video');
      el.controls = true;
      el.autoplay = true;
      el.playsInline = true;
    } else {
      el = document.createElement('img');
      el.alt = '';
    }
    el.src = u;
    palco.appendChild(el);
    vsCont.textContent = lista.length > 1 ? (idx + 1) + ' / ' + lista.length : '';
    vsNome.textContent = nomeDe(u);
    visor.classList.toggle('so-um', lista.length < 2);
  }

  function passo(d) {
    if (lista.length < 2) return;
    idx = (idx + d + lista.length) % lista.length;
    mostrar();
  }

  function abrirVisor(l, i) {
    if (!l.length) return;
    fecharPop();
    montarVisor();
    lista = l;
    idx = i || 0;
    mostrar();
    visor.hidden = false;
    H.classList.add('trava-visor');
    visor.querySelector('.vs-fechar').focus({ preventScroll: true });
  }

  function fecharVisor() {
    if (!visor || visor.hidden) return;
    var v = palco.querySelector('video');
    if (v) v.pause();
    palco.innerHTML = '';
    visor.hidden = true;
    H.classList.remove('trava-visor');
  }

  function grupo(nome) {
    var vistos = {}, out = [];
    document.querySelectorAll('[data-grupo]').forEach(function (a) {
      if (a.getAttribute('data-grupo') !== nome || !a.getAttribute('href')) return;
      if (vistos[a.href]) return;
      vistos[a.href] = 1;
      out.push(a.href);
    });
    return out;
  }

  var janela = null, atualId = null, abertoPorPush = false, IDS = {};
  if (HOME) document.querySelectorAll('[data-id]').forEach(function (a) { IDS[a.getAttribute('data-id')] = 1; });

  function montarJanela() {
    if (janela) return;
    janela = document.createElement('div');
    janela.className = 'janela';
    janela.hidden = true;
    document.body.appendChild(janela);
  }

  function novoIframe(id) {
    if (!/^[\w-]+$/.test(id)) return;
    var velho = janela.querySelector('iframe');
    if (velho) velho.remove();
    var f = document.createElement('iframe');
    f.title = 'detalhes';
    f.src = 'p/' + id + '.html?janela';
    janela.appendChild(f);
    atualId = id;
  }

  function abrirJanela(id, push) {
    if (!/^[\w-]+$/.test(id)) return;
    fecharPop();
    montarJanela();
    novoIframe(id);
    if (push) {
      history.pushState({ janela: id }, '', '#' + id);
      abertoPorPush = true;
    }
    janela.hidden = false;
    H.classList.add('trava');
    requestAnimationFrame(function () { janela.classList.add('aberta'); });
  }

  function esconderJanela() {
    if (!janela || janela.hidden) return;
    janela.classList.remove('aberta');
    janela.hidden = true;
    var f = janela.querySelector('iframe');
    if (f) f.remove();
    atualId = null;
    abertoPorPush = false;
    H.classList.remove('trava');
  }

  function limparHash() { history.replaceState(null, '', location.pathname + location.search); }

  function fecharJanela() {
    if (!janela || janela.hidden) return;
    if (abertoPorPush) {
      abertoPorPush = false;
      history.back();
      setTimeout(function () { if (janela && !janela.hidden) { limparHash(); esconderJanela(); } }, 400);
    } else {
      limparHash();
      esconderJanela();
    }
  }

  function hash() {
    var h = location.hash.slice(1);
    try { return decodeURIComponent(h); } catch (e) { return h; }
  }

  var aberta = null, buscando = false, filtro = '';   /* 'inicio' mostra as quatro pastas de situação, uma embaixo da outra */

  function pastaDoHash() {
    var el = hash() && document.getElementById(hash()), d = el && el.closest('.dentro');
    return d ? d.id : null;
  }

  function abrirPasta(id) {
    aberta = id;
    filtro = '';
    mostrarPastas();
    fecharMais();
  }

  /* na busca, as pastas somem e ficam as fileiras que têm tudo */
  function mostrarPastas() {
    var inicio = !buscando && aberta === 'inicio';
    document.body.classList.toggle('vista-inicio', inicio);
    document.querySelectorAll('.sit').forEach(filtrar);
    document.querySelectorAll('.dentro').forEach(function (s) {
      s.hidden = buscando ? !s.classList.contains('geral') : inicio ? !s.classList.contains('sit') : s.id !== aberta;
      if (!s.hidden) s.querySelectorAll('.fileira').forEach(function (f) { if (f._atualizar) f._atualizar(); });
    });
    document.querySelectorAll('.nav a').forEach(function (a) {
      var sim = !buscando && a.getAttribute('href') === '#' + aberta;
      a.classList.toggle('ativo', sim);
      if (sim) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    document.querySelector('.abre-mais').classList.toggle('ativo', !!document.querySelector('.nav-mais .ativo'));
  }

  function irPraPasta(id) {
    limparBusca();
    if ((hash() || 'inicio') !== id) history.pushState(null, '', id === 'inicio' ? location.pathname + location.search : '#' + id);
    abrirPasta(id);
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  /* dentro da pasta, os botões de tipo mostram só vídeo, só carrossel... Se o tipo escolhido esvazia, volta pra todos */
  function filtrar(sec) {
    var lst = [].slice.call(sec.querySelectorAll('.item')), tem = {};
    lst.forEach(function (el) { var t = el.getAttribute('data-tipo'); tem[t] = (tem[t] || 0) + 1; });
    if (sec.id === aberta && filtro && !tem[filtro]) filtro = '';
    var vale = sec.id === aberta ? filtro : '';
    lst.forEach(function (el) { el.hidden = !!vale && el.getAttribute('data-tipo') !== vale; });
    sec.querySelectorAll('[data-filtro]').forEach(function (b) {
      var t = b.getAttribute('data-filtro'), n = t ? tem[t] || 0 : lst.length;
      b.hidden = !n;
      b.querySelector('span').textContent = n;
      b.setAttribute('aria-pressed', t === vale ? 'true' : 'false');
    });
  }

  /* celular: o que não cabe na barra de baixo */
  function abrirMais(sim) {
    document.querySelector('.nav').classList.toggle('com-mais', sim);
    document.querySelector('.abre-mais').setAttribute('aria-expanded', sim ? 'true' : 'false');
  }
  function fecharMais() { abrirMais(false); }

  /* menu do lado: aberto com os nomes, ou fechado só com os ícones pra sobrar espaço. O menu.js lê a escolha na próxima visita */
  function menuLado(sim) {
    var b = document.querySelector('.abre-lado'), txt = sim ? 'Fechar o menu' : 'Abrir o menu';
    document.documentElement.classList.toggle('menu-aberto', sim);
    b.setAttribute('aria-expanded', sim ? 'true' : 'false');
    b.setAttribute('aria-label', txt);
    b.title = txt;
  }

  function pedirAoPai(msg) { window.parent.postMessage(msg, '*'); }

  if (HOME) {
    window.addEventListener('popstate', sincronizar);
    window.addEventListener('hashchange', sincronizar);
    window.addEventListener('message', function (e) {
      var f = janela && janela.querySelector('iframe');
      if (!f || e.source !== f.contentWindow) return;
      var d = e.data || {};
      if (d.tipo === 'fechar') fecharJanela();
      else if (d.tipo === 'abrir' && typeof d.id === 'string') {
        if (!janela || janela.hidden) abrirJanela(d.id, true);
        else { novoIframe(d.id); history.replaceState({ janela: d.id }, '', '#' + d.id); }
      }
    });
  }

  function sincronizar() {
    var id = IDS[hash()] ? hash() : null;
    if (id) {
      if (id === atualId && janela && !janela.hidden) return;
      if (janela && !janela.hidden) novoIframe(id); else abrirJanela(id, false);
      return;
    }
    if (janela && !janela.hidden) esconderJanela();
    var p = pastaDoHash() || 'inicio';
    if (p !== aberta) abrirPasta(p);
  }

  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var t = e.target;
    if (!t.closest) return;
    var ab = t.closest('[data-abre-grupo]');
    if (ab) { e.preventDefault(); abrirVisor(grupo(ab.getAttribute('data-abre-grupo')), 0); return; }
    var g = t.closest('a[data-grupo]');
    if (g) {
      e.preventDefault();
      var l = grupo(g.getAttribute('data-grupo'));
      abrirVisor(l, Math.max(0, l.indexOf(g.href)));
      return;
    }
    if (EMBUTIDO) {
      if (t.closest('[data-fechar]')) { e.preventDefault(); pedirAoPai({ tipo: 'fechar' }); return; }
      var pc = t.closest('a[data-peca]');
      if (pc) { e.preventDefault(); pedirAoPai({ tipo: 'abrir', id: pc.getAttribute('data-peca') }); return; }
    }
    if (HOME) {
      var pa = t.closest('a[data-pasta]');
      if (pa) { e.preventDefault(); irPraPasta(pa.getAttribute('data-pasta')); return; }
      if (t.closest('a[data-inicio]')) { e.preventDefault(); irPraPasta('inicio'); return; }
      var fi = t.closest('[data-filtro]');
      if (fi) { filtro = fi.getAttribute('data-filtro'); fecharPop(); filtrar(fi.closest('.sit')); return; }
      if (t.closest('.abre-lado')) {
        var abrir = !document.documentElement.classList.contains('menu-aberto');
        document.documentElement.classList.add('menu-anda');
        menuLado(abrir);
        try { localStorage.setItem('vitrine-menu', abrir ? 'aberto' : 'fechado'); } catch (er) { /* sem memória: vale só agora */ }
        setTimeout(function () { window.dispatchEvent(new Event('resize')); }, 280);   /* as setas e as páginas das fileiras refazem a conta */
        return;
      }
      var mais = t.closest('.abre-mais'), comMais = document.querySelector('.nav').classList.contains('com-mais');
      if (mais || comMais) { abrirMais(!!mais && !comMais); if (mais) return; }
      var c = t.closest('a[data-id]');
      if (c) { e.preventDefault(); abrirJanela(c.getAttribute('data-id'), true); }
    }
  });

  document.addEventListener('keydown', function (e) {
    if (visor && !visor.hidden) {
      if (e.key === 'Escape') { e.preventDefault(); fecharVisor(); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); passo(1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); passo(-1); }
      return;
    }
    if (e.key !== 'Escape') return;
    if (EMBUTIDO) pedirAoPai({ tipo: 'fechar' });
    else if (janela && !janela.hidden) fecharJanela();
    else { fecharPop(); if (HOME) fecharMais(); }
  });

  if (!HOME) return;

  window.addEventListener('scroll', fecharPop, { passive: true });

  function prepararFileira(sec) {
    var tr = sec.querySelector('.trilho');
    var esq = sec.querySelector('.seta.esq'), dir = sec.querySelector('.seta.dir'), pag = sec.querySelector('.paginas');
    if (!tr || sec.classList.contains('grade')) return;
    var nPag = -1, pedido = false;

    function largura() {
      var cs = getComputedStyle(tr);
      return tr.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) + 8;
    }
    function atualizar() {
      pedido = false;
      var max = tr.scrollWidth - tr.clientWidth, w = largura();
      if (esq) esq.hidden = tr.scrollLeft <= 4;
      if (dir) dir.hidden = tr.scrollLeft >= max - 4;
      if (!pag || w <= 0) return;
      var n = max > 4 ? Math.ceil(max / w - 0.05) + 1 : 0;
      if (n !== nPag) {
        nPag = n;
        pag.innerHTML = n > 1 ? new Array(n + 1).join('<i></i>') : '';
      }
      var at = tr.scrollLeft >= max - 4 ? n - 1 : Math.round(tr.scrollLeft / w);
      [].forEach.call(pag.children, function (i, k) { i.classList.toggle('ativa', k === at); });
    }
    function pedir() { if (!pedido) { pedido = true; requestAnimationFrame(atualizar); } }
    function andar(lado) { fecharPop(); tr.scrollBy({ left: lado * largura(), behavior: 'smooth' }); }
    if (esq) esq.addEventListener('click', function () { andar(-1); });
    if (dir) dir.addEventListener('click', function () { andar(1); });
    tr.addEventListener('scroll', function () { pedir(); fecharPop(); }, { passive: true });
    window.addEventListener('resize', pedir);
    sec._atualizar = atualizar;
    atualizar();
  }
  document.querySelectorAll('.fileira').forEach(prepararFileira);

  menuLado(document.documentElement.classList.contains('menu-aberto'));
  abrirPasta(pastaDoHash() || 'inicio');
  if (pastaDoHash() && pastaDoHash() !== hash()) document.getElementById(hash()).scrollIntoView({ behavior: 'instant' });
  sincronizar();

  var inp = document.querySelector('.busca input');
  var nada = document.querySelector('.nada');

  function buscar() {
    fecharPop();
    var palavras = semAcento(inp.value.trim()).split(/\s+/).filter(Boolean), algum = false;
    buscando = palavras.length > 0;
    document.body.classList.toggle('buscando', buscando);
    document.querySelectorAll('.geral .fileira').forEach(function (sec) {
      var vis = 0;
      sec.querySelectorAll('.card').forEach(function (c) {
        var b = c.getAttribute('data-busca') || '';
        var ok = palavras.every(function (p) { return b.indexOf(p) >= 0; });
        c.hidden = !ok;
        if (c.parentNode.classList.contains('item')) c.parentNode.hidden = !ok;
        if (ok) vis++;
      });
      sec.hidden = vis === 0;
      if (vis) algum = true;
      var tr = sec.querySelector('.trilho');
      if (tr) tr.scrollLeft = 0;
    });
    mostrarPastas();
    if (nada) nada.hidden = !buscando || algum;
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  function limparBusca() {
    if (!inp || !inp.value) return;
    inp.value = '';
    buscar();
  }

  if (inp) {
    inp.addEventListener('input', buscar);
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && inp.value) { e.stopPropagation(); limparBusca(); }
    });
  }

  var pop = null, popTimer = null, popRoda = null;

  function fecharPop() {
    clearTimeout(popTimer);
    popTimer = null;
    clearInterval(popRoda);
    popRoda = null;
    if (!pop) return;
    var p = pop;
    pop = null;
    p.classList.remove('aberto');
    var v = p.querySelector('video');
    if (v) v.pause();
    setTimeout(function () { p.remove(); }, 260);
  }

  function listaDoCard(card) {
    var prev = card.getAttribute('data-prev'), vid = card.getAttribute('data-video');
    if (prev) return prev.split(' ').filter(Boolean);
    if (vid) return [vid];
    return [];
  }

  function abrirPop(card) {
    fecharPop();
    if (H.classList.contains('trava') || H.classList.contains('trava-visor')) return;
    var r = card.getBoundingClientRect();
    if (r.width === 0) return;
    var w = Math.min(Math.max(r.width * 1.1, 280), 340);
    var id = card.getAttribute('data-id');
    var titulo = card.querySelector('.rodape .t');
    var info = card.querySelector('.info');
    var slides = card.getAttribute('data-prev') ? card.getAttribute('data-prev').split(' ').filter(Boolean) : [];
    var video = card.getAttribute('data-video');
    var el = document.createElement('div');
    el.className = 'pop';
    el.style.width = w + 'px';
    var midia = document.createElement('div');
    midia.className = 'pop-midia';
    if (video) {
      var v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; v.src = video;
      midia.appendChild(v);
    } else if (slides.length) {
      var img = document.createElement('img');
      img.alt = ''; img.src = slides[0];
      midia.appendChild(img);
      if (slides.length > 1) {
        var k = 0;
        popRoda = setInterval(function () { k = (k + 1) % slides.length; img.src = slides[k]; }, 1200);
      }
    } else {
      var thumb = card.querySelector('.thumb');
      if (thumb && thumb.firstElementChild) midia.appendChild(thumb.firstElementChild.cloneNode(true));
    }
    el.appendChild(midia);
    var corpo = document.createElement('div');
    corpo.className = 'pop-info';
    corpo.innerHTML = "<div class='pop-bts'><button class='play' type='button' aria-label='ver em tela cheia'>" + SVG.play + "</button>" +
      "<button class='mais' type='button' aria-label='mais informações'>" + SVG.dir + "</button></div>";
    var t = document.createElement('div');
    t.className = 'pop-t';
    t.textContent = titulo ? titulo.textContent : '';
    corpo.appendChild(t);
    if (info) {
      var inf = info.cloneNode(true);
      inf.hidden = false;
      inf.className = 'pop-dados';
      corpo.appendChild(inf);
    }
    el.appendChild(corpo);
    document.body.appendChild(el);
    var h = el.offsetHeight, sx = window.scrollX, sy = window.scrollY;
    var cx = r.left + r.width / 2 + sx, cy = r.top + r.height / 2 + sy;
    var lado = document.querySelector('.nav').getBoundingClientRect(), beira = lado.height > lado.width ? lado.right + 12 : 12;   /* não cobre o menu do lado */
    var left = Math.min(Math.max(cx - w / 2, sx + beira), sx + document.documentElement.clientWidth - w - 12);
    var top = Math.max(cy - h / 2, sy + 76);
    el.style.left = left + 'px';
    el.style.top = top + 'px';
    el.addEventListener('mouseleave', fecharPop);
    el.addEventListener('click', function (e) {
      e.preventDefault();
      if (e.target.closest('.play')) { abrirVisor(listaDoCard(card), 0); return; }
      abrirJanela(id, true);
    });
    pop = el;
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (pop === el) el.classList.add('aberto'); }); });
  }

  if (HOVER) {
    document.querySelectorAll('.trilho .card').forEach(function (card) {
      card.addEventListener('mouseenter', function () {
        clearTimeout(popTimer);
        popTimer = setTimeout(function () { abrirPop(card); }, 650);
      });
      card.addEventListener('mouseleave', function (e) {
        clearTimeout(popTimer);
        if (pop && e.relatedTarget && pop.contains(e.relatedTarget)) return;
        fecharPop();
      });
    });
  }
})();
