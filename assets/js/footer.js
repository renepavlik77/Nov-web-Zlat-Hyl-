// Spoločná pätička vkladaná na každú stránku do <footer id="footer">
document.addEventListener("DOMContentLoaded", function () {
  var el = document.getElementById("footer");
  if (!el) return;

  el.innerHTML = [
    '<div class="container">',
    '  <div class="footer-grid">',
    '    <div class="footer-brand">',
    '      <a href="index.html" class="brand" style="color:#f8f4ea"><span class="brand-mark">ZH</span><span>BIO Resort<br><small style="color:#c8a24a">ZLATÝ HÝĽ</small></span></a>',
    '      <p>Rodinná BIO farma, penzión a wellness hotel v srdci Slovenského rudohoria — 16 km od Košíc. Ekologické hospodárenie od roku 2006.</p>',
    '    </div>',
    '    <div>',
    '      <h4>Navigácia</h4>',
    '      <ul>',
    '        <li><a href="index.html">Domov</a></li>',
    '        <li><a href="o-nas.html">O nás</a></li>',
    '        <li><a href="gastronomia.html">Gastronómia</a></li>',
    '        <li><a href="kontakt.html">Kontakt</a></li>',
    '      </ul>',
    '    </div>',
    '    <div>',
    '      <h4>Ubytovanie</h4>',
    '      <ul>',
    '        <li><a href="bio-farma-penzion.html">BIO Farma &amp; Penzión</a></li>',
    '        <li><a href="bio-hotel-wellness.html">BIO Hotel &amp; Wellness</a></li>',
    '        <li><a href="kontakt.html">Rezervácia</a></li>',
    '      </ul>',
    '    </div>',
    '    <div>',
    '      <h4>Kontakt</h4>',
    '      <ul>',
    '        <li><a href="mailto:info@zlatyhyl.sk">info@zlatyhyl.sk</a></li>',
    '        <li><a href="tel:+421911845006">+421 911 845 006</a></li>',
    '        <li><a href="tel:+421904777001">+421 904 777 001</a></li>',
    '        <li>Nováčany 145 · Hýľov 157</li>',
    '      </ul>',
    '    </div>',
    '  </div>',
    '  <div class="footer-bottom">',
    '    <span>&copy; <span id="current-year"></span> BIO Resort Zlatý Hýľ — nezávislý fanúšikovský web.</span>',
    '    <span><a href="gdpr.html">Ochrana osobných údajov</a> · Oficiálna stránka: <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></span>',
    '  </div>',
    '</div>'
  ].join("\n");

  var year = document.getElementById("current-year");
  if (year) year.textContent = new Date().getFullYear();
});
