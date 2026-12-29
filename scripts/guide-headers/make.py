"""Guide header images: one page() call per guide, all in the Play listing's style.

  bash scripts/guide-headers/render.sh <slug> [<slug>.<lang> ...]   # nothing = all of them

Writes static/images/blog/<slug>-header.png, or <slug>-header-<lang>.png for a translation.
Guides that exist in several languages have their texts in text.py; the others here. Fonts, map and photo come from the
crookcatcher-tools repo, which has to be checked out next to this one.
page(slug, headline, subtitle, extra css, phone screen, card, headline size)
"""
import sys
from pathlib import Path
from text import TEXT
HERE=Path(__file__).resolve().parent
A=(HERE.parents[2]/"crookcatcher-tools/cc-screenshots/assets/dark").as_uri(); ICONS=(HERE/"icons").as_uri(); D=sys.argv[1]
P=dict(lock="M6 22q-.82 0-1.41-.59T4 20V10q0-.82.59-1.41T6 8h1V6q0-2.08 1.46-3.54T12 1t3.54 1.46T17 6v2h1q.82 0 1.41.59T20 10v10q0 .82-.59 1.41T18 22zm6-5q.82 0 1.41-.59T14 15t-.59-1.41T12 13t-1.41.59T10 15t.59 1.41T12 17M9 8h6V6q0-1.25-.88-2.12T12 3t-2.12.88T9 6z",
pin="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5a2.5 2.5 0 010-5 2.5 2.5 0 010 5z",
cam="M9 3 7.17 5H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2h-3.17L15 3H9zm3 15a5 5 0 110-10 5 5 0 010 10zm0-1.8a3.2 3.2 0 100-6.4 3.2 3.2 0 000 6.4z",
search="M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0a4.5 4.5 0 110-9 4.5 4.5 0 010 9z")
def ic(n,s,c): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="{c}" style="flex-shrink:0"><path d="{P[n]}"/></svg>'
BASE=""".ph{position:absolute;left:872px;top:64px;width:560px;height:900px;border:10px solid #3A453F;border-radius:72px;background:#121815;padding:62px 40px 0;overflow:hidden}
.h{font-size:46px;font-weight:600;margin-bottom:26px}.r{height:104px;display:flex;align-items:center;justify-content:space-between;font-size:35px;font-weight:500;border-bottom:2px solid #243029}
.tg{width:88px;height:50px;border-radius:25px;background:#5EE08F;padding:6px;display:flex;justify-content:flex-end}.tg i{width:38px;height:38px;border-radius:50%;background:#0E1310}
.o{position:absolute;left:812px;top:596px;width:680px;height:156px;display:flex;align-items:center;gap:30px;padding:0 36px}.o b{font-size:42px;font-weight:600;display:block}.o span{font-size:34px;font-weight:600}"""
G="#5EE08F";R="#FFB4AB"
# Fonts for scripts that Nexa and IBM Plex Sans don't cover
FONT={"ar":"IBM Plex Sans Arabic","ja":"IBM Plex Sans JP"}
LANG="en"
# Shrinks text that is too wide for its place. Anything that still doesn't fit gets a magenta
# bar across the top of the image, which render.sh reports.
FIT="""<script>
const w=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width};
const size=e=>parseFloat(getComputedStyle(e).fontSize);let bad=0;
function fit(list,max,min){list=[...list];if(!list.length)return;
  list.forEach(e=>e.style.whiteSpace='nowrap');let f=size(list[0]);
  while(list.some(e=>w(e)>max)&&f>min){f-=.5;list.forEach(e=>e.style.fontSize=f+'px')}
  if(list.some(e=>w(e)>max+1))bad=1}
const $=q=>document.querySelectorAll(q);
Promise.all([new Promise(r=>onload=r),document.fonts.ready]).then(()=>document.fonts.ready).then(()=>{
  fit($('h1'),690,68);fit($('.sub'),690,30);fit($('.o b'),500,33);fit($('.o span'),500,27);fit($('.h'),460,34);
  fit($('.ml b'),358,23);fit($('.pw .l'),222,25);fit($('.wr'),460,30);
  const rows=[...$('.r')];if(rows.length){let f=size(rows[0]);rows.forEach(e=>e.style.whiteSpace='nowrap');
    const over=()=>rows.some(e=>{const k=[...e.children].length?e.children:[e];return [...e.childNodes].reduce((a,n)=>{const r=document.createRange();r.selectNode(n);return a+r.getBoundingClientRect().width},0)>(k.length>1?440:460)});
    while(over()&&f>27){f-=.5;rows.forEach(e=>e.style.fontSize=f+'px')} if(over())bad=1}
  if(bad)document.body.insertAdjacentHTML('beforeend','<div style="position:absolute;inset:0 0 auto 0;height:12px;background:#f0f"></div>')})
</script>"""
RTL="""[dir=rtl] .copy{left:auto;right:104px}[dir=rtl] .ph{left:168px}[dir=rtl] .o{left:108px}[dir=rtl] .kp{direction:ltr}"""
def page(n,h,sub,css,right,o,size=106):
    css=BASE+MORE+css+RTL; right=f'<div class="ph">{right}</div>'+o
    name=n if LANG=="en" else f"{n}.{LANG}"; fam=FONT.get(LANG); more=""
    if fam:
        more=f'<link href="https://fonts.googleapis.com/css2?family={fam.replace(" ","+")}:wght@400;500;600;700&display=block" rel="stylesheet">'
        css+=f'html body{{font-family:"IBM Plex Sans","{fam}",sans-serif}}html h1{{font-family:Nexa,"{fam}",sans-serif}}'
    open(f"{D}/{name}.html","w").write(f'''<!doctype html><html lang="{LANG}"{' dir="rtl"' if LANG=="ar" else ""}><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500&display=block" rel="stylesheet">{more}<link href="{A}/dark.css" rel="stylesheet"><style>
html,body{{width:1600px;height:840px}}body{{position:relative}}
.copy{{position:absolute;left:104px;top:0;width:690px;height:840px;display:flex;flex-direction:column;justify-content:center}}
h1{{font-size:106px;line-height:1.06;margin:0 0 30px}}.sub{{margin:0;font-size:38px;font-weight:500}}{css}</style>
<div class="copy"><h1 style="font-size:{size}px">{h}</h1><p class="sub">{sub}</p></div>{right}{FIT}</html>''')
def head(h): return h.replace("|","<br>").replace("{",'<span class="accent">').replace("}","</span>")
def langs(slug):
    """Yields the texts of each language and switches page() to it."""
    global LANG
    for LANG,t in TEXT[slug].items(): yield t
    LANG="en"

P["bell"]="M12 22a2 2 0 002-2h-4a2 2 0 002 2zm6-6v-5c0-3.07-1.63-5.64-4.5-6.32V4a1.5 1.5 0 00-3 0v.68C7.64 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"
P["person"]="M12 12a4 4 0 100-8 4 4 0 000 8zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"
P["img"]="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"
def o(i,c,a,b,bc): return f'<div class="card o">{ic(i,76,c)}<div><b>{a}</b><span style="color:{bc}">{b}</span></div></div>'
tg='<span class="tg"><i></i></span>'
ac=lambda t:f'<span class="accent">{t}</span>'

MORE=""".k{text-align:center;padding-top:26px}.k .c{font-size:150px;font-weight:500;line-height:1.1;letter-spacing:-.03em}.k svg{margin-bottom:10px}.k p{font-size:36px;color:#A3B2A8;line-height:1.35}
.r span.v{color:#A3B2A8}.r .g{display:flex;align-items:center;gap:22px}
.cr{position:absolute;right:26px;bottom:138px;font-size:22px;color:#C9CFCA}.mp{position:absolute;inset:0}
.num{width:50px;height:50px;border-radius:50%;background:#5EE08F;color:#0E1310;font-size:29px;font-weight:600;display:flex;align-items:center;justify-content:center;flex-shrink:0}"""
P["mail"]="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z"
P["phone"]="M17 1H7C5.9 1 5 1.9 5 3v18c0 1.1.9 2 2 2h10c1.1 0 2-.9 2-2V3c0-1.1-.9-2-2-2zm0 18H7V5h10v14z"
P["call"]="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1C10.61 21 3 13.39 3 4c0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"
P["power"]="M13 3h-2v10h2V3zm4.83 2.17l-1.42 1.42A6.92 6.92 0 0119 12a7 7 0 11-11.41-5.41L6.17 5.17A8.93 8.93 0 003 12a9 9 0 1018 0c0-2.74-1.23-5.18-3.17-6.83z"
P["air"]="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"
P["chat"]="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"
P["cardi"]="M20 4H4c-1.11 0-2 .89-2 2v12c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"
P["music"]="M12 3v10.55A4 4 0 1014 17V7h4V3h-6z"
P["folder"]="M10 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2h-8l-2-2z"
P["shield"]="M12 1 3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4z"
W="#F2F5F2"; M="#A3B2A8"
CK='<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#5EE08F" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12l5 5L20 6"/></svg>'
H=lambda t,m=26:f'<div class="h" style="margin-bottom:{m}px">{t}</div>'
row=lambda l,r="":f'<div class="r">{l}{r}</div>'
g=lambda i,t,c=W:f'<span class="g">{ic(i,44,c)}{t}</span>'
v=lambda t,c=M:f'<span class="v" style="color:{c}">{t}</span>'
nr=lambda n,t,r="":row(f'<span class="g"><span class="num">{n}</span>{t}</span>',r)
def mapp(pos,x,y,sz=270): return f'<div class="mp" style="background:url({A}/map.jpg) {pos}"></div><div style="position:absolute;left:{x}px;top:{y}px;width:{sz}px;height:{sz}px;margin:-{sz//2}px;border-radius:50%;background:rgba(94,224,143,.2);border:3px solid rgba(94,224,143,.6)"></div><div style="position:absolute;left:{x-90}px;top:{y-165}px">{ic("pin",180,G)}</div>'
CR='<div class="cr">Map data © Google</div>'

page("anti-theft-apps-android","Anti-theft<br>apps for<br>"+ac("Android."),"What’s built in and what to add","",H("Theft protection")+"".join(row(t,tg) for t in("Theft Detection Lock","Offline Device Lock","Remote Lock")),o("cam",R,"Photo of the thief","Not built in",R))
for t in langs("best-intruder-selfie-apps-android"): page("best-intruder-selfie-apps-android",head(t["h"]),t["s"],".r{height:76px}",H(t["t"],8)+"".join(row(n,f'<span class="g" style="color:{c};gap:14px">{ic(i,38,c)}{w}</span>') for n,i,w,c in(("CrookCatcher","mail",t["mail"],G),("Lockwatch","mail",t["mail"],G),("WTMP","phone",t["phone"],M),("Third Eye","phone",t["phone"],M),("Hidden Eye","phone",t["phone"],M))),o("mail",G,t["a"],t["b"],G),98)
bt=lambda i,t,c:f'<div style="text-align:center"><div style="width:150px;height:150px;border-radius:50%;background:{c};display:flex;align-items:center;justify-content:center;margin:0 auto 14px">{ic(i,76,"#0E1310" if c!="#2A3630" else W)}</div><span class="l">{t}</span></div>'
for t in langs("block-power-menu"): page("block-power-menu",head(t["h"]),t["s"],".pw{display:flex;justify-content:space-around;padding-top:130px;font-size:34px;font-weight:500}",'<div class="pw">'+bt("power",t["off"],R)+bt("air",t["air"],"#2A3630")+'</div>',o("lock",G,t["a"],t["b"],G),98)
def two(t,a,b): return f'<div class="r"><span>{t}</span><span class="g" style="gap:0"><i>{a}</i><i>{b}</i></span></div>'
app=lambda f,t:f'<div class="app"><img src="{ICONS}/{f}.png"><b>{t}</b></div>'
page("crookcatcher-vs-lockwatch","Lockwatch vs<br>"+ac("CrookCatcher."),"Two thief catcher apps compared",".aps{display:flex;justify-content:space-between;align-items:flex-start;padding-top:96px;margin:0 -8px}.app{width:204px;text-align:center}.app img{width:196px;height:196px;border-radius:44px;display:block;margin:0 auto 24px}.app img[src*='com.harteg']{box-shadow:0 0 0 4px #4A5750}.app b{font-size:33px;font-weight:600}.vs{font-size:34px;font-weight:600;color:#A3B2A8;margin-top:76px}",f'<div class="aps">{app("com.bloketech.lockwatch","Lockwatch")}<span class="vs">vs</span>{app("com.harteg.crookcatcher","CrookCatcher")}</div>',o("cam",G,"Photo after a wrong PIN","Free in both apps",G),88)
keys="".join(f"<b>{k}</b>" for k in "123456789")
for t in langs("failed-unlock-attempts-android"): page("failed-unlock-attempts-android",head(t["h"]),t["s"],".kp{display:grid;grid-template-columns:repeat(3,112px);gap:16px 34px;justify-content:center;margin-top:28px}.kp b{height:92px;border-radius:46px;background:#202A25;font-size:44px;font-weight:500;display:flex;align-items:center;justify-content:center}.dt{display:flex;gap:24px;justify-content:center;margin-top:26px}.dt i{width:24px;height:24px;border-radius:50%;background:#FFB4AB}",f'<div style="text-align:center;font-size:42px;font-weight:600;color:{R}"><span class="wr">{t["w"]}</span></div><div class="dt"><i></i><i></i><i></i><i></i></div><div class="kp">{keys}</div>',o("search",R,t["a"],t["b"],R),98)
apps=[("cam","#56616B"),("img","#D9822B"),("cardi","#2E7D52"),("call","#3A6DB5"),("music","#B5445A"),("folder","#C29A2E"),("pin","#38855F"),("chat","#3A6DB5"),("mail","#B5445A")]
page("fake-home-screen-android","Set up a<br>fake "+ac("home<br>screen."),"What a thief sees after a wrong PIN",".ap{display:grid;grid-template-columns:repeat(3,112px);gap:32px 46px;justify-content:center}.ap div{height:112px;border-radius:32px;display:flex;align-items:center;justify-content:center}",'<div class="ap">'+"".join(f'<div style="background:{c}">{ic(i,60,"#fff")}</div>' for i,c in apps)+'</div>',o("cam",G,"Nothing here opens","A tap can take a photo",G))
for t in langs("find-stolen-android-phone"): page("find-stolen-android-phone",head(t["h"]),t["s"],"",mapp("60% 0%/1300px auto",270,300)+CR,o("person",R,t["a"],t["b"],R),92)
lk=ic("lock",42,G)
for t in langs("lock-apps-android"): page("lock-apps-android",head(t["h"]),t["s"],"",H(t["t"])+"".join(row(g(i,n),lk) for i,n in zip(("img","chat","cardi"),t["r"])),o("person",R,t["a"],t["b"],R))
page("lock-screen-message-android","Put a message<br>on your "+ac("lock<br>screen."),"For a lost or stolen phone",".ms{margin:34px -8px 0;padding:26px 20px;border-radius:28px;background:#F2F5F2;color:#0E1310;font-size:35px;font-weight:600;line-height:1.3;text-align:center}",'<div class="k" style="padding-top:20px"><div class="c">10:36</div></div><div class="ms">This phone is lost.<br>Please call 555 0100.</div>',o("cam",G,"Or show their own photo","After a wrong PIN",G),90)
page("phone-stolen-australia","Phone stolen<br>in "+ac("Australia?"),"What to do in the first 10 minutes",".r{height:98px}",H("First 10 minutes",14)+"".join(nr(i+1,t) for i,t in enumerate(("Get to safety","Lock it remotely","Call your provider","Call your bank"))),o("call",G,"Police: 131 444","000 in an emergency",R),98)
page("phone-stolen-uk","Phone stolen<br>in the "+ac("UK?"),"What to do in the first 10 minutes",".r{height:98px}",H("First 10 minutes",14)+"".join(nr(i+1,t) for i,t in enumerate(("Get to safety","Lock it remotely","Call your network","Call your bank"))),o("call",G,"Police: 101","999 in an emergency",R),98)
for t in langs("pixel-who-tried-to-unlock"): page("pixel-who-tried-to-unlock",head(t["h"]),t["s"],".ck{font-size:250px;line-height:.86;font-weight:500;text-align:center;letter-spacing:-.03em;color:#F2F5F2}",'<div class="ck">10<br>35</div>',o("lock",R,t["a"],t["b"],R),98)
for t in langs("samsung-find-stolen-phone"): page("samsung-find-stolen-phone",head(t["h"]),t["s"],".sh{position:absolute;left:0;right:0;top:310px;bottom:0;background:#121815;padding:14px 40px;border-top:2px solid #243029}.sh .r{height:100px}",mapp("62% 14%/900px auto",270,205,200)+CR.replace('class="cr"','class="cr" style="bottom:auto;top:272px;right:10px;font-size:20px;background:#212121;padding:2px 8px;border-radius:6px"')+'<div class="sh">'+row(g("bell",t["r"][0],G))+row(g("lock",t["r"][1],G))+'</div>',o("power",R,t["a"],t["b"],R),88)
pts=[(x,y) for y in(60,210,360) for x in(60,210,360)]
pat='<svg width="420" height="420" viewBox="0 0 420 420" style="display:block;margin:0 auto"><path d="M60 60L210 60L360 210L210 210L60 360L210 360" fill="none" stroke="#FFB4AB" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'+"".join(f'<circle cx="{x}" cy="{y}" r="17" fill="{R if (x,y) in((60,60),(210,60),(360,210),(210,210),(60,360),(210,360)) else W}"/>' for x,y in pts)+'</svg>'
for t in langs("samsung-who-tried-to-unlock"): page("samsung-who-tried-to-unlock",head(t["h"]),t["s"],"",pat,o("lock",R,t["a"],t["b"],R),98)
for t in langs("see-who-tried-to-unlock-your-phone"): page("see-who-tried-to-unlock-your-phone",head(t["h"]),t["s"],".ml{display:flex;align-items:center;gap:22px;margin-bottom:26px}.ml b{display:block;font-size:35px;font-weight:600;line-height:1.2}.ml span{font-size:28px;color:#A3B2A8}.ava{width:80px;height:80px;border-radius:50%;background:#5EE08F;display:flex;align-items:center;justify-content:center;flex-shrink:0}.ph{padding-top:40px}.ml b{font-size:29px!important;white-space:nowrap}.o{top:630px}.fc{height:760px;margin:0 -40px;background:url("+A+"/intruder.jpg) 50% -118px/100% auto no-repeat}",f'<div class="ml"><div class="ava">{ic("mail",44,"#0E1310")}</div><div><b>{t["m"].replace("|","<br>")}</b></div></div><div class="fc"></div>',o("pin",G,t["a"],t["b"],G),92)
page("signs-someone-went-through-your-phone","Did someone<br>go through<br>"+ac("your phone?"),"Seven places to check",".n{font-size:120px;font-weight:600;line-height:1}.m{font-size:34px;color:#A3B2A8;margin-bottom:22px}",H("Times opened",18)+'<div class="n">47</div><div class="m">today</div>'+row("Messages",v(9))+row("Browser",v(6)),o("img",R,"Photos opened 12 times","Was that you?",R),98)
page("theft-detection-lock","Theft<br>Detection<br>"+ac("Lock."),"Why your phone locked itself","",f'<div class="k">{ic("lock",84,W)}<div class="c">18:38</div><p>Enter your PIN</p></div>',o("lock",R,"Possible theft detected","Screen locked automatically",G))
for t in langs("top_five_settings"): page("top_five_settings",head(t["h"]),t["s"],".r{height:76px}",H(t["t"],8)+"".join(nr(i+1,n) for i,n in enumerate(t["r"])),o("shield",G,t["a"],t["b"],G),92)
fp='<svg width="330" height="330" viewBox="0 0 100 100" fill="none" stroke="#FFB4AB" stroke-width="4.2" stroke-linecap="round" style="display:block;margin:34px auto 0">'+''.join(f'<path d="{d}"/>' for d in("M50 50V62C50 72 47 80 42 88","M38 86C41 79 40 70 40 60V50A10 10 0 0160 50V62C60 73 58 82 54 92","M28 80C31 74 30 66 30 58V50A20 20 0 0170 50V60C70 71 69 80 66 89","M19 71C21 66 20 60 20 50A30 30 0 0135 24","M43 21A30 30 0 0180 50V60C80 68 79.500 74 78 80","M14 34A40 40 0 0186 34"))+'</svg>'
for t in langs("who-touched-my-phone"): page("who-touched-my-phone",head(t["h"]),t["s"],"",fp,o("search",R,t["a"],t["b"],R),98)
page("xiaomi-who-tried-to-unlock","Who tried to<br>unlock your<br>"+ac("Xiaomi?"),"Also for Redmi and POCO","",H("CrookCatcher")+row("Background autostart",tg)+f'<div class="r" style="height:150px"><span>Battery<br><small style="font-size:30px;color:{G}">No restrictions</small></span></div>',o("cam",G,"Photo after a wrong PIN","With these two settings on",G),98)
