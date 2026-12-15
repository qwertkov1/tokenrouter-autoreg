import time, re, imaplib, email, sys, json
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
EMAIL="USER_ALIAS@gmail.com"; PASSWORD="Sb#k9x2mq7vz41"
def hdr(m,k):
    try: return str(make_header(decode_header(m.get(k,""))))
    except: return m.get(k,"")
def codes():
    try:
        im=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        im.login(gm.USER,gm.PW if hasattr(gm,'PW') else gm.PASSWORD); im.select("INBOX")
        st,d=im.search(None,'(FROM "tokenrouter")'); ids=d[0].split(); out=[]
        for mid in ids[-12:]:
            st,dd=im.fetch(mid,"(RFC822)")
            msg=email.message_from_bytes(dd[0][1])
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            if mt: out.append(mt.group(1))
        im.logout(); return out
    except Exception as e: print("imap",e); return []
before=set(codes())
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
ctx=b.contexts[0]; pg=ctx.pages[0]
# response capture
cap=[]
def on_resp(resp):
    u=resp.url
    if '/api/' in u or 'register' in u or 'turnstile' in u or 'send' in u.lower():
        try: body=resp.text()[:400]
        except: body='?'
        cap.append({'u':u[:110],'s':resp.status,'b':body})
pg.on("response",on_resp)
# ensure signup tab
pg.evaluate("""()=>{const e=Array.from(document.querySelectorAll('*')).find(e=>e.children.length===0&&/^sign up$/i.test((e.innerText||'').trim()));if(e)e.click();}""")
time.sleep(2)
setv=lambda n,v: pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])
setv("signup_email",EMAIL); setv("signup_password",PASSWORD)
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
# send code (fresh)
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/send code|resend/i.test(b.innerText));if(b)b.click();}""")
print("send clicked; waiting code")
new=None
for i in range(40):
    diff=[c for c in codes() if c not in before]
    if diff: new=diff[0]; break
    time.sleep(5)
print("CODE:",new)
if not new: sys.exit(2)
setv("signup_verification_code",new)
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
time.sleep(1)
print("ts:",pg.evaluate("""()=>{const i=document.querySelector('input[name="cf-turnstile-response"]');return i?i.value.length:0}"""))
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
print("submitted")
time.sleep(15)
print("URL:",pg.url)
body=pg.inner_text("body")
print(body[:600])
print("=== CAPTURED ===")
for c in cap: print(c['s'],c['u'],'|',c['b'][:200].replace('\n',' '))
open(r"C:/Users/Administrator/tmp/tokenrouter/bank/acct_b_aradok609.txt","w").write(f"{EMAIL}\t{PASSWORD}\tcode={new}\n")
pw.stop()
