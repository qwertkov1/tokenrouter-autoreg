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
print("total tokenrouter mails:",len(ids))
for mid in ids[-5:]:
    st,d=m.fetch(mid,"(INTERNALDATE RFC822)")
    msg=email.message_from_bytes(d[0][1])
    print(d[0][0][:60] if isinstance(d[0][0],bytes) else d[0][0], "|", hdr(msg,"Subject"))
m.logout()
# page state
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
p=b.contexts[0].pages[0]
print("URL:",p.url)
print(p.inner_text("body")[:600])
pw.stop()
