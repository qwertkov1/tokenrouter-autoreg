import time, json
from playwright.sync_api import sync_playwright
pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
ctx = browser.contexts[0]
page = ctx.pages[0]
tok=page.evaluate("()=>localStorage.getItem('token')||localStorage.getItem('pbd_main_token')")
uid=page.evaluate("()=>localStorage.getItem('tokenRouterUserId')")
open(r"C:/Users/Administrator/tmp/tokenrouter/tr_jwt.txt","w").write(tok or "")
open(r"C:/Users/Administrator/tmp/tokenrouter/tr_uid.txt","w").write(uid or "")
print("uid",uid,"tok len",len(tok or ""))
pw.stop()
