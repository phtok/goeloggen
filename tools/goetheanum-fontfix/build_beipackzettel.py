import cairosvg, os, re
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont
FD="assets/fonts/goetheanum/Fonts/"; VF="assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v3.0.otf"
def L(p): ft=TTFont(p);return (ft,ft.getGlyphSet(),ft.getBestCmap(),ft["head"].unitsPerEm)
KP=FD+"Goetheanum-Schrift-v3.0-Klar.otf"; LAP=FD+"Goetheanum-Schrift-v3.0-Laut.otf"; LEP=FD+"Goetheanum-Schrift-v3.0-Leise.otf"; DEP=FD+"Goetheanum-Schrift-v3.0-Deutlich.otf"; RUP=FD+"Goetheanum-Schrift-v3.0-Ruhig.otf"
K=L(KP); LA=L(LAP); LE=L(LEP); D=L(DEP); RU=L(RUP)
def varL(w):
    ft=TTFont(VF); instantiateVariableFont(ft,{"wght":w},inplace=True); return (ft,ft.getGlyphSet(),ft.getBestCmap(),ft["head"].unitsPerEm)
IC=L(FD+"Goetheanum-Icons-v3.0.otf")
# HarfBuzz fonts for real shaping (ligatures + OT features)
def hbfont(path):
    blob=hb.Blob.from_file_path(path); face=hb.Face(blob); return hb.Font(face)
HB={"Klar":hbfont(KP),"Laut":hbfont(LAP),"Leise":hbfont(LEP)}
S=[]
def txt(F,s,size,x,y,fill="#23272b"):
    ft,gs,cmap,upm=F; sc=size/upm; cx=x
    for ch in s:
        gn=cmap.get(ord(ch))
        if not gn: cx+=size*0.3; continue
        p=SVGPathPen(gs); gs[gn].draw(p)
        d=p.getCommands()
        if d: S.append(f'<g transform="translate({cx:.2f},{y:.2f}) scale({sc:.5f},{-sc:.5f})"><path d="{d}" fill="{fill}"/></g>')
        cx+=gs[gn].width*sc
    return cx
def tw(F,string,size):
    ft,gs,cmap,upm=F; sc=size/upm; w=0
    for ch in string:
        gn=cmap.get(ord(ch)); w+= (gs[gn].width*sc) if gn else size*0.3
    return w
def rtxt(F,string,size,xr,y,fill):
    txt(F,string,size,xr-tw(F,string,size),y,fill)
def shape(F,hbf,s,size,feats):
    # returns (glyph-draw list relative to x=0, total advance) at given size
    ft,gs,cmap,upm=F; sc=size/upm
    buf=hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
    hb.shape(hbf,buf,feats); cx=0.0; out=[]
    for inf,pos in zip(buf.glyph_infos,buf.glyph_positions):
        gn=ft.getGlyphName(inf.codepoint); p=SVGPathPen(gs); gs[gn].draw(p); d=p.getCommands()
        if d: out.append((cx+pos.x_offset*sc, pos.y_offset*sc, d))
        cx+=pos.x_advance*sc
    return out,cx
def stxt(F,hbf,s,size,x,y,feats=None,fill="#23272b"):
    parts,adv=shape(F,hbf,s,size,feats or {}); sc=size/(F[3])
    for gx,gy,d in parts:
        S.append(f'<g transform="translate({x+gx:.2f},{y-gy:.2f}) scale({sc:.5f},{-sc:.5f})"><path d="{d}" fill="{fill}"/></g>')
    return x+adv
def icon(slug,size,x,y):
    f=f"assets/fonts/goetheanum/Icons-Einzeldateien/svg/{slug}.svg"
    if not os.path.exists(f): return
    inner=open(f).read(); vb=re.search(r'viewBox="([^"]+)"',inner).group(1); path=re.search(r'(<path[^>]+/>)',inner).group(1)
    S.append(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}">{path}</svg>')

W,H=842,595; M=48
S.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#ffffff"/>')
# Title
txt(LA,"Goetheanum Schriften",30,M,76,"#23272b")
txt(K,"Die Hausschrift der Goetheanum Kommunikation",10.5,M,95,"#a07a33")
S.append(f'<line x1="{M}" y1="110" x2="{W-M}" y2="110" stroke="rgba(20,24,28,.12)"/>')

# left column cards (4 statics)
LX=M; LW=360
def card(x,y,w,h):
    S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="none" stroke="rgba(20,24,28,.14)"/>')
# fünf Schnitte in der Leiter-Ordnung: Leise · Ruhig · Klar · Deutlich · Laut
cards=[("Leise",LE,"‹Goetheanum Kultur und Dialog›","Leise Auszeichnung – nicht für Fließtext-Mengen.","Office · Cmd+I"),
       ("Ruhig",RU,"‹Goetheanum Lesestimme im Text›","Ruhiger Lese- und Lauftext – die Buch-Zwischenstimme.","Lesetext · 350"),
       ("Klar",K,"‹Goetheanum Kommunikation im Alltag›","Standard: Korrespondenz, Formulare, Lauftext.","Office · Regular"),
       ("Deutlich",D,"‹Goetheanum Programm Heute›","Titel und Header – die ruhige Auszeichnung.","Titel · 580"),
       ("Laut",LA,"‹Goetheanum Achtung Hinweis›","Inline-Fett, Hervorhebung, Signaletik.","Office · Cmd+B")]
y=128
for nm,F,sample,role,off in cards:
    card(LX,y,LW,70)
    txt(K,nm,11.5,LX+16,y+20,"#23272b"); rtxt(K,off,9,LX+LW-16,y+20,"#a07a33")
    txt(F,sample,17,LX+16,y+48,"#23272b")
    txt(K,role,9,LX+16,y+63,"#737a80")
    y+=80

# right column: Variable + Icons
RX=M+LW+22; RW=360
# Variable card — größer, mehr Luft zwischen den Schnitten
vy=128; vh=250
card(RX,vy,RW,vh)
txt(K,"Variable Font",12,RX+16,vy+26,"#23272b"); rtxt(K,"Achse 190–725",9.5,RX+RW-16,vy+26,"#a07a33")
for i,(w,lab) in enumerate([(190,"Flüstern"),(280,"Leise"),(365,"Ruhig"),(450,"Klar"),(525,"Deutlich"),(600,"Laut"),(725,"Schreien")]):
    yy=vy+58+i*26
    txt(varL(w),"Goetheanum flexibel",15,RX+16,yy,"#23272b")
    rtxt(K,lab,8.5,RX+RW-16,yy,"#9aa1a7")
txt(K,"Sieben benannte Schnitte, stufenlos von Flüstern bis Schreien.",9.5,RX+16,vy+vh-14,"#737a80")
# Icons card — unten bündig mit der Leise-Box (y=506)
iy=vy+vh+12; ih=116
card(RX,iy,RW,ih)
txt(K,"Icons",12,RX+16,iy+26,"#23272b"); rtxt(K,"81 Piktogramme",9.5,RX+RW-16,iy+26,"#a07a33")
demo=["goetheanum-badge","garderobe","wlan","treppe","wc-rollstuhl","keine-hunde","pfeil-hoch","kompass-1"]
for i,sl in enumerate(demo):
    icon(sl,30,RX+16+i*42,iy+44)
txt(K,"Tastatur-Belegung Seite 3–4. Einzeln als SVG/PNG/PDF.",9.5,RX+16,iy+ih-28,"#737a80")
txt(K,"Pfeile & Kompass: eigener Font ‹Goetheanum Pfeile›, Seite 5.",9.5,RX+16,iy+ih-14,"#737a80")

# footer
S.append(f'<line x1="{M}" y1="540" x2="{W-M}" y2="540" stroke="rgba(20,24,28,.10)"/>')
txt(K,"Goetheanum Schriften Version 3.0 · Goetheanum Kommunikation, basierend auf Titillium (Urbino, SIL OFL).",9,M,557,"#737a80")
txt(K,"Ausbau & Optimierung 2026 durch Philipp Tok. Piktogramme und Icons u. a. von Severin Geißler und Philipp Tok.",9,M,570,"#737a80")
S.append("</svg>")
open("/tmp/beipack_p1.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p1.svg",write_to="/tmp/beipack_p1.pdf")
cairosvg.svg2png(url="/tmp/beipack_p1.svg",write_to="/tmp/beipack_p1.png",output_width=1100)
print("page1 rendered")

# ============================ PAGE 2 — Neu in 2.6 ============================
S=[]
S.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#ffffff"/>')
txt(LA,"Ligaturen & Sonderzeichen",30,M,76,"#23272b")
txt(K,"In den Schnitten Leise, Ruhig, Klar, Deutlich und Laut",10.5,M,95,"#a07a33")
S.append(f'<line x1="{M}" y1="110" x2="{W-M}" y2="110" stroke="rgba(20,24,28,.12)"/>')

# --- left: f-Ligaturen ---
LX=M; LW=360; ly=128; lh=300
card(LX,ly,LW,lh)
txt(K,"f-Ligaturen",12,LX+16,ly+26,"#23272b"); rtxt(K,"liga · calt",9.5,LX+LW-16,ly+26,"#a07a33")
# the four ligatures, large, shaped individually (liga on)
cx=LX+18
for lg in ["ff","fi","fl","ft"]:
    cx=stxt(K,HB["Klar"],lg,40,cx,ly+82,{"liga":True}); cx+=22
txt(K,"ff   fi   fl   ft — automatisch beim Tippen",9,LX+18,ly+104,"#9aa1a7")
txt(K,"im Wort",9,LX+18,ly+140,"#737a80")
stxt(K,HB["Klar"],"schaffen · Auflage · Grafik",21,LX+18,ly+166,{"liga":True,"calt":True})
txt(K,"am Wortende (calt schwingt über)",9,LX+18,ly+200,"#737a80")
stxt(K,HB["Klar"],"der Stoff, das Schiff, ein Pfiff.",21,LX+18,ly+226,{"liga":True,"calt":True})
txt(K,"Standard-Ligaturen, automatisch aktiv. In InDesign:",9,LX+18,ly+264,"#737a80")
txt(K,"OpenType › Ligaturen. Office setzt sie selbst.",9,LX+18,ly+278,"#737a80")

# --- right: Sonderzeichen (4 Reihen, luftig; Label weit über der Zeile) ---
RX=M+LW+22; RW=360; ry=128; rh=300
card(RX,ry,RW,rh)
txt(K,"Sonderzeichen",12,RX+16,ry+26,"#23272b"); rtxt(K,"Maße · Ziffern · Pfeile",9.5,RX+RW-16,ry+26,"#a07a33")
def row(yy,label,draw):
    txt(K,label,9,RX+18,yy-22,"#9aa1a7"); draw(yy)
def eszline(y):
    cx=txt(K,"STRASSE",18,RX+18,y,"#23272b")
    cx=txt(K,"  →  ",13,cx,y,"#a07a33")
    txt(K,"STRAẞE",18,cx,y,"#23272b")
row(ry+70,"Versaleszett ẞ (U+1E9E) — für den Versalsatz",eszline)
row(ry+113,"Prime & Doppelprime — Fuß/Zoll, Bogenminute (kein Apostroph)",
    lambda y: txt(K,"47° 32′ 18″  ·  5′ 11″  ·  f′(x)",19,RX+18,y,"#23272b"))
def zline(y):
    cx=txt(K,"0,75 kg · 0761",18,RX+18,y,"#23272b")
    cx=txt(K,"  →  ",13,cx,y,"#a07a33")
    stxt(K,HB["Klar"],"0,75 kg · 0761",18,cx,y,{"zero":True},"#23272b")
row(ry+156,"Schlummernde 0 (zero) — gegen Verwechslung mit O",zline)
row(ry+199,"Kurzziffern (onum) — Mediävalziffern im Fließtext",
    lambda y: stxt(K,HB["Klar"],"0123456789 · im Jahr 1923",18,RX+18,y,{"onum":True},"#23272b"))
row(ry+242,"Kapitälchen (smcp / c2sc)",
    lambda y: stxt(K,HB["Klar"],"Goetheanum Dornach",18,RX+18,y,{"smcp":True},"#23272b"))
row(ry+285,"Pfeile ← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙ — der Strich folgt dem Schnitt",
    lambda y: txt(K,"Ausgang → Saal 12 ↑  ·  ← zurück",18,RX+18,y,"#23272b"))

# --- bottom: Strichvergleich (volle Breite) ---
sy=440; sh=90
card(M,sy,W-2*M,sh)
txt(K,"Striche",12,M+16,sy+24,"#23272b"); rtxt(K,"vom Bindestrich bis zum Geviert",9.5,W-M-16,sy+24,"#a07a33")
strokes=[("Bindestrich  -","blau-grün, Schiff-fahrt",lambda y,x: txt(K,"blau-grün, Schiff-fahrt",16,x,y,"#23272b")),
         ("Halbgeviert  –","Seiten 12–18",lambda y,x: txt(K,"Seiten 12–18",16,x,y,"#23272b")),
         ("Geviert  —","das Wort — der Gedanke",lambda y,x: txt(K,"das Wort — der Gedanke",16,x,y,"#23272b")),
         ("Ziffernstrich  ‒","1914‒1918",lambda y,x: stxt(K,HB["Klar"],"1914‒1918",16,x,y,{},"#23272b"))]
cw=(W-2*M)/4
for i,(lab,_,dr) in enumerate(strokes):
    x=M+16+i*cw
    txt(K,lab,9,x,sy+48,"#9aa1a7"); dr(sy+74,x)

# footer
S.append(f'<line x1="{M}" y1="548" x2="{W-M}" y2="548" stroke="rgba(20,24,28,.10)"/>')
txt(K,"Ziffern proportional im Satz, tabellarisch (gleiche Breiten) über tnum. Sonderzeichen über die Glyphentabelle. Ligaturen & Kapitälchen über OpenType, Ligaturen überall Standard.",9,M,563,"#737a80")
txt(K,"Numero-Zeichen bewusst weggelassen — im deutschen Satz gilt „Nr.“.",9,M,576,"#737a80")
S.append("</svg>")
open("/tmp/beipack_p2.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p2.svg",write_to="/tmp/beipack_p2.pdf")
cairosvg.svg2png(url="/tmp/beipack_p2.svg",write_to="/tmp/beipack_p2.png",output_width=1100)
print("page2 rendered")

# ============================ PAGES 3–5 — Tastatur-Belegung ============================
# Reproduzierbar aus den Schriften gerendert (früher eine statische PDF ohne Quelle).
# Quelle der Belegung: icons.json (Piktogramme) und das SCHEMA des Pfeile-Fonts.
# Basis-Ebene und Umschalt-Ebene der Icons; Pfeile & Kompass aus dem eigenen Font
# ‹Goetheanum Pfeile› – der liegt auf normalen Tasten, nicht mehr auf Option/Alt.
import json as _json
ICON_JSON={x["codepoint"]:x for x in _json.load(open("assets/fonts/goetheanum/Icons-Einzeldateien/icons.json"))}
HAVE_ICON=set(int(cp[2:],16) for cp in ICON_JSON)
PF=L(FD+"Goetheanum-Pfeile-v3.0.otf")

# QWERTZ (DE) – (Basiszeichen, Umschaltzeichen) je Taste, Zeilen mit Versatz.
KB_ROWS=[
  (0,  [("1","!"),("2",chr(34)),("3","§"),("4","$"),("5","%"),("6","&"),("7","/"),("8","("),("9",")"),("0","="),("ß","?"),("´","`")]),
  (22, [("q","Q"),("w","W"),("e","E"),("r","R"),("t","T"),("z","Z"),("u","U"),("i","I"),("o","O"),("p","P"),("ü","Ü"),("+","*")]),
  (34, [("a","A"),("s","S"),("d","D"),("f","F"),("g","G"),("h","H"),("j","J"),("k","K"),("l","L"),("ö","Ö"),("ä","Ä"),("#","'")]),
  (58, [("<",">"),("y","Y"),("x","X"),("c","C"),("v","V"),("b","B"),("n","N"),("m","M"),(",",";"),(".",":"),("-","_")]),
]
KW,KH,KG=52,52,7; KB_TOP=176; KB_LEFT=M
FAT_SHIFT={"6":"&","t":"T","u":"U","h":"H"}   # fette Richtungspfeile (Umschalt) – als Gold-Ecke

def cap(x,y,active):
    stroke="rgba(160,122,51,.55)" if active else "rgba(20,24,28,.16)"
    fill="rgba(250,248,244,.7)" if active else "#ffffff"
    S.append(f'<rect x="{x}" y="{y}" width="{KW}" height="{KH}" rx="8" fill="{fill}" stroke="{stroke}"/>')

def gcenter(F,cp,bx,by,bw,bh,target,fill):
    ft,gs,cmap,upm=F; gn=cmap.get(cp)
    if not gn: return False
    bpp=BoundsPen(gs); gs[gn].draw(bpp)
    if not bpp.bounds: return False
    xmin,ymin,xmax,ymax=bpp.bounds; sc=target/upm
    wpx=(xmax-xmin)*sc; hpx=(ymax-ymin)*sc
    # In die Kachel einpassen: übergroße (z. B. Wortmarken) schrumpfen, nie überlaufen.
    maxw=bw-6; maxh=bh-2
    if wpx>maxw: f=maxw/wpx; sc*=f; wpx*=f; hpx*=f
    if hpx>maxh: f=maxh/hpx; sc*=f; wpx*=f; hpx*=f
    cx=bx+(bw-wpx)/2-xmin*sc; yy=by+(bh-hpx)/2+ymax*sc
    p=SVGPathPen(gs); gs[gn].draw(p); d=p.getCommands()
    if not d: return False
    S.append(f'<g transform="translate({cx:.2f},{yy:.2f}) scale({sc:.5f},{-sc:.5f})"><path d="{d}" fill="{fill}"/></g>')
    return True

def keyboard(F, layer, only_have=None, target=30, fill="#23272b", fat=None):
    for ri,(off,row) in enumerate(KB_ROWS):
        y=KB_TOP+ri*(KH+KG)
        for ci,(bc,sh) in enumerate(row):
            x=KB_LEFT+off+ci*(KW+KG)
            ch=bc if layer=="base" else sh; cp=ord(ch)
            allow=(only_have is None) or (cp in only_have)
            active=allow and (F[2].get(cp) is not None)
            cap(x,y,active)
            txt(K,bc,7,x+6,y+13,"#b0b6bc")            # kleine Tasten-Marke (Grundzeichen)
            if active: gcenter(F,cp,x,y+10,KW,KH-14,target,fill)
            # Zweitzeichen oben rechts, Gold: der fette Pfeil (Umschalt) – wie im Web.
            if fat and layer=="base" and bc in fat and F[2].get(ord(fat[bc])) is not None:
                gcenter(F,ord(fat[bc]),x+KW-19,y+3,16,15,13,"#a07a33")

def kbpage(title,sub,render,foot1,foot2=None):
    global S; S=[]
    S.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#ffffff"/>')
    txt(LA,title,30,M,76,"#23272b"); txt(K,sub,10.5,M,95,"#a07a33")
    S.append(f'<line x1="{M}" y1="110" x2="{W-M}" y2="110" stroke="rgba(20,24,28,.12)"/>')
    render()
    S.append(f'<line x1="{M}" y1="548" x2="{W-M}" y2="548" stroke="rgba(20,24,28,.10)"/>')
    txt(K,foot1,9,M,563,"#737a80")
    if foot2: txt(K,foot2,9,M,576,"#737a80")
    S.append("</svg>")

# --- Seite 3: Piktogramme ohne Text (Grund-Ebene) ---
def render3():
    keyboard(IC,"base",only_have=HAVE_ICON)
    txt(K,"Gold umrandet = belegt. Ohne Umschalt tippen. Badge invers liegt auf ‹1›, Badge auf ‹2›.",9.5,M,458,"#737a80")
kbpage("Piktogramme – ohne Text","Grund-Ebene: Piktogramme auf den Klein- und Ziffern-Tasten",render3,
       "Font ‹Goetheanum Icons› aktiv setzen, dann tippen. Gleiche Belegung wie die Einzeldateien (SVG/PNG/PDF).",
       "Quelle der Belegung: icons.json. Leere Tasten tragen kein Piktogramm.")
open("/tmp/beipack_p3.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p3.svg",write_to="/tmp/beipack_p3.pdf")
cairosvg.svg2png(url="/tmp/beipack_p3.svg",write_to="/tmp/beipack_p3.png",output_width=1100)
print("page3 rendered")

# --- Seite 4: Piktogramme mit Text (Umschalt-Ebene) ---
def render4():
    keyboard(IC,"shift",only_have=HAVE_ICON)
    txt(K,"Gold umrandet = belegt. Umschalt (Shift) halten und dieselbe Taste tippen – dann mit eingeprägtem Text.",9.5,M,458,"#737a80")
kbpage("Piktogramme – mit Text","Umschalt-Ebene: dieselben Piktogramme mit eingeprägter Beschriftung",render4,
       "Font ‹Goetheanum Icons› aktiv setzen, Umschalt halten, tippen. Nur als Webfont – nicht als Einzeldatei.",
       "Quelle der Belegung: icons.json (Gruppe piktogramm-text). Leere Tasten tragen kein Piktogramm.")
open("/tmp/beipack_p4.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p4.svg",write_to="/tmp/beipack_p4.pdf")
cairosvg.svg2png(url="/tmp/beipack_p4.svg",write_to="/tmp/beipack_p4.png",output_width=1100)
print("page4 rendered")

# --- Seite 5: Pfeile & Kompass – Doppelbeschriftung (dünn tippen, fett per Umschalt) ---
def render5():
    keyboard(PF,"base",fat=FAT_SHIFT)        # dünn gross, fett als Gold-Ecke oben rechts (wie im Web)
    txt(K,"Eigener Font ‹Goetheanum Pfeile›: Taste tippen. Der kleine Gold-Pfeil oben rechts = mit Umschalt (fett).",9.5,M,458,"#737a80")
kbpage("Pfeile & Kompass","Eigener Font ‹Goetheanum Pfeile› – auf normalen Tasten, nicht Option/Alt",render5,
       "Grund: dünne Pfeile (6 t u h), gebogene (2 0 q e o ü s ö), Kompass (y x c v). Umschalt (Gold-Ecke): fette Pfeile.",
       "Installieren wie die anderen Schnitte. Web: eingebettet, direkt tippbar – siehe icons.html.")
open("/tmp/beipack_p5.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p5.svg",write_to="/tmp/beipack_p5.pdf")
cairosvg.svg2png(url="/tmp/beipack_p5.svg",write_to="/tmp/beipack_p5.png",output_width=1100)
print("page5 rendered")

# --- Seite 6: Listenzeichen in Kreis und Quadrat (Stilsets ss03–ss06, Fassung 2.91) ---
def render6():
    sets=[("ss03","Kreis, Kontur"),("ss04","Kreis, gefüllt"),("ss05","Quadrat, Kontur"),("ss06","Quadrat, gefüllt")]
    cw=(W-2*M-22)/2; ch=176
    for k,(tag,label) in enumerate(sets):
        x=M+(k%2)*(cw+22); y=128+(k//2)*(ch+18)
        card(x,y,cw,ch)
        txt(K,label,12,x+16,y+26,"#23272b"); rtxt(K,tag,9.5,x+cw-16,y+26,"#a07a33")
        f={tag:True}
        stxt(K,HB["Klar"],"A B C D E F G H",19,x+18,y+62,f)
        stxt(K,HB["Klar"],"0 1 2 3 4 5 6 7 8 9",19,x+18,y+96,f)
        stxt(K,HB["Klar"],"10 11 12 47 99",19,x+18,y+130,f)
        cx=txt(K,"Ausgang ",14,x+18,y+160,"#23272b")
        cx=stxt(K,HB["Klar"],"12",14,cx,y+160,f)
        cx=txt(K,", Haus ",14,cx,y+160,"#23272b")
        stxt(K,HB["Klar"],"B",14,cx,y+160,f)
kbpage("Listenzeichen","Buchstaben und Ziffern in Kreis und Quadrat – in allen fünf Schnitten und der Variable",render6,
       "Einschalten: InDesign › OpenType › Stilsets 3–6 · Word › Schriftart › Erweitert › Stilsätze · CSS font-feature-settings: \"ss03\".",
       "Zwei Ziffern allein stehen im selben Kreis bzw. Quadrat (10–99), drei und mehr bleiben einzeln. ① – ㊿, ❶ – ⓴, Ⓐ – Ⓩ zeigen dieselben Formen.")
open("/tmp/beipack_p6.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p6.svg",write_to="/tmp/beipack_p6.pdf")
cairosvg.svg2png(url="/tmp/beipack_p6.svg",write_to="/tmp/beipack_p6.png",output_width=1100)
print("page6 rendered")

# --- Seite 7: Kursiv (Fassung 2.95) ---
KUP=FD+"Goetheanum-Kursiv-v3.0-Klar.otf"; KU=L(KUP)
KVF="assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf"
def kvarL(w):
    ft=TTFont(KVF); instantiateVariableFont(ft,{"wght":w},inplace=True); return (ft,ft.getGlyphSet(),ft.getBestCmap(),ft["head"].unitsPerEm)
def render7():
    lw=360; card(M,128,lw,300)
    txt(K,"Kursiv Klar",12,M+16,154,"#23272b"); rtxt(K,"Werktitel · 440",9.5,M+lw-16,154,"#a07a33")
    txt(KU,"Philosophie der Freiheit",22,M+16,198,"#23272b")
    for i,zeile in enumerate(["ABCDEFGHIJKLMNOPQRSTUVWXYZ","abcdefghijklmnopqrstuvwxyz","1234567890 & € @ % ß ä ö ü"]):
        txt(KU,zeile,14,M+16,236+i*24,"#23272b")
    cx=txt(K,"In der ",13,M+16,334,"#23272b"); cx=txt(KU,"Philosophie der Freiheit",13,cx,334,"#23272b")
    txt(K," fragt Steiner",13,cx,334,"#23272b")
    txt(K,"nach dem Ursprung des freien Handelns.",13,M+16,352,"#23272b")
    txt(K,"Nur für Werktitel im Fliesstext. Betont wird mit Laut, nie kursiv.",9.5,M+16,410,"#737a80")
    rx=M+lw+22; rw=360; card(rx,128,rw,300)
    txt(K,"Kursiv Variabel",12,rx+16,154,"#23272b"); rtxt(K,"Achse 190–725",9.5,rx+rw-16,154,"#a07a33")
    for i,(w,lab) in enumerate([(190,"Flüstern"),(265,"Leise"),(350,"Ruhig"),(440,"Klar"),(580,"Deutlich"),(680,"Laut"),(725,"Schreien")]):
        yy=190+i*30
        txt(kvarL(w),"Goetheanum kursiv",16,rx+16,yy,"#23272b")
        rtxt(K,lab,8.5,rx+rw-16,yy,"#9aa1a7")
    txt(K,"Für die Gestaltung. Gleiche Stufen wie die aufrechte Variable.",9.5,rx+16,410,"#737a80")
kbpage("Kursiv","Goetheanum Kursiv – eigene Familie, nur für Werktitel im Fliesstext",render7,
       "Office: Familie ‹Goetheanum Kursiv› (Cmd+I bleibt Leise). Web: ‹Goetheanum› mit font-style: italic. Gestaltung: ‹Goetheanum Kursiv Variabel›.",
       "Stilsets: ss01 a ohne Fuss, ss02 gerades l. Aus Titillium Sans Pro Italic (Chialab, SIL OFL).")
open("/tmp/beipack_p7.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p7.svg",write_to="/tmp/beipack_p7.pdf")
cairosvg.svg2png(url="/tmp/beipack_p7.svg",write_to="/tmp/beipack_p7.png",output_width=1100)
print("page7 rendered")

# --- Seite 8: Arabisch (Goetheanum Arabisch, Stand 3.0) ---
import io
BS="assets/fonts/goetheanum/Begleitschriften/"
AR_PROBE="الأشكال الحية"
def ar_static(name):
    path=BS+"GoetheanumArabisch%s.ttf"%name
    return L(path),hbfont(path)
def ar_var(w):
    ft=TTFont(BS+"GoetheanumArabisch-Variabel.ttf"); instantiateVariableFont(ft,{"wght":w},inplace=True)
    buf=io.BytesIO(); ft.save(buf); data=buf.getvalue()
    ft=TTFont(io.BytesIO(data))
    return (ft,ft.getGlyphSet(),ft.getBestCmap(),ft["head"].unitsPerEm),hb.Font(hb.Face(hb.Blob(data)))
def artxt(FH,s,size,xr,y,fill="#23272b"):
    """Arabisch geformt (HarfBuzz, RTL) und rechtsbündig an xr gesetzt."""
    F,hbf=FH; _,adv=shape(F,hbf,s,size,{})
    return stxt(F,hbf,s,size,xr-adv,y,{},fill)
def render8():
    lw=360; card(M,128,lw,300)
    txt(K,"Office-Schnitte",12,M+16,154,"#23272b"); rtxt(K,"wie die Hausschrift",9.5,M+lw-16,154,"#a07a33")
    for i,(nm,lab) in enumerate([("Leise","Leise · Kursiv (Cmd+I)"),("Ruhig","Ruhig"),("Klar","Klar · Regular"),
                                 ("Deutlich","Deutlich"),("Laut","Laut · Fett (Cmd+B)")]):
        yy=200+i*44
        txt(K,lab,9.5,M+16,yy-6,"#737a80")
        artxt(ar_static(nm),AR_PROBE,24,M+lw-16,yy)
    rx=M+lw+22; rw=360; card(rx,128,rw,300)
    txt(K,"Arabisch Variabel",12,rx+16,154,"#23272b"); rtxt(K,"Achse 190–725",9.5,rx+rw-16,154,"#a07a33")
    for i,(w,lab) in enumerate([(190,"Flüstern"),(265,"Leise"),(350,"Ruhig"),(440,"Klar"),(580,"Deutlich"),(680,"Laut"),(725,"Schreien")]):
        yy=192+i*31
        txt(K,lab,8.5,rx+16,yy,"#9aa1a7")
        artxt(ar_var(w),AR_PROBE,18,rx+rw-16,yy)
    txt(K,"Für die Gestaltung. Gleiche Stufen wie die aufrechte Variable.",9.5,rx+16,410,"#737a80")
    txt(K,"Griechisch setzt Source Sans 3.",9.5,M+16,410,"#737a80")
kbpage("Arabisch","Goetheanum Arabisch – gleiche Achse, gleiche Schnitte wie die Hausschrift",render8,
       "Office: Familie ‹Goetheanum Arabisch› (Cmd+B = Laut, Cmd+I = Leise), Ruhig und Deutlich eigene Familien. Installer: Zusatz Arabisch.",
       "Web: zweites Gesicht von ‹Goetheanum›, nur für arabische Zeichen. Gestaltung: ‹Goetheanum Arabisch Variabel›. Aus Cairo (SIL OFL).")
open("/tmp/beipack_p8.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p8.svg",write_to="/tmp/beipack_p8.pdf")
cairosvg.svg2png(url="/tmp/beipack_p8.svg",write_to="/tmp/beipack_p8.png",output_width=1100)
print("page8 rendered")

# --- Seite 9: Sprachen (Latein erweitert, Stand 3.0, V2c) ---
def render9():
    sprachen=[("Vietnamesisch","vi","Tiếng Việt có sáu thanh: mạ, mả, mã.","ẤẦẨẪẬ ẮẰẲẴẶ ƠỜỞỠỢ ƯỪỬỮỰ Đ"),
              ("Pinyin","zh-Latn","Zhōngguó rén ài hē chá, lǜsè.","ǖ ǘ ǚ ǜ  Ǖ Ǘ Ǚ Ǜ"),
              ("Hawaiisch, Māori","haw","ʻōlelo Hawaiʻi, Te Whare Wānanga.","ʻ  ā ē ī ō ū  Ā Ē Ī Ō Ū"),
              ("Ewe, Fon, Akan","ee","Ɖevi aɖe ɖe ŋku, ɣe ʋu ƒe nu.","ɔ ɖ ɛ ɣ ʋ ƒ ŋ  Ɔ Ɖ Ɛ Ƒ Ɣ Ʋ")]
    cw=(W-2*M-22)/2; ch=176
    for k,(nm,tag,satz,zs) in enumerate(sprachen):
        x=M+(k%2)*(cw+22); y=128+(k//2)*(ch+18)
        card(x,y,cw,ch)
        txt(K,nm,12,x+16,y+26,"#23272b"); rtxt(K,tag,9.5,x+cw-16,y+26,"#a07a33")
        stxt(K,HB["Klar"],satz,15,x+18,y+62)
        stxt(LA,HB["Laut"],satz,15,x+18,y+90)
        stxt(K,HB["Klar"],zs,19,x+18,y+130)
        txt(K,"Klar · Laut",9,x+18,y+160,"#9aa1a7")
kbpage("Sprachen","Lateinische Schriften: neu Vietnamesisch, Pinyin, Hawaiisch und Westafrika",render9,
       "Alle Zeichen in allen fünf Schnitten, der Variable und Kursiv. Zerlegte Eingabe (Buchstabe + Akzent) setzt sich zum Zeichen zusammen.",
       "Daneben wie bisher Deutsch, Englisch, Französisch, Russisch, Ukrainisch und Arabisch. Griechisch setzt Source Sans 3.")
open("/tmp/beipack_p9.svg","w").write("".join(S))
cairosvg.svg2pdf(url="/tmp/beipack_p9.svg",write_to="/tmp/beipack_p9.pdf")
cairosvg.svg2png(url="/tmp/beipack_p9.svg",write_to="/tmp/beipack_p9.png",output_width=1100)
print("page9 rendered")

# splice: alle neun Seiten frisch gerendert (voll reproduzierbar, keine Fremd-PDF mehr)
from pypdf import PdfReader, PdfWriter
w=PdfWriter()
for n in (1,2,3,4,5,6,7,8,9):
    w.add_page(PdfReader(f"/tmp/beipack_p{n}.pdf").pages[0])
out="assets/fonts/goetheanum/Beipackzettel-Goetheanum-Schriften.pdf"
with open(out,"wb") as f: w.write(f)
print("merged ->",len(PdfReader(out).pages),"Seiten ->",out)
