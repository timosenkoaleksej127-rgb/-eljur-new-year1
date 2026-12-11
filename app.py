"""
Eljur — дневник в стиле «новогодний Liquid Glass» (чёрный фон, снег, гирлянды).

    pip install flask requests
    export ELJUR_DEVKEY="..." ELJUR_VENDOR="..." ELJUR_DOMAIN="school"
    python app.py  ->  http://localhost:5000
"""
import html
import os
import random
import secrets
from datetime import date, datetime, timedelta

import requests
from flask import Flask, redirect, render_template_string, request, session, url_for

DEVKEY = os.environ.get("ELJUR_DEVKEY", "").strip()
VENDOR = os.environ.get("ELJUR_VENDOR", "").strip()
DOMAIN = os.environ.get("ELJUR_DOMAIN", "demo").strip() or "demo"
BASE = f"https://{DOMAIN}.eljur.ru/apiv3"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER")))

MONTHS = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль",
          "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
WD = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
GRADE_COLOR = {"5": "#4cd964", "4": "#a6d608", "3": "#ffb020", "2": "#ff4d4d"}
e = html.escape


class EljurError(Exception):
    pass


def call(method, **params):
    if not DEVKEY or not VENDOR:
        raise EljurError("Сайт запущен, но владелец ещё не добавил ELJUR_DEVKEY и ELJUR_VENDOR в настройки сервиса Render.")
    params.update(devkey=DEVKEY, vendor=VENDOR, out_format="json")
    if method != "auth" and "token" in session:
        params["auth_token"] = session["token"]
    r = requests.get(f"{BASE}/{method}", params=params, timeout=15)
    r.raise_for_status()
    resp = r.json().get("response", {})
    if resp.get("state") != 200:
        raise EljurError(resp.get("error") or f"state={resp.get('state')}")
    return resp.get("result", {})


# ---------- декор: снег и гирлянда ----------
def _snow():
    rnd, out = random.Random(7), []
    for _ in range(56):
        size = rnd.choice([7, 9, 11, 14, 18, 24])            # чем крупнее, тем «ближе»
        fall = round(34 - size * 1.05 + rnd.uniform(-3, 3), 1)  # ближние падают быстрее
        blur = "filter:blur(1.2px);" if size <= 9 else ""
        out.append(
            f'<i style="left:{rnd.randint(-3,100)}%;font-size:{size}px;{blur}'
            f'opacity:{rnd.uniform(.4,.95):.2f};--dx:{rnd.randint(14,48)}px;'
            f'animation:fall {fall}s linear -{rnd.uniform(0,fall):.1f}s infinite,'
            f'sway {rnd.uniform(3.5,7):.1f}s ease-in-out -{rnd.uniform(0,6):.1f}s infinite alternate">'
            f'{rnd.choice("❄❄❄✻••")}</i>')
    return "".join(out)


SNOW = _snow()


def garland(i):
    """Провод с лампочками между карточками; чётные/нечётные зеркалятся."""
    pts = [(30, 0), (130, 76), (250, -16), (330, 58)]
    if i % 2:
        pts = [(360 - x, y) for x, y in pts]

    def bez(t):
        u = 1 - t
        return tuple(u**3*pts[0][k] + 3*u*u*t*pts[1][k] + 3*u*t*t*pts[2][k] + t**3*pts[3][k] for k in (0, 1))

    path = "M{} {} C{} {},{} {},{} {}".format(*[c for p in pts for c in p])
    bulbs = ""
    for n, (t, col) in enumerate(((.2, "#ff3b3b"), (.5, "#ffffff"), (.8, "#ff3b3b"))):
        x, y = bez(t)
        d = (i * 3 + n) * 0.55                                  # сдвиг фазы у каждой лампочки
        bulbs += (f'<g transform="translate({x:.1f} {y:.1f})" filter="url(#g{i})">'
                  f'<g class="sw" style="animation-delay:-{d:.2f}s">'
                  f'<line y2="5" stroke="#9aa" stroke-width="1"/>'
                  f'<ellipse class="tw" cy="12" rx="5" ry="8" fill="{col}" style="animation-delay:-{d*1.7:.2f}s"/>'
                  f'</g></g>')
    return (f'<svg class="gl" viewBox="0 -18 360 100" aria-hidden="true"><defs><filter id="g{i}" '
            f'x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
            f'<path d="{path}" fill="none" stroke="#cfd6e6" stroke-width="1.4"/>{bulbs}</svg>')


# ---------- шаблон ----------
PAGE = """
<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#000000">
<title>Мой Элжур</title>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
 :root{--edge:rgba(255,255,255,.42);--sub:rgba(255,255,255,.62);--red:#ff5a5f}
 *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
 html{background:#000}
 body{margin:0;color:#fff;font:15px/1.45 "JetBrains Mono",ui-monospace,Menlo,monospace;
  padding:calc(env(safe-area-inset-top,0px) + 34px) 16px calc(env(safe-area-inset-bottom,0px) + 110px);overflow-x:hidden}
 main{max-width:560px;margin:0 auto;position:relative;z-index:1}
 .snow{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:0}
 .snow i{position:absolute;top:-30px;font-style:normal;color:#fff;will-change:transform,translate}
 @keyframes fall{from{transform:translateY(0) rotate(0)}to{transform:translateY(115vh) rotate(260deg)}}
 @keyframes sway{from{translate:calc(var(--dx) * -1) 0}to{translate:var(--dx) 0}}
 .gl .sw{transform-box:fill-box;transform-origin:50% 0;animation:swing 3.6s ease-in-out infinite alternate}
 .gl .tw{animation:twinkle 2.2s ease-in-out infinite}
 @keyframes swing{from{transform:rotate(-6deg)}to{transform:rotate(6deg)}}
 @keyframes twinkle{0%,100%{opacity:1}45%{opacity:.25}60%{opacity:.9}}
 @media (prefers-reduced-motion:reduce){.snow i,.gl .sw,.gl .tw{animation:none!important}}
 .card{position:relative;margin:0 0 0;padding:20px 22px 18px;border-radius:30px;
  background:linear-gradient(145deg,rgba(255,255,255,.10),rgba(255,255,255,.02) 55%,rgba(255,255,255,.06));
  -webkit-backdrop-filter:blur(22px) saturate(160%);backdrop-filter:blur(22px) saturate(160%);
  border:1px solid var(--edge);
  box-shadow:inset 0 0 22px rgba(255,255,255,.10),inset 0 1.5px 0 rgba(255,255,255,.5),0 0 24px rgba(255,255,255,.06)}
 .card::before,.card::after{content:"";position:absolute;top:-13px;height:26px;z-index:2;
  border-radius:18px 18px 10px 10px/20px 20px 8px 8px;filter:blur(.4px);
  background:radial-gradient(ellipse at 50% 25%,#fff,#e3e9f7 55%,#a9b4d2);box-shadow:0 0 10px rgba(255,255,255,.45)}
 .card::before{left:5%;width:36%} .card::after{right:5%;width:24%}
 .l{width:93%} .r{width:93%;margin-left:7%}
 .gl{display:block;width:100%;height:auto;overflow:visible;margin:-6px 0 -10px;position:relative;z-index:3;pointer-events:none}
 .time{color:var(--sub)} .room{color:var(--red)}
 .name{font-size:21px;font-weight:600;margin:2px 0 8px}
 .topic{color:var(--sub);font-size:14px}
 .hw{display:flex;gap:12px;margin-top:12px;color:rgba(255,255,255,.82);font-size:14px}
 .grade{font-size:22px;font-weight:600;margin-top:6px}
 .cal h2{margin:0 0 14px;font-size:22px;font-weight:600;display:flex;align-items:center;gap:14px}
 .cal h2 a{margin-left:auto;color:#fff;text-decoration:none;padding:0 8px}
 .cal h2 a+a{margin-left:0}
 .week{display:grid;grid-template-columns:repeat(7,1fr);text-align:center;gap:2px}
 .week a{color:#fff;text-decoration:none;display:block;padding:6px 0 4px;border-radius:14px}
 .week small{display:block;color:var(--sub);font-size:12px}
 .week b{display:block;font-size:18px;font-weight:600}
 .week .sel{background:#7a0f1f;box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
 .week .off b{color:var(--sub)}
 .dots{height:8px;display:flex;justify-content:center;gap:3px;margin-top:3px}
 .dots s{width:6px;height:6px;border-radius:50%;display:block}
 .m{display:inline-grid;place-items:center;min-width:38px;height:38px;margin:8px 8px 0 0;border-radius:14px;
  font-weight:600;border:1px solid var(--edge);background:rgba(255,255,255,.06)}
 .err{margin:0 0 14px;padding:12px 16px;border-radius:20px;background:rgba(255,70,70,.18);border:1px solid rgba(255,120,120,.5)}
 .empty{color:var(--sub);text-align:center;padding:30px 0}
 form{display:grid;gap:12px;margin-top:6px}
 input,button{font:inherit;color:#fff;width:100%;padding:14px 16px;border-radius:20px;outline:0}
 input{background:rgba(255,255,255,.06);border:1px solid var(--edge)}
 input::placeholder{color:var(--sub)} input:focus{border-color:#fff}
 button{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.6);font-weight:600;cursor:pointer;
  box-shadow:inset 0 0 16px rgba(255,255,255,.18)}
 nav{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(env(safe-area-inset-bottom,0px) + 16px);z-index:10;
  display:flex;gap:2px;padding:6px;border-radius:999px;border:1px solid var(--edge);
  background:rgba(255,255,255,.08);-webkit-backdrop-filter:blur(26px);backdrop-filter:blur(26px);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5)}
 nav a{padding:10px 18px;border-radius:999px;color:#fff;text-decoration:none;font-size:14px}
 nav a.on{background:rgba(255,255,255,.18)}
</style>
<body><div class="snow">__SNOW__</div>
<main>{% if error %}<div class="err">{{ error }}</div>{% endif %}{{ body|safe }}</main>
{% if session.token %}<nav>
 <a href="/" class="{{ 'on' if request.path=='/' }}">Дневник</a>
 <a href="/marks" class="{{ 'on' if request.path=='/marks' }}">Оценки</a>
 <a href="/logout">Выйти</a></nav>{% endif %}
</body></html>
""".replace("__SNOW__", SNOW)


def page(body, error=None):
    return render_template_string(PAGE, body=body, error=error)


LOGIN_FORM = """<div class="card l"><h2 style="margin:0 0 6px">Вход в Элжур</h2><form method="post">
<input name="login" placeholder="Логин" required>
<input name="password" type="password" placeholder="Пароль" required>
<button>Войти</button></form></div>"""


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            session["token"] = call("auth", login=request.form["login"],
                                    password=request.form["password"])["token"]
            return redirect(url_for("diary"))
        except (EljurError, requests.RequestException, KeyError) as ex:
            return page(LOGIN_FORM, f"Не удалось войти: {ex}")
    return page(LOGIN_FORM)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def guarded(fn):
    def wrapper():
        if "token" not in session:
            return redirect(url_for("login"))
        try:
            return fn()
        except (EljurError, requests.RequestException) as ex:
            return page("", f"Ошибка API: {ex}")
    wrapper.__name__ = fn.__name__
    return wrapper


def as_list(x):
    return list(x.values()) if isinstance(x, dict) else (x or [])


def grades_of(item):
    return [str(a.get("value", "")) for a in as_list(item.get("assessments")) if isinstance(a, dict)]


def homework_of(item):
    return [str(h.get("value", "")).strip() for h in as_list(item.get("homework")) if isinstance(h, dict)]


# ---------- страницы ----------
@app.route("/")
@guarded
def diary():
    try:
        cur = datetime.strptime(request.args.get("d", ""), "%Y%m%d").date()
    except ValueError:
        cur = date.today()
    mon = cur - timedelta(days=cur.weekday())
    sun = mon + timedelta(days=6)
    res = call("getdiary", days=f"{mon:%Y%m%d}-{sun:%Y%m%d}")
    days = {}
    for st in (res.get("students") or {}).values():
        days.update(st.get("days") or {})

    cells = ""
    for k in range(7):
        d = mon + timedelta(days=k)
        key = f"{d:%Y%m%d}"
        dots = "".join(f'<s style="background:{GRADE_COLOR.get(g, "#fff")}"></s>'
                       for it in as_list((days.get(key) or {}).get("items")) for g in grades_of(it))
        cls = ("sel " if d == cur else "") + ("off" if k == 6 else "")
        cells += (f'<a class="{cls}" href="/?d={key}"><small>{WD[k]}</small><b>{d.day}</b>'
                  f'<span class="dots">{dots[:60]}</span></a>')
    prev, nxt = f"{mon - timedelta(days=7):%Y%m%d}", f"{mon + timedelta(days=7):%Y%m%d}"
    out = (f'<div class="card cal l"><h2>▦ {MONTHS[cur.month-1]} {cur.year}'
           f'<a href="/?d={prev}">‹</a><a href="/?d={nxt}">›</a></h2><div class="week">{cells}</div></div>')

    items = as_list((days.get(f"{cur:%Y%m%d}") or {}).get("items"))
    items.sort(key=lambda it: (str(it.get("starttime", "")), str(it.get("num", ""))))
    if not items:
        out += '<p class="empty">В этот день уроков нет ❄</p>'
    for i, it in enumerate(items):
        t = f'{it.get("starttime", "")[:5]}-{it.get("endtime", "")[:5]}'
        room = f' • <span class="room">{e(str(it["room"]))}</span>' if it.get("room") else ""
        topic = it.get("topic") or it.get("lesson_topic") or ""
        hw = "".join(f'<div class="hw"><span>↑</span><span>{e(h)}</span></div>' for h in homework_of(it) if h)
        gr = "".join(f'<span style="color:{GRADE_COLOR.get(g, "#fff")}">{e(g)}</span> ' for g in grades_of(it))
        out += garland(i)
        out += (f'<div class="card {"r" if i % 2 == 0 else "l"}"><div class="time">{t}{room}</div>'
                f'<div class="name">{e(str(it.get("num", i + 1)))}. {e(str(it.get("name", "")))}</div>'
                + (f'<div class="topic">Тема урока: {e(str(topic))}</div>' if topic else "")
                + hw + (f'<div class="grade">{gr}</div>' if gr else "") + "</div>")
    return page(out)


@app.route("/marks")
@guarded
def marks():
    start = (date.today() - timedelta(days=30)).strftime("%Y%m%d")
    res = call("getmarks", days=f"{start}-{date.today():%Y%m%d}")
    out = ""
    for st in (res.get("students") or {}).values():
        for lesson in st.get("lessons") or []:
            ms = "".join(
                f'<span class="m" style="color:{GRADE_COLOR.get(str(m.get("value")), "#fff")}">{e(str(m.get("value")))}</span>'
                for m in lesson.get("marks") or [])
            if ms:
                out += (garland(len(out) // 400) if out else "") + \
                       f'<div class="card {"r" if (len(out)//400) % 2 == 0 else "l"}"><div class="name">{e(str(lesson.get("name")))}</div>{ms}</div>'
    return page(out or '<p class="empty">Оценок за 30 дней нет ❄</p>')


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)