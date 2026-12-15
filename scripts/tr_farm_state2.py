import time, re, imaplib, email, json
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
def hdr(msg,k):
    try: return str(make_header(decode_header(msg.get(k,""))))
    except: return msg.get(k,"")
m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
m.login(gm.USER,gm.PW if hasattr(gm,'PW') else gm.PASSWORD); m.select("INBOX")
st,data=m.search(None,'(FROM "tokenrouter")')
ids=data[0].split()
for mid in ids[-4:]:
    st,d=m.fetch(mid,"(INTERNALDATE RFC822)")
    msg=email.message_from_bytes(d[0][1])
    print(d[0][0][:60] if isinstance(d[0][0],bytes) else d[0][0],"|",hdr(msg,"Subject"))
m.logout()
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
# any error text?
txt=pg.inner_text("body")
for l in txt.split("\n"):
    if re.search(r"error|invalid|incorrect|expired|fail|wrong",l,re.I): print("ERRLINE:",l.strip()[:120])
print("vals:",pg.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({n:i.name,v:i.value?i.value.slice(0,20):''}))"""))
pw.stop()
