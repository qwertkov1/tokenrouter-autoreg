# TokenRouter FULL farm: signup -> verify -> login -> API key. Fresh Chrome profile required.
import time, json, re, imaplib, email, sys, secrets, urllib.request
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
GUSER=gm.USER; GPW=gm.PW if hasattr(gm,'PW') else gm.PASSWORD

PORT=int(sys.argv[1]) if len(sys.argv)>1 else 9334
EMAIL=sys.argv[2] if len(sys.argv)>2 else "USER_ALIAS@gmail.com"
PASSWORD=sys.argv[3] if len(sys.argv)>3 else ("Sb#"+secrets.token_hex(5)+"1")
CDP=f"http://127.0.0.1:{PORT}"

def hdr(msg,k):
    try: return str(make_header(decode_header(msg.get(k,""))))
    except: return msg.get(k,"")
def gmail_codes(n=8):
    """return list of (epoch, code) for tokenrouter subjects, newest first"""
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        m.login(GUSER,GPW); m.select("INBOX")
        st,data=m.search(None,'(FROM "tokenrouter")')
        ids=data[0].split(); out=[]
        for mid in ids[-n:]:
            st,d=m.fetch(mid,"(INTERNALDATE RFC822)")
            raw=d[0][1]
            msg=email.message_from_bytes(raw)
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            # internaldate like '15-Dec-2026 12:34:56 +0000'
            idt=d[0][0].decode() if isinstance(d[0][0],bytes) else str(d[0][0])
            dm=re.search(r"\d{2}-\w{3}-\d{4} \d{2}:\d{2}:\d{2}",idt)
            ts=0
            if dm:
                try: ts=time.mktime(time.strptime(dm.group(0),"%d-%b-%Y %H:%M:%S"))
                except: pass
            if mt: out.append((ts,mt.group(1)))
        m.logout(); return sorted(out,reverse=True)
    except Exception as e:
        print("imap",e); return []

def wait_code(since_ts, tries=40, pause=6):
    for i in range(tries):
        for ts,c in gmail_codes():
            if ts>since_ts-60: return c
        time.sleep(pause)
    return None

def set_input(page, sel_or_ph, val):
    return page.evaluate("""([ph,val])=>{
      const ins=Array.from(document.querySelectorAll('input'));
      let el=ins.find(i=>(i.placeholder||'').toLowerCase().includes(ph.toLowerCase()))||ins.find(i=>(i.name||'').toLowerCase().includes(ph.toLowerCase()));
      if(!el)return false;
      const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
      s.call(el,val);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));
      return true;}""",[sel_or_ph,val])

def click_btn(page, *patterns):
    return page.evaluate("""(pats)=>{
      const bs=Array.from(document.querySelectorAll('button'));
      for(const p of pats){const b=bs.find(b=>new RegExp(p,'i').test((b.innerText||'').trim()));if(b){b.click();return b.innerText.trim().slice(0,50)}}
      return null;}""",list(patterns))

def tick_agreements(page):
    page.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")

pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp(CDP)
ctx = browser.contexts[0]
page = ctx.pages[0] if ctx.pages else ctx.new_page()
page.goto("https://www.tokenrouter.com/login", wait_until="domcontentloaded", timeout=60000)
time.sleep(4)
# ensure logged out: if dashboard shows, clear storage and reload
if "console" in page.url or "Dashboard" in page.inner_text("body")[:200]:
    page.evaluate("()=>{localStorage.clear();sessionStorage.clear();}")
    page.goto("https://www.tokenrouter.com/login", wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
# Sign Up tab
click_btn(page,"^sign up$")
time.sleep(2)
print("== STEP1 email")
ok=set_input(page,"email",EMAIL); print("email set:",ok)
tick_agreements(page)
since=time.time()
print("send:",click_btn(page,"send code","get code","sign up","continue"))
time.sleep(4)
# maybe password field appears after send code; fill password + code when present
for i in range(10):
    ins=page.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({t:i.type,ph:i.placeholder,n:i.name}))""")
    has_pass=any(x['t']=='password' for x in ins)
    has_code=any('code' in (x['ph'] or '').lower() or 'code' in (x['n'] or '').lower() for x in ins)
    print(i,"inputs:",ins)
    if has_pass and has_code: break
    # try clicking send code if button still there
    click_btn(page,"send code","resend")
    time.sleep(4)
# wait for code
code=wait_code(since)
print("CODE:",code)
if not code: print("FAIL no code"); sys.exit(2)
# fill password fields
page.evaluate("""(pw)=>{document.querySelectorAll('input[type=password]').forEach(el=>{const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,pw);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));});}""",PASSWORD)
set_input(page,"code",code)
tick_agreements(page)
time.sleep(1)
print("submit:",click_btn(page,"sign up","submit","verify","confirm"))
time.sleep(10)
body=page.inner_text("body")
print("URL:",page.url)
print(body[:700])
open(r"C:/Users/Administrator/tmp/tokenrouter/bank/acct_new.txt","w").write(f"{EMAIL}\t{PASSWORD}\tcode={code}\n")
pw.stop()
