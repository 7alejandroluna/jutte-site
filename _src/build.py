import os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
API_ORIGIN = os.environ.get("JUTTE_API_ORIGIN", "https://jutte-consultas.azurewebsites.net")
AI_ORIGIN = os.environ.get("JUTTE_AI_ORIGIN", "https://eastus2-3.in.applicationinsights.azure.com")

PAGES = [
    ("index", "index", "Jutte | Seguridad de correo y Microsoft 365 en Cali",
     "Revise gratis si alguien puede suplantar el correo de su empresa. Seguridad de correo y Microsoft 365 para abogados, contadores y clínicas en Colombia."),
    ("servicios", "servicios", "Servicios y precios | Jutte",
     "Revisión de correo gratis, protección de correo y del dominio, diagnóstico y blindaje de Microsoft 365, charla antiphishing, rescate de cuenta y vigilancia mensual. Precios fijos en pesos."),
    ("nosotros", "nosotros", "Nosotros | Jutte",
     "Jutte protege el correo y Microsoft 365 de pequeñas y medianas compañías en Colombia, con explicaciones claras y acceso mínimo."),
    ("contacto", "contacto", "Contacto | Jutte",
     "Escríbanos por el formulario, WhatsApp o correo. Respondemos el mismo día hábil o el siguiente."),
    ("privacidad", "", "Política de tratamiento de datos | Jutte",
     "Cómo Jutte trata los datos personales, según la Ley 1581 de 2012."),
]

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230B3B33'/%3E"
           "%3Ccircle cx='35' cy='14' r='4.5' fill='%23fff'/%3E%3Cpath d='M35 25v19q0 9-9 9h-4' stroke='%23fff' stroke-width='7' fill='none' stroke-linecap='round'/%3E"
           "%3Cpath d='M14 58h30q4 0 4-4v-6' stroke='%238FDDBF' stroke-width='4' fill='none' stroke-linecap='round'/%3E%3C/svg%3E")

import hashlib
VER = hashlib.sha1(b"".join(open(os.path.join(os.path.dirname(SRC), "assets", f), "rb").read() for f in ("site.css", "site.js", "insights.js", "ai.js"))).hexdigest()[:8]

NAV = [("index", "./", "Inicio"), ("servicios", "servicios.html", "Servicios"), ("nosotros", "nosotros.html", "Nosotros"), ("contacto", "contacto.html", "Contacto")]

def head(name, title, desc):
    connect = " ".join(x for x in (API_ORIGIN, AI_ORIGIN) if x) or "'none'"
    csp = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; "
           f"connect-src {connect}; base-uri 'none'; form-action 'none'")
    url = "https://jutte.co/" + ("" if name == "index" else name + ".html")
    return f"""<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="no-referrer">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="es_CO">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0B3B33">
<link rel="icon" href="{FAVICON}">
<link rel="preload" href="assets/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={VER}">
<script src="assets/boot.js"></script>
<script src="assets/site.js?v={VER}" defer></script>
<script src="assets/ai.js?v={VER}" defer></script>
<script src="assets/insights.js?v={VER}" defer></script>
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
"""

def header(current):
    links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == current else ""}>{label}</a>' for key, href, label in NAV)
    return f"""<header class="site-head">
  <div class="wrap bar">
    <a class="brand" href="./" aria-label="Jutte, inicio">jutte</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menú</button>
    <nav class="menu" id="menu" aria-label="Principal">{links}<a class="pill" href="./#revisar">Revisión gratis</a></nav>
  </div>
</header>
"""

FOOTER = """<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="./" aria-label="Jutte, inicio">jutte</a>
        <p>Seguridad de correo y Microsoft 365 para empresas en Colombia. Desarmamos al atacante antes de que haga daño.</p>
      </div>
      <div>
        <h2>Servicios</h2>
        <ul>
          <li><a href="servicios.html#chequeo">Revisión de correo</a></li>
          <li><a href="servicios.html#correo">Protección de correo</a></li>
          <li><a href="servicios.html#dominio">Protección del dominio</a></li>
          <li><a href="servicios.html#diagnostico">Diagnóstico de Microsoft 365</a></li>
          <li><a href="servicios.html#blindaje">Blindaje de Microsoft 365</a></li>
          <li><a href="servicios.html#vigilancia">Plan Vigilancia</a></li>
          <li><a href="servicios.html#charla">Charla antiphishing</a></li>
          <li><a href="servicios.html#rescate">Rescate de cuenta</a></li>
          <li><a href="portafolio.pdf">Portafolio (PDF)</a></li>
        </ul>
      </div>
      <div>
        <h2>Jutte</h2>
        <ul>
          <li><a href="./">Inicio</a></li>
          <li><a href="nosotros.html">Nosotros</a></li>
          <li><a href="contacto.html">Contacto</a></li>
          <li><a href="./#revisar">Revisión gratis</a></li>
          <li><a href="privacidad.html">Tratamiento de datos</a></li>
        </ul>
      </div>
      <div>
        <h2>Contacto</h2>
        <ul>
          <li><a href="https://wa.me/573165215117" rel="noopener">WhatsApp +57 316 521 5117</a></li>
          <li><a href="mailto:contact@jutte.co">contact@jutte.co</a></li>
          <li>Cali, Valle del Cauca</li>
        </ul>
      </div>
    </div>
    <div class="foot-legal">
      <p>© 2026 Jutte. Tratamos sus datos según nuestra <a href="privacidad.html">política de tratamiento de datos</a> (Ley 1581 de 2012).</p>
    </div>
  </div>
</footer>
</body>
</html>
"""

for name, current, title, desc in PAGES:
    body = open(os.path.join(SRC, name + ".body.html"), encoding="utf-8").read()
    out = head(name, title, desc) + header(current) + "\n" + body + "\n" + FOOTER
    with open(os.path.join(ROOT, name + ".html"), "w", encoding="utf-8") as f:
        f.write(out)
    print(name, len(out))
