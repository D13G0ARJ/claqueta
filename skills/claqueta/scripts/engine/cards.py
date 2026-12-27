"""Opening and closing cards, built from the script. No design tool needed."""
from html import escape


def card_html(card, accent="#facc15", lang="en", mobile=False):
    k = .5 if mobile else 1
    points = "".join('<li style="--i:%d"><b>%d</b><span>%s</span></li>' % (i, i + 1, escape(p))
                     for i, p in enumerate(card.get("points", [])))
    kicker = '<div class="kicker">%s</div>' % escape(card["kicker"]) if card.get("kicker") else ""
    text = "<p>%s</p>" % escape(card["text"]) if card.get("text") else ""
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{{margin:0;box-sizing:border-box}}
body{{height:100vh;background:#11151f;color:#f8fafc;font-family:'Segoe UI',system-ui,sans-serif;
  display:flex;flex-direction:column;justify-content:center;padding:0 {150 * k - 45 * mobile}px}}
.clap{{position:absolute;inset:0 0 auto;height:{34 * k}px;
  background:repeating-linear-gradient(115deg,{accent} 0 {64 * k}px,#11151f {64 * k}px {128 * k}px)}}
.kicker{{font-size:{24 * k + 4}px;font-weight:600;color:{accent};margin-bottom:{22 * k}px}}
h1{{font-size:{76 * k}px;line-height:1.08;font-weight:700;letter-spacing:-.025em;max-width:18ch;text-wrap:balance}}
p{{font-size:{30 * k + 2}px;line-height:1.45;color:#a9b4c6;margin-top:{26 * k}px;max-width:42ch}}
ol{{list-style:none;padding:0;margin-top:{44 * k}px;display:grid;gap:{20 * k}px}}
li{{display:flex;align-items:center;gap:{22 * k}px;font-size:{32 * k + 2}px}}
li b{{flex:none;display:grid;place-items:center;width:{50 * k}px;height:{50 * k}px;border-radius:50%;
  background:{accent};color:#11151f;font-size:{25 * k}px}}
.kicker,h1,p,li{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
h1{{animation-delay:.12s}} p{{animation-delay:.24s}} li{{animation-delay:calc(.5s + var(--i)*.35s)}}
@keyframes up{{from{{opacity:0;transform:translateY(22px)}}}}
#cq-cursor{{display:none}}
</style></head><body><div class="clap"></div>{kicker}<h1>{escape(card["title"])}</h1>{text}
{"<ol>" + points + "</ol>" if points else ""}</body></html>"""
