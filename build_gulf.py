"""Builds the Gulf gold-price site (UAE + Saudi) as static HTML.

Prices are CALCULATED from the global gold price and the local currency rate.
They are not shop quotes, and every page says so with both input timestamps.
"""
import datetime
import html
import json
import os
import urllib.request

BASE = os.environ.get("BASE", "https://asaar-alkhaleej.pages.dev/")
OZ_TO_G = 31.1034768
KARATS = (24, 22, 21, 18)

MARKETS = [
    {"code": "ae", "country": "الإمارات", "currency": "AED", "cur_ar": "درهم إماراتي", "sym": "د.إ", "dec": 2, "city": "دبي", "tz": 4},
    {"code": "sa", "country": "السعودية", "currency": "SAR", "cur_ar": "ريال سعودي", "sym": "ر.س", "dec": 2, "city": "الرياض", "tz": 3},
    {"code": "qa", "country": "قطر", "currency": "QAR", "cur_ar": "ريال قطري", "sym": "ر.ق", "dec": 2, "city": "الدوحة", "tz": 3},
    {"code": "kw", "country": "الكويت", "currency": "KWD", "cur_ar": "دينار كويتي", "sym": "د.ك", "dec": 3, "city": "الكويت", "tz": 3},
    {"code": "bh", "country": "البحرين", "currency": "BHD", "cur_ar": "دينار بحريني", "sym": "د.ب", "dec": 3, "city": "المنامة", "tz": 3},
    {"code": "om", "country": "عُمان", "currency": "OMR", "cur_ar": "ريال عُماني", "sym": "ر.ع", "dec": 3, "city": "مسقط", "tz": 4},
]

esc = html.escape


def get_json(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "asaar-alkhaleej/1.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except Exception as exc:  # noqa: BLE001
            last = exc
    raise last


def fetch_inputs():
    gold = get_json("https://api.gold-api.com/price/XAU")
    silver = get_json("https://api.gold-api.com/price/XAG")
    fx = get_json("https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json")
    return gold, silver, fx


def L(x):
    return f'<span class="ltr">{x}</span>'


def fmt(x, d=2):
    return f"{x:,.{d}f}"


def stamp(iso):
    """Cairo-agnostic: show the source stamp in UTC and in Gulf local time (UTC+3/+4)."""
    dt = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return dt


CSS = """*{box-sizing:border-box}
body{margin:0;font-family:"Noto Naskh Arabic","Segoe UI",Tahoma,sans-serif;background:#f7f5ef;color:#1c1c1a;line-height:1.8}
header{background:#123b32;color:#fff;padding:22px 18px}
header a{color:#fff;text-decoration:none}header h1{margin:0;font-size:26px}
header p{margin:8px 0 0;opacity:.85;font-size:14px}
nav{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;background:#fff;border-bottom:1px solid #e2ded2}
nav a{white-space:nowrap;padding:6px 14px;border-radius:99px;background:#eee9dc;color:#123b32;text-decoration:none;font-size:14px}
main{max-width:900px;margin:0 auto;padding:18px}
.card{background:#fff;border-radius:14px;padding:18px;box-shadow:0 1px 3px #0001;margin:0 0 14px}
.method{background:#fff6e0;border-inline-start:4px solid #b5760a;border-radius:10px;padding:14px 16px;margin:0 0 18px;font-size:15px}
.method b{color:#6b4500}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;margin:12px 0}
td,th{padding:11px;border-bottom:1px solid #eee;text-align:right;font-size:15px}
th{background:#f1eee5;color:#123b32}
.big{font-size:30px;font-weight:700;color:#123b32}
.sub{font-size:13px;color:#666;margin-top:4px}
footer{padding:26px 16px;text-align:center;color:#666;font-size:12px;line-height:2}
a{color:#0f5a4a}
.ltr{direction:ltr;unicode-bidi:isolate;display:inline-block}
"""

NAV = [("index.html", "الرئيسية")] + [(m["code"] + ".html", m["country"]) for m in MARKETS] + [
    ("method.html", "طريقة الحساب"), ("karat.html", "العيارات"),
    ("making.html", "المصنعية"), ("premium.html", "لماذا يختلف السعر"), ("history.html", "الأرشيف")]


PAGES = []


def page(fn, title, desc, body):
    PAGES.append((fn, title))
    nav = "".join(f'<a href="{f}">{t}</a>' for f, t in NAV)
    out = f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{'' if fn == 'index.html' else fn[:-5]}">
<style>{CSS}</style></head><body>
<header><h1><a href="index.html">أسعار الذهب في الخليج</a></h1>
<p>أسعار محسوبة من السعر العالمي وسعر صرف العملة المحلية. ليست أسعار محلات.</p></header>
<nav>{nav}</nav><main>{body}</main>
<footer>
<p><b>تنبيه:</b> كل الأسعار في هذا الموقع محسوبة حسابياً من سعر الذهب العالمي بالدولار وسعر صرف العملة المحلية، وليست سعراً معروضاً في محل صاغة، ولا تشمل المصنعية ولا الضرائب ولا هامش التاجر.</p>
<p>سعر الذهب العالمي من gold-api.com، وأسعار الصرف من بيانات العملات المفتوحة لموقع fawazahmed0. المعلومات استرشادية وليست نصيحة مالية.</p>
<p><a href="history.html">أرشيف الأسعار يوماً بيوم</a> · <a href="all.html">فهرس كل صفحات الموقع</a></p>
</footer></body></html>"""
    open(fn, "w", encoding="utf-8").write(out)


def main():
    gold, silver, fx = fetch_inputs()
    usd_per_oz = float(gold["price"])
    usd_per_g = usd_per_oz / OZ_TO_G
    ag_per_oz = float(silver["price"])
    ag_per_g = ag_per_oz / OZ_TO_G
    rates = fx["usd"]
    fx_date = fx["date"]
    gold_stamp = stamp(gold["updatedAt"])
    gold_utc = gold_stamp.strftime("%Y-%m-%d %H:%M UTC")
    _g3 = (gold_stamp + datetime.timedelta(hours=3)).strftime("%H:%M")
    _g4 = (gold_stamp + datetime.timedelta(hours=4)).strftime("%H:%M")
    gold_gulf = f"{_g3} بتوقيت الرياض والكويت والدوحة والمنامة (UTC+3) · {_g4} بتوقيت دبي ومسقط (UTC+4)"

    def price_table(m):
        r = float(rates[m["currency"].lower()])
        rows = ""
        for k in KARATS:
            per_g = usd_per_g * r * k / 24
            rows += (f'<tr><td>عيار {k}</td><td>{fmt(per_g, m["dec"])} {m["sym"]}</td>'
                     f'<td>{fmt(usd_per_g * k / 24)} دولار</td></tr>')
        return rows, r

    cards = ""
    for m in MARKETS:
        rows, r = price_table(m)
        cards += f"""<div class="card"><h2>الذهب في {m['country']}</h2>
<div class="big">{fmt(usd_per_g * r, m['dec'])} {m['sym']}</div>
<div class="sub">سعر الجرام عيار 24 محسوباً من السعر العالمي، بسعر صرف {L("1 USD = " + fmt(r, 4))} {m['cur_ar']}.</div>
<p><a href="{m['code']}.html">تفاصيل {m['country']} ←</a></p></div>"""

    def method_block(tz_line):
        return f"""<div class="method">
<b>طريقة الحساب:</b> هذه الأرقام محسوبة، وليست أسعاراً معروضة في محل.
نأخذ سعر أونصة الذهب العالمي بالدولار، ونقسمه على {L(OZ_TO_G)} لنحصل على سعر الجرام بالدولار،
ثم نضربه في سعر صرف العملة المحلية، ثم في نسبة العيار.
<br>آخر تحديث لسعر الذهب العالمي: <b>{L(gold_utc)}</b>، أي {tz_line}.
<br>آخر تحديث لأسعار الصرف: <b>{L(fx_date)}</b> (تحديث يومي).
<br>لا تشمل الأرقام المصنعية ولا ضريبة القيمة المضافة ولا هامش التاجر، ولذلك يكون سعر المحل أعلى عادة.
</div>"""
    def country_ts(m):
        t = (gold_stamp + datetime.timedelta(hours=m["tz"])).strftime("%H:%M")
        return f"{t} بتوقيت {m['city']} (UTC+{m['tz']})"
    method_html = method_block(gold_gulf)

    # --- daily archive: world gold close per day, computed for every market and kept in the repo
    HIST = "history.json"
    try:
        hist = {r["d"]: r for r in json.load(open(HIST, encoding="utf-8")) if isinstance(r, dict) and r.get("d")}
    except Exception:
        hist = {}
    try:
        _y = get_json("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=1mo&interval=1d")
        _r0 = _y["chart"]["result"][0]
        for _t, _c in zip(_r0["timestamp"], _r0["indicators"]["quote"][0]["close"]):
            if not _c:
                continue
            hist.setdefault(datetime.datetime.utcfromtimestamp(_t).strftime("%Y-%m-%d"), {})["oz"] = round(float(_c), 2)
    except Exception as _e:  # noqa: BLE001
        print("history source unavailable:", _e)
    _today = datetime.datetime.utcnow().strftime("%Y-%m-%d")
    hist.setdefault(_today, {}).setdefault("oz", round(usd_per_oz, 2))
    hist = dict(sorted(hist.items(), reverse=True))
    json.dump([dict(d=k, **v) for k, v in hist.items()], open(HIST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def _row21(m, oz):
        return fmt(oz / OZ_TO_G * float(rates[m["currency"].lower()]) * 21 / 24, m["dec"])

    _days = [(d, v["oz"]) for d, v in hist.items() if v.get("oz")][:120]
    _hrows = "".join(f'<tr><td>{d}</td>' + "".join(f'<td>{_row21(m, oz)}</td>' for m in MARKETS) + "</tr>" for d, oz in _days)
    _hhead = "".join(f'<th>{m["country"]} ({m["sym"]})</th>' for m in MARKETS)
    page("history.html", "أرشيف أسعار الذهب في الخليج يوماً بيوم",
         "سعر جرام الذهب عيار 21 محسوباً لكل دولة خليجية في كل يوم، من إغلاق الذهب العالمي وسعر الصرف، مع التاريخ.",
         f'''<h2>أرشيف الأسعار يوماً بيوم</h2>
<p>كل صف هو يوم واحد، وفيه سعر جرام الذهب عيار 21 بعملة كل دولة. الحساب هو نفسه المستخدم في باقي الموقع: إغلاق سعر أونصة الذهب العالمي في ذلك اليوم، مقسوماً على {L(OZ_TO_G)}، مضروباً في سعر الصرف، ثم في نسبة العيار 21 من 24.</p>
<div class="method"><b>مصدر الأرقام:</b> إغلاق سعر الذهب العالمي (عقود COMEX الآجلة بالدولار) من Yahoo Finance، وسعر الصرف الحالي من بيانات fawazahmed0. العملات الخليجية الست مربوطة بالدولار، لذلك أثر تغيّر سعر الصرف على هذه السلسلة ضئيل. الأرقام محسوبة وليست أسعار محلات، ولا تشمل المصنعية ولا الضرائب ولا هامش التاجر.</div>
<div style="overflow-x:auto"><table><tr><th>التاريخ</th>{_hhead}</tr>{_hrows}</table></div>
<p class="sub">عدد الأيام المسجلة: {len(_days)}. الأرشيف يتراكم يوماً بعد يوم ويُحفظ مع الموقع، فالأيام القديمة لا تختفي.</p>
<p>الصفحات الحية: <a href="index.html">أسعار اليوم</a> · <a href="method.html">طريقة الحساب</a> · <a href="all.html">كل الصفحات</a>.</p>''')

    body = f"""<h2>أسعار الذهب اليوم في دول الخليج</h2>
{method_html}
<div class="card"><h3>سعر الذهب العالمي الآن</h3>
<div class="big">{fmt(usd_per_oz)} دولار</div>
<div class="sub">للأونصة · ما يعادل {fmt(usd_per_g)} دولار للجرام · آخر تحديث {L(gold_utc)}</div></div>
{cards}
<h2>جدول العيارات لكل سوق</h2>
<table><tr><th>السوق</th><th>عيار 24</th><th>عيار 22</th><th>عيار 21</th><th>عيار 18</th></tr>
{''.join('<tr><td>' + m['country'] + ' (' + m['sym'] + ')</td>' + ''.join('<td>' + fmt(usd_per_g * float(rates[m['currency'].lower()]) * k / 24, m['dec']) + '</td>' for k in KARATS) + '</tr>' for m in MARKETS)}
</table>
<p class="sub">الفضة: {fmt(ag_per_oz)} دولار للأونصة، أي {fmt(ag_per_g)} دولار للجرام، محسوبة بالطريقة نفسها.</p>
<h2>لماذا يختلف الرقم عن سعر المحل؟</h2>
<p>سعر المحل يضيف على سعر المعدن ثلاثة أشياء: المصنعية، وضريبة القيمة المضافة إن وُجدت، وهامش التاجر.
لذلك تجد سعر المحل أعلى من الرقم المحسوب هنا في الغالب. اقرأ <a href="premium.html">شرح الفرق</a> قبل أن تعتمد أي رقم.</p>
<p>هذا الموقع لا يعرض سعر محل ولا يدّعي أنه يعرضه. إذا احتجت سعراً نهائياً للشراء، فاسأل المحل نفسه.</p>"""
    page("index.html", "أسعار الذهب اليوم في دول الخليج | أسعار محسوبة",
         "أسعار جرام الذهب بعيارات 24 و22 و21 و18 في الإمارات والسعودية وقطر والكويت والبحرين وعُمان، محسوبة من سعر الذهب العالمي وسعر الصرف، مع وقت كل مدخل.", body)

    for m in MARKETS:
        rows, r = price_table(m)
        body = f"""<h2>سعر الذهب اليوم في {m['country']}</h2>
{method_block(country_ts(m))}
<div class="card"><h3>سعر الجرام عيار 24</h3><div class="big">{fmt(usd_per_g * r, m['dec'])} {m['sym']}</div>
<div class="sub">سعر الصرف {L("1 USD = " + fmt(r, 4))} {m['cur_ar']} · تاريخ أسعار الصرف {L(fx_date)}</div></div>
<table><tr><th>العيار</th><th>السعر المحسوب للجرام ({m['sym']})</th><th>بالدولار</th></tr>{rows}</table>
<h2>سعر الأونصة بالعملة المحلية</h2>
<p>أونصة الذهب = {fmt(usd_per_oz * r)} {m['sym']}، محسوبة من {fmt(usd_per_oz)} دولار.</p>
<h2>قبل أن تعتمد الرقم</h2>
<ul>
<li>الرقم محسوب، وليس سعر محل.</li>
<li>المصنعية والضريبة وهامش التاجر غير مشمولة.</li>
<li>سعر الصرف يتحدث مرة كل يوم، والذهب يتحرك خلال اليوم، فالسعر المحلي قد يتأخر عن السوق.</li>
</ul>
<p>اقرأ أيضاً: <a href="method.html">طريقة الحساب</a> · <a href="karat.html">الفرق بين العيارات</a> · <a href="making.html">المصنعية</a>.</p>"""
        page(f"{m['code']}.html", f"سعر الذهب اليوم في {m['country']} | سعر محسوب للجرام",
             f"سعر جرام الذهب في {m['country']} بعيارات 24 و22 و21 و18، محسوب من السعر العالمي وسعر الصرف، مع وقت التحديث.", body)

    page("method.html", "طريقة حساب سعر الذهب | أسعار الذهب في الخليج",
         "كيف نحسب سعر جرام الذهب من سعر الأونصة العالمي وسعر الصرف والعيار، وما لا يشمله الحساب.",
         f"""<h2>طريقة الحساب خطوة بخطوة</h2>{method_html}
<div class="card"><h3>المعادلة</h3>
<p>سعر الجرام = (سعر أونصة الذهب بالدولار ÷ {L(OZ_TO_G)}) × سعر صرف الدولار بالعملة المحلية × (العيار ÷ 24)</p>
<p>مثال بالأرقام الحالية: {fmt(usd_per_oz)} ÷ {L(OZ_TO_G)} = {fmt(usd_per_g)} دولار للجرام عيار 24.
وفي الإمارات بسعر صرف {L(fmt(float(rates["aed"]), 4))} يصبح {fmt(usd_per_g * float(rates['aed']))} درهماً للجرام عيار 24،
و{fmt(usd_per_g * float(rates['aed']) * 22 / 24)} درهماً لعيار 22.</p></div>
<h2>ما لا يشمله الحساب</h2>
<ul><li>المصنعية وأجرة الصائغ.</li><li>ضريبة القيمة المضافة إن طبقتها الدولة على الذهب.</li><li>هامش التاجر.</li><li>فرق سعر الشراء والبيع عند المحل.</li></ul>
<p>هذه العناصر هي السبب في أن سعر المحل يختلف عن الرقم المحسوب، وليس خطأً في الحساب.</p>""")

    page("karat.html", "الفرق بين عيار 24 و22 و21 و18 | أسعار الذهب في الخليج",
         "معنى العيار ونسبة الذهب الخالص في كل عيار، وأي عيار يكثر في الإمارات والسعودية.",
         """<h2>معنى العيار</h2>
<p>العيار يقيس نسبة الذهب الخالص في القطعة من أصل 24 جزءاً. عيار 24 ذهب خالص تقريباً، وعيار 22 فيه 22 جزءاً من الذهب وجزءان من معادن أخرى، أي 91.7%، وعيار 21 يعني 87.5%، وعيار 18 يعني 75%.</p>
<table><tr><th>العيار</th><th>نسبة الذهب</th><th>الاستخدام الغالب</th></tr>
<tr><td>24</td><td>99.9% تقريباً</td><td>السبائك والاستثمار</td></tr>
<tr><td>22</td><td>91.7%</td><td>الحلي الشائعة في الخليج وجنوب آسيا</td></tr>
<tr><td>21</td><td>87.5%</td><td>الحلي في مصر وبلاد الشام</td></tr>
<tr><td>18</td><td>75%</td><td>الحلي الخفيفة والمرصعة</td></tr></table>
<p>في الإمارات والسعودية يكثر التعامل بعيار 24 للسبائك وعيار 22 للحلي، ويأتي بعدهما 21 و18. ولهذا يعرض هذا الموقع العيارات الأربعة بالترتيب نفسه.</p>
<p>كلما قلّ العيار قلّ سعر الجرام، لأن كمية الذهب الخالص فيه أقل، لكن سعر المصنعية قد يكون أعلى في العيارات الأقل.</p>""")

    page("making.html", "المصنعية في الذهب: ما هي وكيف تُحسب | أسعار الذهب في الخليج",
         "معنى المصنعية وأثرها على سعر القطعة، والفرق بين سعر المعدن وسعر المحل.",
         """<h2>ما هي المصنعية؟</h2>
<p>المصنعية هي أجرة التصنيع التي يضيفها الصائغ إلى سعر المعدن، وتختلف بحسب تصميم القطعة ودقة الصناعة والعلامة التجارية. سبيكة الاستثمار مصنعيتها أقل عادة، والمشغولات اليدوية أعلاها.</p>
<h2>كيف تحسب تكلفة القطعة</h2>
<p>سعر القطعة تقريباً = وزنها بالجرام × سعر جرام العيار + المصنعية + الضريبة إن وُجدت. ولهذا لا يكفي سعر الجرام وحده لمعرفة ما ستدفعه.</p>
<h2>ماذا يعني ذلك عند البيع؟</h2>
<p>عند الشراء تدفع سعر المعدن مع المصنعية، وعند إعادة البيع يتعامل المحل غالباً مع قيمة المعدن وحده، فالمصنعية لا تعود كاملة. وهذا فرق مهم بين الاستثمار في السبائك وشراء الحلي.</p>""")

    page("premium.html", "لماذا يختلف السعر المحسوب عن سعر المحل | أسعار الذهب في الخليج",
         "أسباب الفرق بين سعر الذهب المحسوب من السعر العالمي وسعر المحل، وكيف تقرأ الأرقام المنشورة هنا.",
         f"""<h2>ثلاثة أسباب للفرق</h2>
<p><b>الأول، المصنعية:</b> أجرة التصنيع التي يضيفها الصائغ إلى سعر المعدن، وتختلف من قطعة لأخرى ومن محل لمحل.</p>
<p><b>الثاني، الضريبة:</b> بعض الدول تفرض ضريبة قيمة مضافة على الذهب أو على المصنعية وحدها، وبعضها يعفي السبائك الاستثمارية.</p>
<p><b>الثالث، هامش التاجر وفرق الشراء والبيع:</b> المحل يشتري أقل مما يبيع، والفرق بينهما جزء من سعر البيع.</p>
<h2>كيف نتعامل مع ذلك هنا</h2>
<p>لا يعرض هذا الموقع سعر محل، ولا يضيف هامشاً تقديرياً، لأن الهامش يختلف من سوق لآخر ومن وقت لآخر، ولأن إضافته تجعل الرقم يبدو سعراً معروضاً وهو ليس كذلك.
لذلك نعرض الرقم المحسوب وحده، ونقول بوضوح إن سعر المحل سيكون أعلى في الغالب.</p>
<p>وقت المصدر مذكور في كل صفحة: وقت سعر الذهب العالمي، وتاريخ أسعار الصرف. إذا كان أحدهما قديماً، فاعلم أن الرقم قديماً بقدره.</p>""")

    # فهرس كل الصفحات: مسار زحف واضح لا يعتمد على خريطة الموقع
    titles = dict(PAGES)
    seen = set()
    def li(f):
        if f in seen or f == "all.html":
            return ""
        seen.add(f)
        return f'<li><a href="{f}">{esc(titles.get(f, f))}</a></li>'
    secs = []
    for name, fs in [("أسعار الدول", ["index.html"] + [m["code"] + ".html" for m in MARKETS]),
                     ("شرح الحساب", ["method.html", "karat.html", "making.html", "premium.html", "history.html"])]:
        l = "".join(li(f) for f in fs)
        if l:
            secs.append(f"<h2>{name}</h2><ul>{l}</ul>")
    l = "".join(li(f) for f, _ in list(PAGES))
    if l:
        secs.append(f"<h2>صفحات أخرى</h2><ul>{l}</ul>")
    page("all.html", "فهرس صفحات أسعار الذهب في الخليج",
         "قائمة بكل صفحات الموقع: أسعار الذهب في السعودية والإمارات والكويت وقطر والبحرين وعمان، وشرح طريقة الحساب.",
         f"<h2>كل صفحات الموقع</h2><p>{len(seen) + 1} صفحة.</p>" + "".join(secs) + '<p><a href="index.html">العودة إلى الرئيسية</a></p>')

    lm = datetime.date.today().isoformat()
    pages = ["index.html"] + [m["code"] + ".html" for m in MARKETS] + ["method.html", "karat.html", "making.html", "premium.html", "history.html"] + ["all.html"]
    urls = "".join(f"<url><loc>{BASE}{'' if f == 'index.html' else f[:-5]}</loc><lastmod>{lm}</lastmod></url>" for f in pages)
    open("sitemap.xml", "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    # صفحة 404 حقيقية بدل نسخة من الصفحة الرئيسية
    _404 = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>الصفحة غير موجودة | أسعار الذهب في الخليج</title><meta name="robots" content="noindex,follow"></head>
<body style="margin:0;font-family:system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif;background:#f7f5ef;color:#1d1d1b;line-height:1.8">
<header style="background:#0f3d2e;color:#fff;padding:18px 16px"><div style="max-width:900px;margin:0 auto"><a href="/" style="color:#fff;text-decoration:none;font-size:22px;font-weight:700">أسعار الذهب في الخليج</a></div></header>
<main style="max-width:900px;margin:0 auto;padding:40px 16px">
<h1 style="font-size:28px;margin:0 0 12px">الصفحة غير موجودة</h1>
<p style="font-size:17px;margin:0 0 24px">الرابط الذي فتحته غير موجود في الموقع، وقد يكون قديماً أو مكتوباً بشكل خاطئ.</p>
<h2 style="font-size:19px;margin:0 0 10px">صفحات الموقع</h2>
<ul style="font-size:17px;margin:0 0 24px;padding-inline-start:22px">
<li><a href="/">الرئيسية</a></li>
<li><a href="/sa">السعودية</a></li>
<li><a href="/ae">الإمارات</a></li>
<li><a href="/kw">الكويت</a></li>
<li><a href="/qa">قطر</a></li>
<li><a href="/bh">البحرين</a></li>
<li><a href="/om">عمان</a></li>
<li><a href="/all">فهرس كل الصفحات</a></li>
</ul>
</main></body></html>"""
    open("404.html", "w", encoding="utf-8").write(_404)

    # IndexNow: إبلاغ Bing وYandex بكل عنوان عند كل بناء، بلا حساب ولا تكلفة
    IK = "c47d1b9e2a6f8350d9b4e7a1c62f0b83"
    open(IK + ".txt", "w", encoding="utf-8").write(IK)
    try:
        import json as _json, urllib.request as _ur
        pl = [BASE + ("" if f == "index.html" else f[:-5]) for f in pages]
        rq = _ur.Request("https://api.indexnow.org/indexnow",
                         data=_json.dumps({"host": "asaar-alkhaleej.pages.dev", "key": IK,
                                           "keyLocation": f"{BASE}{IK}.txt", "urlList": pl}).encode(),
                         headers={"Content-Type": "application/json; charset=utf-8"})
        with _ur.urlopen(rq, timeout=15) as rs:
            print("indexnow", rs.status, len(pl))
    except Exception as e:
        print("indexnow failed", e)
    open("_headers", "w", encoding="utf-8").write("/*\n  Cache-Control: public, max-age=0, must-revalidate\n")
    print(f"gold {usd_per_oz} USD/oz -> {usd_per_g:.2f} USD/g; fx {fx_date}; pages {len(pages)}")


if __name__ == "__main__":
    main()
