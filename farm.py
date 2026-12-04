
import hashlib, os, time
from playwright.sync_api import sync_playwright

REF = os.environ.get("REF_CODE", "1960dcdd")
TABS = int(os.environ.get("TABS") or 3)
SHARD = os.environ.get("SHARD", "1")
RUN_FOR = int(os.environ.get("RUN_FOR") or 19800)
URL = f"https://light.lukejudges.com/?ref={REF}"

def identity(tag):
    # deterministic identity => the same fleet nodes keep running across cycles
    seed = hashlib.sha256(f"xrpl-fleet/{tag}".encode()).hexdigest()
    nid = hashlib.sha256((seed + ":nid").encode()).hexdigest()[:16]
    tok = hashlib.sha256((seed + ":tok").encode()).hexdigest()
    return nid, tok

print(f"shard {SHARD}: {TABS} stable nodes, {RUN_FOR}s", flush=True)
end = time.time() + RUN_FOR
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage",
                                      "--disable-background-timer-throttling",
                                      "--disable-renderer-backgrounding",
                                      "--disable-backgrounding-occluded-windows"])
    pages = []
    for i in range(TABS):
        tag = f"{SHARD}-{i}"
        nid, tok = identity(tag)
        ctx = browser.new_context(viewport={"width": 360, "height": 780})
        ctx.add_init_script(f"""
          localStorage.setItem('challenger_light_node_id', '{nid}');
          localStorage.setItem('challenger_light_auth_token', '{tok}');
          localStorage.setItem('challenger_light_referred_by', '{REF}');
          localStorage.setItem('challenger_light_ref_code', '{REF}');
        """)
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        pages.append(pg)
        print(f"node {tag} id={nid} -> {pg.title()}", flush=True)
        time.sleep(2)

    while time.time() < end:
        time.sleep(60)
        for i, pg in enumerate(pages):
            try:
                ok = pg.evaluate("() => localStorage.getItem('challenger_light_node_id')")
                if not ok:
                    pg.reload(wait_until="domcontentloaded", timeout=90000)
                    print(f"node {SHARD}-{i} reloaded", flush=True)
                elif i == 0:
                    print(f"node {SHARD}-0 {pg.title()}", flush=True)
            except Exception:
                try:
                    pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
                    print(f"node {SHARD}-{i} recovered", flush=True)
                except Exception as e:
                    print(f"node {SHARD}-{i} dead {type(e).__name__}", flush=True)
    browser.close()
print("shard done", flush=True)
