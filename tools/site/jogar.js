// Jogar em tela cheia: liga o WebMSX com a ROM do jogo dentro do #tubo e aplica o efeito de TV.
// A pagina (gerada pelo tools/mksite.py) traz data-rom no <body>.
(function () {
  'use strict';
  var body = document.body;
  var rom = body.getAttribute('data-rom');
  var tubo = document.getElementById('tubo');
  var caixa = document.getElementById('wmsx');
  var inicio = document.getElementById('inicio');
  var barra = document.getElementById('barra');
  var ajuda = document.getElementById('ajuda');
  var ligado = false;

  // preferencias guardadas entre visitas
  var pref = { crt: true, moldura: false };
  try { Object.assign(pref, JSON.parse(localStorage.getItem('msx1-scumm-tv') || '{}')); } catch (e) { /* sem storage */ }
  function aplica() {
    body.classList.toggle('crt', !!pref.crt);
    body.classList.toggle('moldura', !!pref.moldura);
    document.getElementById('b-crt').textContent = 'EFEITO TV: ' + (pref.crt ? 'LIGADO' : 'DESLIGADO');
    document.getElementById('b-moldura').textContent = 'MOLDURA: ' + (pref.moldura ? 'SIM' : 'NÃO');
    try { localStorage.setItem('msx1-scumm-tv', JSON.stringify(pref)); } catch (e) { /* sem storage */ }
    setTimeout(escala, 0);
  }

  // escala a tela do WebMSX (o canvas, com a borda do MSX) para caber no tubo, centralizada
  function escala() {
    var canvas = caixa.querySelector('canvas');
    if (!canvas || !canvas.offsetWidth) return;
    var w = canvas.offsetWidth, h = canvas.offsetHeight;
    // o tubo assume a proporcao da imagem do MSX (com a borda), o maior possivel na janela
    var k = pref.moldura ? 88 : 100;
    tubo.style.aspectRatio = w + ' / ' + h;
    tubo.style.width = 'min(' + k + 'vw, ' + (k * w / h).toFixed(2) + 'vh)';
    var r = tubo.getBoundingClientRect();
    var s = Math.min(r.width / w, r.height / h);
    // posicao do canvas dentro da caixa do WebMSX (pode haver barra de controle em volta)
    var dx = canvas.offsetLeft + w / 2 - caixa.offsetWidth / 2;
    var dy = canvas.offsetTop + h / 2 - caixa.offsetHeight / 2;
    var p = canvas.offsetParent;
    while (p && p !== caixa && caixa.contains(p)) { dx += p.offsetLeft; dy += p.offsetTop; p = p.offsetParent; }
    caixa.style.transform = 'translate(-50%, -50%) scale(' + s + ') translate(' + (-dx) + 'px,' + (-dy) + 'px)';
    document.getElementById('varredura').style.setProperty('--linha', (h * s / 208).toFixed(2) + 'px');
  }

  // chiado: um canvas pequeno com ruido novo a cada quadro
  var chiado = document.getElementById('chiado');
  var cx = chiado.getContext('2d');
  var img = cx.createImageData(chiado.width, chiado.height);
  function ruido() {
    if (pref.crt) {
      var d = img.data;
      for (var i = 0; i < d.length; i += 4) { var v = Math.random() * 255 | 0; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
      cx.putImageData(img, 0, 0);
    }
    requestAnimationFrame(ruido);
  }

  function telaCheia() {
    var el = document.documentElement;
    var f = el.requestFullscreen || el.webkitRequestFullscreen;
    if (f && !document.fullscreenElement) { try { var p = f.call(el); if (p && p.catch) p.catch(function () {}); } catch (e) { /* ok */ } }
  }

  function liga() {
    if (ligado) return;
    ligado = true;
    telaCheia();
    inicio.remove();
    var l = document.getElementById('ligar');
    l.classList.add('on');
    var s = document.createElement('script');
    s.src = '../wmsx.js';
    s.onload = function () {
      WMSX.MACHINE = 'MSX1A';
      WMSX.CARTRIDGE1_URL = rom;
      WMSX.CARTRIDGE1_FORMAT = 'ASCII16';
      WMSX.FAST_BOOT = 1;
      WMSX.SCREEN_CONTROL_BAR = 0;
      WMSX.SCREEN_CRT_PHOSPHOR = 1;
      WMSX.start();
      var n = 0, t = setInterval(function () { escala(); if (++n > 40) clearInterval(t); }, 100);
    };
    document.body.appendChild(s);
    requestAnimationFrame(ruido);
    setTimeout(function () { ajuda.style.opacity = 0; }, 6000);
  }

  inicio.addEventListener('click', liga);
  document.addEventListener('keydown', function (e) {
    if (!ligado && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); liga(); }
  });

  // barra de opcoes no topo
  var tempo;
  document.addEventListener('mousemove', function (e) {
    if (!ligado) return;
    barra.classList.add('on');
    clearTimeout(tempo);
    tempo = setTimeout(function () { if (!barra.matches(':hover')) barra.classList.remove('on'); }, 2500);
  });
  document.getElementById('b-crt').onclick = function () { pref.crt = !pref.crt; aplica(); };
  document.getElementById('b-moldura').onclick = function () { pref.moldura = !pref.moldura; aplica(); };
  document.getElementById('b-cheia').onclick = function () {
    if (document.fullscreenElement) document.exitFullscreen(); else telaCheia();
  };
  window.addEventListener('resize', escala);
  document.addEventListener('fullscreenchange', function () { setTimeout(escala, 50); });
  aplica();
})();
