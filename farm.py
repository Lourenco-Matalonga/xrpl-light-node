
import os, time, sys
from playwright.sync_api import sync_playwright

REF = os.environ.get("REF_CODE", "1960dcdd")
TABS = int(os.environ.get("TABS") or 2)
SHARD = os.environ.get("SHARD", "1")
RUN_FOR = int(os.environ.get("RUN_FOR") or 19800)   # 5h30m
URL = f"https://light.lukejudges.com/?ref={REF}"

print(f"shard {SHARD}: {TABS} tabs, {RUN_FOR}s", flush=True)
end = time.time() + RUN_FOR
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage",
                                      "--disable-background-timer-throttling",
                                      "--disable-renderer-backgrounding",
                                      "--disable-backgrounding-occluded-windows"])
    ctxs, pages = [], []
    for i in range(TABS):
        ctx = browser.new_context(viewport={"width": 380, "height": 800})
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        ctxs.append(ctx); pages.append(pg)
        print(f"tab {SHARD}-{i} opened {pg.title()}", flush=True)
        time.sleep(3)

    while time.time() < end:
        time.sleep(60)
        for i, pg in enumerate(pages):
            try:
                t = pg.title()
                alive = pg.evaluate("() => !!localStorage.getItem('challenger_light_node_id')")
                if not alive:
                    pg.reload(wait_until="domcontentloaded", timeout=90000)
                    print(f"tab {SHARD}-{i} reloaded", flush=True)
                elif i == 0:
                    print(f"tab {SHARD}-0 {t}", flush=True)
            except Exception as e:
                try:
                    pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
                    print(f"tab {SHARD}-{i} recovered: {type(e).__name__}", flush=True)
                except Exception as e2:
                    print(f"tab {SHARD}-{i} dead: {type(e2).__name__}", flush=True)
    browser.close()
print("shard done", flush=True)
