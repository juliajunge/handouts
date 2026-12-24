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
