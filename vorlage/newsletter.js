/* Newsletter-Anmeldung: prüft die Felder, schickt sie an Brevo und zeigt die Meldung an.
   Gleiches Verhalten wie auf der Website (website_juliajunge, src/components/Anmeldung.astro).
   Ohne JavaScript öffnet sich stattdessen die Antwortseite von Brevo. */
document.querySelectorAll("form[data-newsletter]").forEach(function (form) {
  var kasten = form.closest(".newsletter");
  var fehler = kasten.querySelector(".newsletter-meldung--fehler");
  var erfolg = kasten.querySelector(".newsletter-meldung--erfolg");
  var knopf = form.querySelector('button[type="submit"]');
  var felder = Array.from(form.querySelectorAll("input[required]"));
  var standardFehler = fehler.textContent;
  form.noValidate = true; // eigene Hinweise statt der Sprechblasen des Browsers

  function pruefen(feld) {
    var ok = feld.validity.valid;
    form.querySelector("#" + feld.id + "-fehler").textContent = ok ? "" :
      feld.validity.valueMissing ? "Dieses Feld darf nicht leer sein." : "Bitte prüf deine E-Mail-Adresse.";
    feld.setAttribute("aria-invalid", ok ? "false" : "true");
    return ok;
  }
  felder.forEach(function (feld) { feld.addEventListener("change", function () { pruefen(feld); }); });

  form.addEventListener("submit", function (ereignis) {
    ereignis.preventDefault();
    var falsch = felder.filter(function (feld) { return !pruefen(feld); });
    if (falsch.length) { falsch[0].focus(); return; }

    knopf.disabled = true;
    fehler.hidden = erfolg.hidden = true;
    fetch(form.action + "?isAjax=1", { method: "POST", body: new FormData(form) })
      .then(function (antwort) { return antwort.json(); })
      .then(function (daten) {
        if (daten.success) {
          form.reset();
          erfolg.hidden = false;
        } else {
          fehler.textContent = daten.message || standardFehler;
          fehler.hidden = false;
        }
      })
      .catch(function () {
        fehler.textContent = standardFehler;
        fehler.hidden = false;
      })
      .then(function () {
        knopf.disabled = false;
        kasten.scrollIntoView({ behavior: "smooth", block: "start" });
      });
  });
});
