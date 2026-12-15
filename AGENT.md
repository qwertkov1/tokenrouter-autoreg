# Инструкция для ИИ-агента: как запустить tokenrouter-autoreg

Скопируй этот файл целиком и отдай своему агенту (Claude Code, Cursor, Hermes, OMP — любому, у кого есть доступ к файловой системе и терминалу). Агент поймёт, что делать, без дополнительных объяснений.

---

## Задача

Запустить авторег аккаунтов TokenRouter (https://www.tokenrouter.com/) и собрать бесплатные API-ключи на модели `deepseek/deepseek-v4.1-flash-1017-free` и `z-ai/glm-5.3-flash-free`. Каждый аккаунт = свой ключ, ключи копятся в `bank/keys.txt`.

## Что нужно от пользователя (спроси, если нет)

1. **Gmail-аккаунт-донор** — любой живой Gmail. Коды подтверждения читаются через IMAP. Нужны: адрес + app password (16-символьный, генерится в myaccount.google.com → Security → App passwords). Dot-варианты (`b.aradok@gmail.com`, `ba.r.adok@gmail.com`...) сами прилетают в тот же ящик — регистраций можно делать десятки с одного Gmail.
2. **Chrome с remote debugging** — реальный Google Chrome (не Chromium-headless), запущенный с флагом `--remote-debugging-port=9333`. Профиль может быть чистым, но прогретый работает лучше (Turnstile быстрее пропускает).
3. **Python 3.10+** с установленным `playwright` (`pip install playwright`; браузеры ставить НЕ нужно — подключаемся к существующему Chrome через CDP).

## Что делает агент

### Шаг 0 — подготовка

```bash
git clone https://github.com/qwertkov1/tokenrouter-autoreg.git
cd tokenrouter-autoreg
pip install -r requirements.txt
```

Создай файл `mail_reader.py` рядом со скриптами — точку входа для чтения кодов из Gmail. Сигнатура, которую ждут скрипты:

```python
# mail_reader.py
USER = "you@gmail.com"          # gmail-донор
PW   = "xxxx xxxx xxxx xxxx"    # app password

def latest_codes(n=15):
    """Вернуть список (code, to_address) свежих кодов TokenRouter из INBOX."""
    # IMAP: imap.gmail.com:993, FROM tokenrouter, Subject 'verification code: NNNNNNNN'
```

В `scripts/tr_farm_loop.py` поправь импорт: `import mail_reader as gm` и используй `gm.USER`/`gm.PW` вместо текущего `gmail_mail.py` (он не входит в репо).

### Шаг 1 — подними Chrome

```bash
# Windows
google-chrome --remote-debugging-port=9333 --user-data-dir=C:/chrome-tr
# macOS
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9333 --user-data-dir=$HOME/chrome-tr
# Linux
google-chrome --remote-debugging-port=9333 --user-data-dir=$HOME/chrome-tr
```

Проверь: `curl http://127.0.0.1:9333/json/version` должен вернуть JSON.

### Шаг 2 — один аккаунт вручную (проверка)

```bash
python scripts/tr_farm_one.py USER_ALIAS@gmail.com "Sb#пароль123"
```

Скрипт сам: откроет signup-таб → введёт email → Send Code → прочитает код из Gmail → заполнит код+пароль → Sign Up → дождётся сессии. Если в конце URL ушёл с `/login` — аккаунт создан.

### Шаг 3 — ключ

```bash
python scripts/tr_mkkey.py
```

Печатает полный API-ключ (он показывается ТОЛЬКО при создании — потом в панели только маска).

### Шаг 4 — ферма (массово)

```bash
python scripts/tr_farm_loop.py 0 5     # 5 аккаунтов подряд
```

Или повесь `scripts/tr_farm_cron.py` на cron/Task Scheduler — 1 аккаунт за тик, state в `bank/done.txt` + `bank/keys.txt`.

## Проверка ключа

```bash
curl https://api.tokenrouter.com/v1/chat/completions \
  -H "Authorization: Bearer <KEY>" -H "Content-Type: application/json" \
  -d '{"model":"deepseek/deepseek-v4.1-flash-1017-free","messages":[{"role":"user","content":"hi"}],"max_tokens":10}'
```

## Подводные камни (важно!)

- **Rate limit = по IP, не по email.** «Too many verification attempts» лечится паузой ~45 мин или другой сетью (VPN/прокси/мобильный хотспот). Не долби — палеблюдот банит сильнее.
- **Turnstile invisible.** На свежем Chrome-профиле + датацентр-IP челлендж висит минутами. Прогретый профиль (где уже логинились в Google/другие сайты) проходит за секунды. Если «Sending... Verifying...» висит >3 мин — перезапусти Chrome с чистым профилем или смени IP.
- **Backend API только из контекста страницы.** Прямые curl/python на `tokenrouter-backend-api` дают 401 — CORS+session binding. Все API-вызовы делать через `page.evaluate(fetch)` внутри вкладки `www.tokenrouter.com` (см. `tr_mkkey.py` как образец).
- **Dot-варианты Gmail** — `baradok` и `b.aradok` и `ba.r.adok` — это ОДИН ящик. Не регай больше ~5-10 акков в час с одного IP.
- **Пароль** — минимум 8 символов. Формат `Sb#<random>1` работает.
- **Не- Gmail почты** (mail.tm, tempmail) палеблюдот блочит как disposable — используй только реальные домены.

## Если что-то не работает

1. `curl http://127.0.0.1:9333/json/version` — Chrome жив?
2. Код не приходит → проверь app password и IMAP (`imap.gmail.com:993`), фильтр `FROM tokenrouter`
3. «Too many verification attempts» → пауза 45+ мин или смени IP
4. Turnstile висит → Chrome профиль/IP, не код
5. Sign Up кликается но ничего не происходит → смотри тосты в DOM (ошибки живут ~3 сек), типичные: «请先完成人机验证» (turnstile не решён), «Too many verification attempts» (rate limit), «This email does not exist» при логине (регистрация не прошла)

## Структура репо

```
scripts/
  tr_farm_loop.py      — главный фарм-луп (signup→verify→login→key→save)
  tr_farm_cron.py      — обёртка для крона (1 акк/тик)
  tr_farm_one.py       — один акк end-to-end
  tr_verify_login.py   — логин через код (когда пароль не катит)
  tr_mkkey.py          — создание API-ключа через page fetch
  tr_api_page.py       — шаблон authed GET к backend-api
  tr_getjwt.py         — вытащить JWT/uid из localStorage
  ... остальные — отладочные варианты тех же шагов
bank/                  — создаётся скриптами: keys.txt, done.txt (НЕ в репо)
```
