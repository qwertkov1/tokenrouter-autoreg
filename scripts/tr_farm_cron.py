# -*- coding: utf-8 -*-
# Cron wrapper: one TokenRouter farm attempt per run. State in bank/done.txt + bank/keys.txt
import sys, os, time, json, secrets, traceback
sys.path.insert(0, r"C:/Users/Administrator/tmp/tokenrouter")
os.chdir(r"C:/Users/Administrator/tmp/tokenrouter")
import tr_farm_loop as F
from playwright.sync_api import sync_playwright

def next_email():
    done = F.done_emails()
    for v in F.variants(count=400):
        if v not in done:
            return v
    return None

def main():
    email = next_email()
    if not email:
        print("tokenrouter farm: все варианты исчерпаны")
        return
    password = "Sb#" + secrets.token_hex(5) + "1"
    print(f"tokenrouter farm attempt: {email}")
    pw = sync_playwright().start()
    try:
        b = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
        ctx = b.contexts[0]
        pg = ctx.pages[0]
        ok = F.farm_one(pg, email, password, 0)
        if ok:
            print(f"FARM OK {email}")
        else:
            # mark as tried so we rotate, but keep note
            F.mark_done(email, password, "fail")
            print(f"FARM FAIL {email}")
    except Exception as e:
        F.mark_done(email, password, "exc:" + str(e)[:80])
        print("EXC", e)
        traceback.print_exc()
    finally:
        try: pw.stop()
        except: pass

main()
