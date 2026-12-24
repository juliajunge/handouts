/* Prompt-Kästen (Codeblöcke): Knopf zum Kopieren, nur Webansicht */
document.querySelectorAll(".inhalt pre").forEach(function (pre) {
  var knopf = document.createElement("button");
  knopf.type = "button";
  knopf.className = "knopf prompt-kopieren nur-web";
  knopf.textContent = "> Prompt kopieren";
  knopf.addEventListener("click", function () {
    navigator.clipboard.writeText(pre.innerText).then(function () {
      knopf.textContent = "Kopiert";
      setTimeout(function () { knopf.textContent = "> Prompt kopieren"; }, 2000);
    });
  });
  var kasten = document.createElement("div");
  kasten.className = "prompt-kasten";
  pre.parentNode.insertBefore(kasten, pre);
  kasten.appendChild(knopf);
  kasten.appendChild(pre);
});

/* Breite Tabellen lassen sich auf kleinen Bildschirmen seitlich schieben. Damit das auch mit der Tastatur
   geht, werden sie mit Tab erreichbar, aber nur, solange wirklich etwas übersteht. */
(function () {
  var rahmen = document.querySelectorAll(".matrix-rahmen, .tabelle-rahmen, .vergleich-rahmen, .funktionen-rahmen");
  function pruefen() {
    rahmen.forEach(function (r) {
      if (r.scrollWidth > r.clientWidth + 1) {
        r.tabIndex = 0;
        r.setAttribute("role", "group");
        r.setAttribute("aria-label", "Tabelle, seitlich verschiebbar");
      } else {
        ["tabindex", "role", "aria-label"].forEach(function (name) { r.removeAttribute(name); });
      }
    });
  }
  pruefen();
  window.addEventListener("resize", pruefen);
})();
