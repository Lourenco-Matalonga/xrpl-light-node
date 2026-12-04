
import hashlib, os, time
from playwright.sync_api import sync_playwright

REF = os.environ.get("REF_CODE", "1960dcdd")
TABS = int(os.environ.get("TABS") or 3)
SHARD = os.environ.get("SHARD", "1")
RUN_FOR = int(os.environ.get("RUN_FOR") or 19800)
URL = f"https://light.lukejudges.com/?ref={REF}"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage",
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--disable-features=CalculateNativeWinOcclusion",
        "--autoplay-policy=no-user-gesture-required"]

def identity(tag):
    # fresh identity each cycle: the leaderboard credits one referral per IP,
    # so a stable fleet wastes the new runner IPs every 5h30m.
    return os.urandom(8).hex(), os.urandom(32).hex()

print(f"shard {SHARD}: {TABS} nodes, {RUN_FOR}s", flush=True)
end = time.time() + RUN_FOR
with sync_playwright() as p:
    nodes = []          # (browser, page, tag)
    for i in range(TABS):
        tag = f"{SHARD}-{i}"
        nid, tok = identity(tag)
        # one browser process per node: a tab in a shared browser is a background
        # tab and Chromium throttles it, so only the first tab ever heartbeat.
        b = p.chromium.launch(args=ARGS)
        ctx = b.new_context(viewport={"width": 360, "height": 780})
        name = "PT-" + nid[:4].upper()
        ctx.add_init_script(f"""
          localStorage.setItem('challenger_light_node_id', '{nid}');
          localStorage.setItem('challenger_light_auth_token', '{tok}');
          localStorage.setItem('challenger_light_referred_by', '{REF}');
          localStorage.setItem('challenger_light_ref_code', '{REF}');
          localStorage.setItem('challenger_light_callsign', '{NAME}');
        """)
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        nodes.append((b, pg, tag))
        print(f"node {tag} id={nid} -> {pg.title()}", flush=True)
        time.sleep(2)

    while time.time() < end:
        time.sleep(60)
        for b, pg, tag in nodes:
            try:
                if not pg.evaluate("() => localStorage.getItem('challenger_light_node_id')"):
                    pg.reload(wait_until="domcontentloaded", timeout=90000)
                    print(f"node {tag} reloaded", flush=True)
            except Exception:
                try:
                    pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
                    print(f"node {tag} recovered", flush=True)
                except Exception as e:
                    print(f"node {tag} dead {type(e).__name__}", flush=True)
        print(f"tick {SHARD}: " + " | ".join(f"{t}:{pg.title()[:28]}" for _, pg, t in nodes), flush=True)
    for b, _, _ in nodes:
        try: b.close()
        except Exception: pass
print("shard done", flush=True)
