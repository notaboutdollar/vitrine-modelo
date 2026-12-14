/* Menu do lado aberto ou fechado. Roda antes da tela aparecer, pra ela não pular. O botão fica no vitrine.js.
   Na primeira visita: aberto na tela larga, fechado na estreita. Depois vale a última escolha, guardada neste navegador. */
(function () {
  var jeito = null;
  try { jeito = localStorage.getItem('vitrine-menu'); } catch (e) { /* navegador sem memória: fica o padrão */ }
  if (jeito ? jeito === 'aberto' : window.innerWidth >= 1200) document.documentElement.classList.add('menu-aberto');
})();
