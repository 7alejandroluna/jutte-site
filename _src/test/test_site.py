import json, asyncio, subprocess, time, os
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

OUT = "/home/claude/site2/test/shots"
os.makedirs(OUT, exist_ok=True)

def ans(name, typ, datas):
    return {"Status": 0, "Answer": [{"name": name, "type": typ, "TTL": 300, "data": d} for d in datas]}
NX = {"Status": 3}
EMPTY = {"Status": 0}
DATA = {
  ("weak.com.co","MX"): ans("weak.com.co.",15,["0 weak-com-co.mail.protection.outlook.com."]),
  ("weak.com.co","TXT"): ans("weak.com.co.",16,["v=spf1 include:spf.protection.outlook.com -all"]),
  ("_dmarc.weak.com.co","TXT"): NX,
  ("mid.com.co","MX"): ans("mid.com.co.",15,["1 smtp.google.com."]),
  ("mid.com.co","TXT"): ans("mid.com.co.",16,['"v=spf1 include:_spf.google.com ~all"']),
  ("_dmarc.mid.com.co","TXT"): ans("_dmarc.mid.com.co.",16,['"v=DMARC1; p=quarantine"']),
  ("google._domainkey.mid.com.co","TXT"): ans("google._domainkey.mid.com.co.",16,['"v=DKIM1; k=rsa; p=MIIB"']),
  ("jutte.co","MX"): ans("jutte.co.",15,["0 jutte-co.mail.protection.outlook.com."]),
  ("jutte.co","TXT"): ans("jutte.co.",16,["v=spf1 include:spf.protection.outlook.com -all"]),
  ("_dmarc.jutte.co","TXT"): ans("_dmarc.jutte.co.",16,["v=DMARC1; p=reject; rua=mailto:dmarc@jutte.co"]),
  ("selector1._domainkey.jutte.co","CNAME"): ans("selector1._domainkey.jutte.co.",5,["selector1-jutte-co._domainkey.jutte.p-v1.dkim.mail.microsoft."]),
  ("noexiste.com.co","MX"): NX,
}

API_CALLS = []
RES = {"weak.com.co": ("alto", 2, "microsoft365"), "mid.com.co": ("medio", 2, "google"), "jutte.co": ("bajo", 0, "microsoft365"), "otro.co": ("bajo", 0, "otro")}
def api_mock(d):
    t = d.get("tipo")
    if t == "demo": return 200, {"ok": True, "dominio": "jutte.co", "nivel": "bajo", "puntos": 0, "plataforma": "microsoft365"}
    if t == "visita": return 200, {"ok": True}
    if t == "contacto": return 200, {"ok": True}
    if t == "revision":
        dom = d["correo"].split("@")[1]
        if dom not in RES: return 400, {"ok": False, "error": "dominio", "dominio": dom}
        n, p, pl = RES[dom]
        return 200, {"ok": True, "dominio": dom, "nivel": n, "puntos": p, "plataforma": pl, "correoEnviado": dom != "mid.com.co"}
    return 400, {"ok": False, "error": "tipo"}
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", "8765", "-d", "/home/claude/site2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            for label, vp in [("m", {"width": 390, "height": 844}), ("d", {"width": 1366, "height": 860})]:
                ctx = await b.new_context(viewport=vp, device_scale_factor=1)
                page = await ctx.new_page()
                errors = []
                page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
                page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
                popups = []
                async def handle(route):
                    url = route.request.url
                    if url.startswith("https://dns.google/resolve"):
                        q = parse_qs(urlparse(url).query); key = (q["name"][0], q["type"][0])
                        return await route.fulfill(status=200, content_type="application/json", body=json.dumps(DATA.get(key, EMPTY)), headers={"Access-Control-Allow-Origin": "*"})
                    if url.startswith("https://jutte-consultas.azurewebsites.net/api/consulta"):
                        body = route.request.post_data or "{}"
                        API_CALLS.append(body)
                        st, out = api_mock(json.loads(body))
                        return await route.fulfill(status=st, content_type="application/json", body=json.dumps(out), headers={"Access-Control-Allow-Origin": "*"})
                    if url.startswith("http://localhost:8765"):
                        return await route.continue_()
                    popups.append(url)
                    return await route.abort()
                await page.route("**/*", handle)
                for name in ["index", "servicios", "nosotros", "contacto", "privacidad"]:
                    await page.goto(f"http://localhost:8765/{name}.html")
                    await page.wait_for_timeout(400)
                    await page.screenshot(path=f"{OUT}/{label}_{name}_top.png")
                    # reveal everything for full-page shots
                    await page.evaluate("document.querySelectorAll('[data-reveal]').forEach(e=>e.classList.add('in'))")
                    await page.wait_for_timeout(1000)
                    await page.screenshot(path=f"{OUT}/{label}_{name}_full.png", full_page=True)
                    w = await page.evaluate("document.documentElement.scrollWidth")
                    if w > vp["width"]: errors.append(f"{name}: horizontal overflow {w}")
                # checker: validation
                await page.goto("http://localhost:8765/index.html")
                async def state():
                    return await page.evaluate("""() => ({msg: document.getElementById('check-msg').hidden ? null : document.getElementById('check-msg').textContent,
                      result: document.getElementById('result').hidden ? null : document.getElementById('result').innerText.slice(0, 500),
                      formHidden: document.getElementById('check').hidden})""")
                await page.click("#check-btn"); print(label, "empty:", (await state())["msg"])
                await page.fill("#c-correo", "ana@gmail.com"); await page.fill("#c-wa", "300 123 4567"); await page.click("#check-btn"); print(label, "gmail:", (await state())["msg"])
                await page.fill("#c-correo", "ana@weak.com.co"); await page.fill("#c-wa", "12"); await page.click("#check-btn"); print(label, "bad wa:", (await state())["msg"])
                await page.fill("#c-wa", "300 123 4567"); await page.click("#check-btn"); print(label, "no consent:", (await state())["msg"])
                await page.check("#check input[name=consentimiento]")
                for dom in ["weak.com.co", "mid.com.co", "jutte.co", "otro.co", "noexiste.com.co"]:
                    if await page.evaluate("document.getElementById('check').hidden"):
                        await page.click("#result button.again")
                    await page.fill("#c-correo", "ana@" + dom)
                    await page.click("#check-btn")
                    await page.wait_for_timeout(700)
                    st = await state()
                    print(label, dom, json.dumps(st, ensure_ascii=False))
                    if label == "m" and st["result"]:
                        el = await page.query_selector("#result")
                        await el.screenshot(path=f"{OUT}/m_result_{dom}.png")
                if label == "d":
                    await page.click("#result button.again") if not await page.evaluate("document.getElementById('result').hidden") else None
                    el = await page.query_selector("#revisar"); await el.screenshot(path=f"{OUT}/d_check_form.png")
                # demo button and outreach link
                await page.goto("http://localhost:8765/index.html?demo=1")
                await page.wait_for_timeout(900)
                print(label, "demo:", (await state())["result"][:160])
                await page.goto("http://localhost:8765/index.html?dominio=mid.com.co&r=c1")
                await page.wait_for_timeout(600)
                print(label, "link placeholder:", await page.eval_on_selector("#c-correo", "e => e.placeholder"))
                # contact form preselect + fallback
                await page.goto("http://localhost:8765/contacto.html?servicio=blindaje")
                print(label, "preselect:", await page.eval_on_selector("#c-servicio", "e => e.value"))
                await page.fill("#c-nombre", "Ana"); await page.fill("#c-correo", "ana@x.co"); await page.check("input[name=consentimiento]")
                await page.click("form[data-lead=contacto] button[type=submit]")
                print(label, "contact no wa:", await page.inner_text("form[data-lead=contacto] .msg"))
                await page.fill("#c-wa", "+57 300 123 4567")
                await page.click("form[data-lead=contacto] button[type=submit]")
                await page.wait_for_timeout(300)
                print(label, "contact done:", await page.inner_text(".panel .done"))
                if label == "m":
                    await page.goto("http://localhost:8765/servicios.html")
                    await page.click(".menu-btn"); await page.wait_for_timeout(200)
                    await page.screenshot(path=f"{OUT}/m_menu_open.png")
                print(label, "errors:", errors)
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()

asyncio.run(main())
print('api calls:', len(API_CALLS)); [print('  ', c[:160]) for c in API_CALLS[:6]]
