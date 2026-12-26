"""papel_a.py · evidencia en papel: 'sellos' (solicitud que recibe sellos de tinta) y 'estado' (fatura con marcatextos).
La hoja es una superficie 3D de verdad (dobleces y esquinas levantadas) vista con cámara de perspectiva; la profundidad de campo sale de la distancia real de cada punto."""
import cv2, math, os, re, sys, numpy as np
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B); IMG = B+'/img'
sys.path.insert(0, R)
from filme import cl, sua, expo
from html2png import html2png
import evid
ASP = 1.414                     # alto/ancho de la hoja (A4)
CSS_W, CSS_H = 1000, 1414

# ───────────────────────── papeles (HTML → PNG) ─────────────────────────
_CSS = '''<meta charset=utf-8><style>
@font-face{font-family:M;font-weight:500;src:url(file://%(R)s/fonts/Montserrat-Medium.ttf)}@font-face{font-family:M;font-weight:600;src:url(file://%(R)s/fonts/Montserrat-SemiBold.ttf)}
@font-face{font-family:M;font-weight:700;src:url(file://%(R)s/fonts/Montserrat-Bold.ttf)}@font-face{font-family:M;font-weight:800;src:url(file://%(R)s/fonts/Montserrat-ExtraBold.ttf)}
@font-face{font-family:I;font-weight:100 900;src:url(file://%(R)s/fonts/Inter-var.ttf)}@font-face{font-family:H;src:url(file://%(R)s/fonts/GochiHand-Regular.ttf)}
*{box-sizing:border-box;margin:0;padding:0}body{width:1000px;height:1414px;background:#fff;font-family:I;color:#2a313b;position:relative;overflow:hidden}
.a{position:absolute}.l{font-size:12.5px;color:#66707d;letter-spacing:.01em}.t{font-family:M;font-weight:700}.h{font-family:H;color:#24408f;display:inline-block;transform:skewX(-13deg) rotate(-1.2deg);transform-origin:0 100%%}
.px{filter:url(#pix)}</style>''' % {'R': R}
_LOGO = '<svg width=%d height=%d viewBox="0 0 40 40"><rect width=40 height=40 rx=4 fill="#1f3d57"/><path d="M8 29h24M10 26V16M17 26V16M23 26V16M30 26V16M7 14L20 7l13 7z" stroke="#fff" stroke-width=2.4 fill=none stroke-linejoin=round /></svg>'
def _mosaico(w, h, sem, col=(36, 64, 143), c=11):
    """dato tapado con mosaico, como en la referencia"""
    r = np.random.default_rng(sem); o = ''
    for y in range(0, h, c):
        for x in range(0, w, c):
            a = r.random()*.55*(1 if c <= y < h-c else .45)+.06; o += f'<rect x={x} y={y} width={c} height={c} fill="rgb{col}" fill-opacity="{a:.2f}"/>'
    return f'<svg width={w} height={h} style="display:block">{o}</svg>'
def _barras(w, h, sem):
    r = np.random.default_rng(sem); x = 0; o = ''
    while x < w: a = int(r.integers(1, 5)); o += f'<rect x={x} y=0 width={a} height={h} fill="#2a313b"/>'; x += a+int(r.integers(1, 5))
    return f'<svg width={w} height={h}>{o}</svg>'
def _html_solicitud():
    c = lambda x, y, w, h, l, v='', extra='': f'<div class=a style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:1.4px solid #97a3b0;{extra}"><div class=l style="padding:6px 0 0 10px">{l}</div><div class=a style="left:14px;bottom:3px">{v}</div></div>'
    s = lambda y, t: f'<div class="a t" style="left:64px;top:{y}px;width:872px;height:30px;background:#dfe6ec;color:#1f3d57;font-size:15px;line-height:30px;padding-left:12px">{t}</div>'
    ck = lambda x, y, t, on=0: f'<div class=a style="left:{x}px;top:{y}px;font-size:17px;line-height:20px;padding-left:29px;white-space:nowrap"><svg class=a style="left:0;top:0" width=30 height=24 viewBox="0 0 30 24"><rect x=1 y=2 width=17 height=17 fill=none stroke="#5b6673" stroke-width=1.6 />' + ('<path d="M4 9.5c2 2 3 4 4.500 6.500C12 9 17 3 24 -1" stroke="#24408f" stroke-width=2.8 fill=none stroke-linecap=round />' if on else '') + f'</svg>{t}</div>'
    H = lambda t, px=44: f'<span class=h style="font-size:{px}px;line-height:{px*.92}px">{t}</span>'
    firma = '<svg class=a style="left:500px;top:1168px" width=400 height=120 viewBox="0 0 400 120"><path d="M22 84C40 40 66 6 76 14 88 26 46 92 40 98 34 100 60 54 84 50c16-2-6 36 4 36 12 0 20-34 30-34 8 0-6 32 4 32 14 0 22-60 40-76 10-4-20 74-14 78 8 2 20-34 32-34 10 0-8 30 4 30 16 0 20-26 34-28 8 0-2 24 8 24 20 0 40-26 96-34M52 104c90-14 190-22 300-14" fill=none stroke="#24408f" stroke-width=3.2 stroke-linecap=round stroke-linejoin=round /></svg>'
    return _CSS + f'''<body>
<div class=a style="left:64px;top:56px">{_LOGO % (62,62)}</div><div class="a t" style="left:142px;top:58px;font-size:30px;color:#1f3d57;font-weight:800;letter-spacing:-.02em">Banco Exemplo S.A.</div><div class="a l" style="left:143px;top:98px;font-size:14px">Agência 0000 &nbsp;·&nbsp; Atendimento presencial</div>
<div class=a style="left:690px;top:58px">{_barras(246,40,4)}</div><div class="a l" style="left:690px;top:102px;width:246px;text-align:right">Formulário 0000-0 &nbsp; Via única</div>
<div class="a t" style="left:62px;top:150px;font-size:45px;font-weight:800;letter-spacing:-.035em;color:#232a33">Solicitação de abertura de conta</div>
<div class="a l" style="left:64px;top:210px;font-size:15px">Preencher em letra de forma. Entregar pessoalmente na agência, com documento original.</div>
{s(246,'1. Dados do solicitante')}
{c(64,286,872,78,'Nome completo',_mosaico(429,44,3))}
{c(64,364,436,78,'Nacionalidade',H('Colombiana'))}{c(500,364,436,78,'Data de nascimento',_mosaico(198,44,9))}
{c(64,442,436,78,'Documento','<span style="font-size:0"></span>')}{ck(80,476,'RG')}{ck(158,476,'CPF')}{ck(246,476,'Passaporte',1)}{c(500,442,436,78,'Número do documento',_mosaico(264,44,15))}
{c(64,520,654,78,'Endereço',_mosaico(484,44,21))}{c(718,520,218,78,'Cidade',H('São Paulo',36))}
{s(622,'2. Conta solicitada')}
<div class=a style="left:64px;top:662px;width:872px;height:58px;border:1.4px solid #97a3b0"></div>{ck(84,681,'Conta corrente',1)}{ck(286,681,'Conta poupança')}{ck(498,681,'Conta salário')}{ck(690,681,'Conta conjunta')}
{s(744,'3. Documentos apresentados')}
<div class=a style="left:64px;top:784px;width:872px;height:132px;border:1.4px solid #97a3b0"></div>{ck(84,804,'Documento de identidade',1)}{ck(84,840,'Comprovante de residência',1)}{ck(84,876,'Comprovante de renda',1)}{ck(498,804,'Carta de referência',1)}{ck(498,840,'Duas fotos 3 × 4',1)}{ck(498,876,'Visto de permanência',1)}
{s(940,'4. Declaração')}
<div class=a style="left:64px;top:984px;width:872px;font-size:16.5px;line-height:25px;color:#4b5563;text-align:justify">Declaro que as informações prestadas são verdadeiras e autorizo o Banco Exemplo S.A. a conferir os documentos apresentados. Estou ciente de que a abertura da conta depende de análise da agência e de que o banco poderá solicitar novos documentos ou um novo comparecimento, sem prazo determinado para resposta.</div>
<div class=a style="left:64px;top:1254px;width:300px;border-top:1.6px solid #5b6673;padding-top:6px"><span class=l style="font-size:14px">Data</span></div><div class=a style="left:84px;top:1206px">{_mosaico(99,44,31)}</div><div class=a style="left:192px;top:1208px;white-space:nowrap">{H('/ 2012',44)}</div>
<div class=a style="left:470px;top:1254px;width:466px;border-top:1.6px solid #5b6673;padding-top:6px"><span class=l style="font-size:14px">Assinatura do solicitante</span></div>{firma}
<div class="a l" style="left:64px;top:1348px;width:872px;border-top:1px solid #c3cbd3;padding-top:8px;font-size:11.5px">Banco Exemplo S.A. é uma instituição fictícia. Modelo sem valor legal.<span style="float:right">1/1</span></div></body>'''
FILA_Y = (640, 706)             # renglón de intereses en la fatura (px CSS)
FILA_X = (150, 850)
def _html_fatura(tasa):
    mov = [('03/07', 'Supermercado', '182,40'), ('05/07', 'Farmácia', '46,90'), ('09/07', 'Transporte', '38,00'), ('14/07', 'Material escolar', '129,75')]
    f = lambda y, a, b, neg=0: f'<div class=a style="left:150px;top:{y}px;width:700px;height:66px;border-bottom:1.4px solid #c9d1d8;font-size:{31 if neg else 27}px;line-height:66px;padding:0 18px;color:{"#1d232b" if neg else "#4b5563"};font-weight:{650 if neg else 450};letter-spacing:-.012em"><span>{a}</span><span style="float:right;font-variant-numeric:tabular-nums">{b}</span></div>'
    m = ''.join(f'<div class=a style="left:64px;top:{306+36*i}px;width:872px;height:36px;border-bottom:1px solid #dde2e7;font-size:17px;line-height:36px"><span style="display:inline-block;width:70px;color:#66707d">{d}</span>{n}<span style="float:right">{v}</span></div>' for i, (d, n, v) in enumerate(mov))
    return _CSS + f'''<body><div class=a style="left:0;top:0;width:1000px;height:14px;background:#1f3d57"></div>
<div class=a style="left:64px;top:52px">{_LOGO % (56,56)}</div><div class="a t" style="left:134px;top:52px;font-size:27px;font-weight:800;color:#1f3d57;letter-spacing:-.02em">Banco Exemplo S.A.</div><div class="a l" style="left:135px;top:86px;font-size:14px">Cartão de crédito &nbsp;·&nbsp; final 0000</div>
<div class="a t" style="right:64px;top:48px;font-size:39px;font-weight:800;letter-spacing:-.035em">Fatura do cartão</div><div class="a l" style="right:64px;top:98px;font-size:14px">Julho de 2012</div>
<div class=a style="left:64px;top:140px;width:872px;height:92px;background:#eef2f5;border-radius:6px"></div>
<div class=a style="left:88px;top:156px"><div class=l style="font-size:14px">Total da fatura</div><div class=t style="font-size:32px;margin-top:3px">R$ 397,05</div></div>
<div class=a style="left:400px;top:156px"><div class=l style="font-size:14px">Pagamento mínimo</div><div class=t style="font-size:32px;margin-top:3px">R$ 59,56</div></div>
<div class=a style="left:712px;top:156px"><div class=l style="font-size:14px">Vencimento</div><div class=t style="font-size:32px;margin-top:3px">10/08/2012</div></div>
<div class="a t" style="left:64px;top:266px;font-size:19px;color:#1f3d57">Lançamentos</div>{m}
<div class="a t" style="left:150px;top:510px;font-size:29px;font-weight:800;color:#1f3d57;letter-spacing:-.02em">Encargos financeiros</div>
<div class=a style="left:150px;top:560px;width:700px;border-top:2.4px solid #1f3d57"></div>
{f(574,'Multa por atraso','—')}{f(640,'Juros do rotativo<span style="font-size:19px;font-weight:500;color:#5b6673;letter-spacing:0;padding-left:16px">taxa média 2012</span>',f'{tasa} % a.a.',1)}{f(706,'Juros de mora','—')}
<div class=a style="left:64px;top:1128px;width:872px;border-top:1.6px dashed #8b96a1"></div>
<div class="a l" style="left:64px;top:1140px">Autenticação mecânica</div><div class="a t" style="left:64px;top:1176px;font-size:20px;color:#1f3d57">Ficha de compensação</div><div class=a style="left:64px;top:1216px">{_barras(700,84,8)}</div>
<div class="a l" style="left:64px;top:1348px;width:872px;border-top:1px solid #c3cbd3;padding-top:8px;font-size:11.5px">Banco Exemplo S.A. é uma instituição fictícia. Modelo sem valor legal.</div></body>'''
def _png(nombre, html, esc=2):
    """dibuja el papel una sola vez; se rehace si cambia el HTML"""
    import hashlib
    os.makedirs(IMG, exist_ok=True); p = f'{IMG}/{nombre}_{hashlib.md5(re.sub(r'file://\S*?/fonts/', 'fonts/', html).encode()).hexdigest()[:8]}.png'
    if not os.path.exists(p):
        h = p[:-4]+f'_{os.getpid()}.html'; t = p[:-4]+f'_{os.getpid()}.png'; open(h, 'w').write(html); html2png(h, t, CSS_W, CSS_H, esc); os.remove(h); os.replace(t, p)
    return cv2.imread(p)

# ───────────────────────── v4: impresos de verdad (una tinta, letra de formulario) para ponerlos sobre una placa ─────────────────────────
_TI = '#1d3f45'                 # tinta única del impreso
_CSS2 = """<meta charset=utf-8><style>
@font-face{font-family:A;font-weight:100 900;font-stretch:62%% 125%%;src:url(file://%(R)s/fonts/kt/Archivo-var.ttf)}@font-face{font-family:C;src:url(file://%(R)s/fonts/eg/CourierPrime-Bold.ttf)}@font-face{font-family:H;src:url(file://%(R)s/fonts/GochiHand-Regular.ttf)}
*{box-sizing:border-box;margin:0;padding:0}body{background:#fff;font-family:A;font-stretch:88%%;color:%(T)s;position:relative;overflow:hidden}
.a{position:absolute;white-space:nowrap}.l{font-size:12px;font-stretch:80%%;font-weight:500;letter-spacing:.02em}.h{font-family:H;color:#21377f}.c{font-family:C;color:#23262b}
</style>""" % {'R': R, 'T': _TI}
def _logo2(x, y, w): return f'<svg class=a style="left:{x}px;top:{y}px" width={w} height={w} viewBox="0 0 40 40"><circle cx=20 cy=20 r=18.6 fill=none stroke="{_TI}" stroke-width=2.2 /><path d="M10 28.5h20M12.500 25.500V17.500M17.500 25.500V17.500M22.500 25.500V17.500M27.500 25.500V17.500M10 15L20 9l10 6z" stroke="{_TI}" stroke-width=2 fill=none stroke-linejoin=round /></svg>'
def _mano(t, px, sem, esp=0.):
    """letra a mano: cada carácter con su propio tamaño, altura y giro"""
    r = np.random.default_rng(sem); return ''.join('<span style="display:inline-block;width:%dpx"></span>' % (px*.32) if ch == ' ' else f'<span class=h style="display:inline-block;font-size:{px*(1+r.normal(0,.035)):.1f}px;line-height:{px}px;transform:translateY({r.normal(0,px*.022):.1f}px) rotate({r.normal(-2,2.2):.1f}deg) skewX(-9deg);margin-right:{esp+r.normal(0,px*.012):.1f}px">{ch}</span>' for ch in t)
def _tacha(w, h, sem):
    """dato tapado con plumón negro: pasadas que no quedan parejas"""
    r = np.random.default_rng(sem); o = ''
    for k, y in enumerate((h*.30, h*.52, h*.72)):
        P = ' '.join(f'{x:.0f},{y+r.normal(0,h*.022):.1f}' for x in np.linspace(5+abs(r.normal(0, 5)), w-5-abs(r.normal(0, 7)), 9)); o += f'<polyline points="{P}" fill=none stroke="#17181c" stroke-opacity=.93 stroke-width={h*.36:.1f} stroke-linecap=round stroke-linejoin=round />'
    return f'<svg width={w} height={h} style="display:block">{o}</svg>'
def _campo(x, y, w, h, l, v='', vy=None): return f'<div class=a style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:1.5px solid {_TI}"><div class="a l" style="left:8px;top:4px">{l}</div><div class=a style="left:14px;bottom:{4 if vy is None else vy}px">{v}</div></div>'
def _tira(x, y, w, t, h=27): return f'<div class=a style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{_TI};color:#fff;font-size:15px;font-weight:650;letter-spacing:.03em;line-height:{h}px;padding-left:10px">{t}</div>'
def _casa(x, y, t, on=0, px=17): return f'<div class=a style="left:{x}px;top:{y}px;font-size:{px}px;font-weight:450;line-height:20px;padding-left:28px"><svg class=a style="left:0;top:-3px" width=32 height=26 viewBox="0 -3 32 26"><rect x=1.500 y=2 width=16 height=16 fill=none stroke="{_TI}" stroke-width=1.7 />' + (f'<path d="M4 3.500L16 16.500M16.500 3L3.500 17" stroke="#21377f" stroke-width=2.7 fill=none stroke-linecap=round />' if on else '') + f'</svg>{t}</div>'
_FIRMA = lambda x, y, w: f'<svg class=a style="left:{x}px;top:{y}px" width={w} height={int(w*.3)} viewBox="0 0 400 120"><path d="M22 84C40 40 66 6 76 14 88 26 46 92 40 98 34 100 60 54 84 50c16-2-6 36 4 36 12 0 20-34 30-34 8 0-6 32 4 32 14 0 22-60 40-76 10-4-20 74-14 78 8 2 20-34 32-34 10 0-8 30 4 30 16 0 20-26 34-28 8 0-2 24 8 24 20 0 40-26 96-34M52 104c90-14 190-22 300-14" fill=none stroke="#21377f" stroke-width=3.1 stroke-linecap=round stroke-linejoin=round /></svg>'
_DECL = 'Declaro que as informações prestadas são verdadeiras e autorizo o Banco Exemplo S.A. a conferir os documentos apresentados. Estou ciente de que a abertura da conta depende de análise da agência e de que o banco poderá solicitar novos documentos ou um novo comparecimento, sem prazo determinado para resposta.'
def _html_sol2(ap):
    """solicitud: ap=1 apaisada (1414×1000, para 16:9), ap=0 vertical (1000×1414, para 9:16)"""
    W, H = (1414, 1000) if ap else (1000, 1414); m = 52; A = W-2*m; b = _CSS2+f'<body style="width:{W}px;height:{H}px">'
    b += _logo2(m, 40, 66)+f'<div class=a style="left:{m+82}px;top:42px;font-size:31px;font-weight:750;letter-spacing:-.005em">Banco Exemplo S.A.</div><div class="a l" style="left:{m+83}px;top:81px;font-size:14px">Agência 0000 · Atendimento presencial</div>'
    b += f'<div class=a style="left:{W-m-250}px;top:42px">{_barras(250,38,4)}</div><div class="a l" style="right:{m}px;top:84px">Formulário 0000-0 · Via única</div>'
    b += f'<div class=a style="left:{m}px;top:122px;width:{A}px;border-top:3px solid {_TI}"></div><div class=a style="left:{m}px;top:134px;font-size:{40 if ap else 41}px;font-weight:760;letter-spacing:-.012em;font-stretch:84%">Solicitação de abertura de conta</div>'
    b += f'<div class="a l" style="{"right:%dpx;top:156px" % m if ap else "left:%dpx;top:186px" % m};font-size:14px">Preencher em letra de forma. Entregar pessoalmente na agência.</div>'
    if ap:
        y = 196; c1 = 760; x2 = m+c1+22; c2 = A-c1-22; b += _tira(m, y, c1, '1 · DADOS DO SOLICITANTE')+_campo(m, y+27, c1, 76, 'Nome completo', _tacha(470, 42, 3))+_campo(m, y+103, 380, 76, 'Nacionalidade', _mano('Colombiana', 43, 2))+_campo(m+380, y+103, 380, 76, 'Data de nascimento', _tacha(210, 42, 9))+_campo(m, y+179, 380, 76, 'Documento')+_casa(m+16, y+218, 'RG')+_casa(m+92, y+218, 'CPF')+_casa(m+178, y+218, 'Passaporte', 1)+_campo(m+380, y+179, 380, 76, 'Número do documento', _tacha(270, 42, 15))+_campo(m, y+255, 540, 76, 'Endereço', _tacha(430, 42, 21))+_campo(m+540, y+255, 220, 76, 'Cidade', _mano('São Paulo', 38, 5))
        b += _tira(x2, y, c2, '2 · CONTA SOLICITADA')+_campo(x2, y+27, c2, 100, '')+_casa(x2+18, y+46, 'Conta corrente', 1)+_casa(x2+18, y+86, 'Conta poupança')+_casa(x2+270, y+46, 'Conta salário')+_casa(x2+270, y+86, 'Conta conjunta')
        b += _tira(x2, y+147, c2, '3 · DOCUMENTOS APRESENTADOS')+_campo(x2, y+174, c2, 157, '')+''.join(_casa(x2+18+252*(i//3), y+194+44*(i % 3), t, 1) for i, t in enumerate(('Documento de identidade', 'Comprov. de residência', 'Comprovante de renda', 'Carta de referência', 'Duas fotos 3 × 4', 'Visto de permanência')))
        b += _tira(m, 552, A, '4 · DECLARAÇÃO')+f'<div class=a style="left:{m}px;top:592px;width:{A}px;white-space:normal;font-size:17px;font-weight:420;line-height:25px;text-align:justify">{_DECL}</div>'
        b += _tira(m, 690, 420, '5 · USO DO BANCO')+_campo(m, 717, 420, 214, 'Carimbo da agência')+f'<div class=a style="left:560px;top:868px;width:250px;border-top:1.7px solid {_TI};padding-top:5px"><span class=l>Data</span></div><div class=a style="left:566px;top:822px">{_tacha(104,40,31)}</div><div class=a style="left:680px;top:820px">{_mano("/ 2012",42,8)}</div><div class=a style="left:850px;top:868px;width:512px;border-top:1.7px solid {_TI};padding-top:5px"><span class=l>Assinatura do solicitante</span></div>'+_FIRMA(890, 752, 420)
        b += f'<div class="a l" style="left:{m}px;bottom:26px;font-size:11px">Banco Exemplo S.A. é uma instituição fictícia. Modelo sem valor legal.</div><div class="a l" style="right:{m}px;bottom:26px;font-size:11px">1/1</div>'
    else:
        y = 222; b += _tira(m, y, A, '1 · DADOS DO SOLICITANTE')+_campo(m, y+27, A, 80, 'Nome completo', _tacha(510, 45, 3))+_campo(m, y+107, 448, 80, 'Nacionalidade', _mano('Colombiana', 46, 2))+_campo(m+448, y+107, 448, 80, 'Data de nascimento', _tacha(226, 45, 9))+_campo(m, y+187, 448, 80, 'Documento')+_casa(m+16, y+228, 'RG')+_casa(m+100, y+228, 'CPF')+_casa(m+196, y+228, 'Passaporte', 1)+_campo(m+448, y+187, 448, 80, 'Número do documento', _tacha(290, 45, 15))+_campo(m, y+267, 650, 80, 'Endereço', _tacha(500, 45, 21))+_campo(m+650, y+267, 246, 80, 'Cidade', _mano('São Paulo', 41, 5))
        y = 592; b += _tira(m, y, A, '2 · CONTA SOLICITADA')+_campo(m, y+27, A, 58, '')+''.join(_casa(m+18+218*i, y+46, t, i == 0) for i, t in enumerate(('Conta corrente', 'Conta poupança', 'Conta salário', 'Conta conjunta')))
        y = 700; b += _tira(m, y, A, '3 · DOCUMENTOS APRESENTADOS')+_campo(m, y+27, A, 134, '')+''.join(_casa(m+18+436*(i//3), y+46+38*(i % 3), t, 1) for i, t in enumerate(('Documento de identidade', 'Comprovante de residência', 'Comprovante de renda', 'Carta de referência', 'Duas fotos 3 × 4', 'Visto de permanência')))
        y = 884; b += _tira(m, y, A, '4 · DECLARAÇÃO')+f'<div class=a style="left:{m}px;top:{y+38}px;width:{A}px;white-space:normal;font-size:16.5px;font-weight:420;line-height:24px;text-align:justify">{_DECL}</div>'
        y = 1048; b += _tira(m, y, A, '5 · USO DO BANCO')+_campo(m, y+27, A, 120, 'Carimbo da agência')+f'<div class=a style="left:{m}px;top:1310px;width:280px;border-top:1.7px solid {_TI};padding-top:5px"><span class=l>Data</span></div><div class=a style="left:{m+8}px;top:1262px">{_tacha(108,42,31)}</div><div class=a style="left:{m+126}px;top:1260px">{_mano("/ 2012",44,8)}</div><div class=a style="left:440px;top:1310px;width:508px;border-top:1.7px solid {_TI};padding-top:5px"><span class=l>Assinatura do solicitante</span></div>'+_FIRMA(480, 1194, 420)
        b += f'<div class="a l" style="left:{m}px;bottom:26px;font-size:11px">Banco Exemplo S.A. é uma instituição fictícia. Modelo sem valor legal.</div><div class="a l" style="right:{m}px;bottom:26px;font-size:11px">1/1</div>'
    return b+'</body>'
FX2, FY2 = (170, 830), (672, 764)        # renglón de intereses en la fatura de la v4 (px CSS)
def _html_fat2(tasa):
    m = 52; A = 896; c = lambda t, px, e='': f'<span class=c style="font-size:{px}px;{e}">{t}</span>'; mov = [('03/07', 'SUPERMERCADO', '182,40'), ('05/07', 'FARMACIA', '46,90'), ('09/07', 'TRANSPORTE', '38,00'), ('14/07', 'MATERIAL ESCOLAR', '129,75')]
    b = _CSS2+'<body style="width:1000px;height:1414px">'+_logo2(m, 44, 62)+f'<div class=a style="left:{m+78}px;top:46px;font-size:29px;font-weight:750">Banco Exemplo S.A.</div><div class="a l" style="left:{m+79}px;top:83px;font-size:14px">Cartão de crédito · final 0000</div><div class=a style="right:{m}px;top:42px;font-size:36px;font-weight:760;font-stretch:84%">Fatura do cartão</div><div class=a style="right:{m}px;top:84px">{c("JULHO DE 2012", 18)}</div><div class=a style="left:{m}px;top:122px;width:{A}px;border-top:3px solid {_TI}"></div>'
    for i, (l, v) in enumerate((('Total da fatura (R$)', '397,05'), ('Pagamento mínimo (R$)', '59,56'), ('Vencimento', '10/08/2012'))): b += f'<div class=a style="left:{m+i*298.6:.0f}px;top:140px;width:299px;height:88px;border:1.6px solid {_TI};{"background:#e3eaea" if i == 0 else ""}"><div class="a l" style="left:10px;top:6px;font-size:13.5px">{l}</div><div class=a style="right:14px;bottom:4px">{c(v, 34)}</div></div>'
    b += _tira(m, 256, A, 'LANÇAMENTOS')+f'<div class="a l" style="left:{m+10}px;top:290px">Data</div><div class="a l" style="left:{m+110}px;top:290px">Descrição</div><div class="a l" style="right:{m+12}px;top:290px">Valor (R$)</div>'
    for i, (d, n_, v) in enumerate(mov): y = 312+38*i; b += f'<div class=a style="left:{m}px;top:{y}px;width:{A}px;height:38px;border-top:1px solid #9fb0b2"><span class=a style="left:10px;top:9px">{c(d, 21)}</span><span class=a style="left:110px;top:9px">{c(n_, 21)}</span><span class=a style="right:12px;top:9px">{c(v, 21)}</span></div>'
    b += f'<div class=a style="left:{m}px;top:464px;width:{A}px;height:38px;border-top:2px solid {_TI};border-bottom:2px solid {_TI}"><span class=a style="left:110px;top:8px;font-size:18px;font-weight:700">Total</span><span class=a style="right:12px;top:8px">{c("397,05", 21)}</span></div>'
    X, L = FX2[0], FX2[1]-FX2[0]; b += _tira(X, 556, L, 'ENCARGOS FINANCEIROS', 40).replace('font-size:15px', 'font-size:20px')+f'<div class=a style="left:{X}px;top:556px;width:{L}px;height:282px;border:2px solid {_TI}"></div>'
    r = lambda y, h, t, v: f'<div class=a style="left:{X}px;top:{y}px;width:{L}px;height:{h}px;border-top:1.4px solid {_TI}">{t}{v}</div>'
    b += r(596, 76, f'<span class=a style="left:18px;top:24px;font-size:25px;font-weight:450">Multa por atraso</span>', f'<span class=a style="right:20px;top:24px;font-size:25px">—</span>')
    b += r(FY2[0], FY2[1]-FY2[0], '<span class=a style="left:18px;top:15px;font-size:33px;line-height:36px;font-weight:720;letter-spacing:-.01em;color:#14282c">Juros do rotativo</span><span class=a style="left:19px;top:54px;font-size:18px;line-height:22px;font-weight:480">taxa média 2012</span>', f'<span class=a style="right:18px;top:17px;font-size:58px;line-height:60px;font-weight:780;letter-spacing:-.02em;font-stretch:86%;color:#101f22">{tasa} % a.a.</span>')
    b += r(764, 74, f'<span class=a style="left:18px;top:23px;font-size:25px;font-weight:450">Juros de mora</span>', f'<span class=a style="right:20px;top:23px;font-size:25px">—</span>')
    b += f'<div class="a l" style="left:{X}px;top:850px;font-size:14px">O crédito rotativo é usado quando a fatura não é paga por inteiro.</div>'
    b += f'<div class=a style="left:{m}px;top:940px;width:{A}px;border-top:2px dashed {_TI}"></div><div class="a l" style="right:{m}px;top:948px">Autenticação mecânica</div>'+_logo2(m, 966, 40)+f'<div class=a style="left:{m+52}px;top:972px;font-size:24px;font-weight:750">Banco Exemplo S.A.</div><div class=a style="right:{m}px;top:976px">{c("000-0  00000.00000 00000.000000 00000.000000 0", 19)}</div>'
    b += _campo(m, 1016, 620, 62, 'Local de pagamento', c('PAGAVEL EM QUALQUER AGENCIA', 20), 6)+_campo(m+620, 1016, 276, 62, 'Vencimento', c('10/08/2012', 22), 6)+_campo(m, 1078, 620, 62, 'Beneficiário', c('BANCO EXEMPLO S.A.', 20), 6)+_campo(m+620, 1078, 276, 62, 'Valor do documento (R$)', c('397,05', 22), 6)+_campo(m, 1140, 620, 62, 'Pagador', _tacha(360, 34, 41), 2)+_campo(m+620, 1140, 276, 62, 'Valor cobrado')
    b += f'<div class=a style="left:{m}px;top:1226px">{_barras(700,92,8)}</div><div class="a l" style="left:{m}px;bottom:26px;font-size:11px">Banco Exemplo S.A. é uma instituição fictícia. Modelo sem valor legal.</div>'
    return b+'</body>'
def _png2(nombre, html, w, h, esc=2):
    import hashlib
    os.makedirs(IMG, exist_ok=True); p = f'{IMG}/{nombre}_{hashlib.md5(re.sub(r'file://\S*?/fonts/', 'fonts/', html).encode()).hexdigest()[:8]}.png'
    if not os.path.exists(p): a = p[:-4]+f'_{os.getpid()}.html'; t = p[:-4]+f'_{os.getpid()}.png'; open(a, 'w').write(html); html2png(a, t, w, h, esc); os.remove(a); os.replace(t, p)
    return cv2.imread(p)

# ───────────────────────── la hoja como objeto ─────────────────────────
def _ruido(h, w, sig, sem):
    k = max(1, int(sig/2)); a = np.random.default_rng(sem).normal(0, 1, (h//k+2, w//k+2)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), max(.6, sig/k)); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
def _relieve(X, Y, sem=0, dob=1., esq=1.):
    """altura de la hoja sobre la mesa (unidades = ancho de hoja): dos dobleces de carta, ondulación y esquinas que se despegan"""
    v = Y/ASP; h = 0*X
    for c, a in ((1/3, .020), (2/3, .016)): h = h+a*dob*np.exp(-np.abs(v-c)/.085)
    h = h+.007*np.sin(X*3.1+sem)*np.sin(v*2.6+.7*sem)+.007
    e = lambda x, y, r: np.clip(1-np.sqrt((X-x)**2+(Y-y)**2)/r, 0, None)**2
    return h+esq*(.060*e(1, ASP, .52)+.055*e(0, 0, .45)+.040*e(1, 0, .40)+.030*e(0, ASP, .36))
def _papel(im, sem=0, dob=1.):
    """fibra, tono y luz rasante sobre los dobleces, multiplicados en la impresión"""
    h, w = im.shape[:2]; y, x = np.mgrid[0:h//4, 0:w//4].astype(np.float32); z = _relieve(x*4/w, y*4/w, sem, dob)*w/4; gx = cv2.Sobel(z, 5, 1, 0, ksize=3)/8; gy = cv2.Sobel(z, 5, 0, 1, ksize=3)/8
    luz = cv2.resize(np.clip(1+.32*gx+.52*gy, .78, 1.05), (w, h), interpolation=cv2.INTER_CUBIC)
    v = np.arange(h, dtype=np.float32)[:, None]/h
    for c in (1/3, 2/3): d = (v-c)*h+_ruido(1, w, 40, 5)*.5; luz = luz*(1-.10*dob*np.exp(-(d/2.1)**2)*(.75+.25*_ruido(h, w, 6, 7)))+.035*dob*np.exp(-((d+5)/3.2)**2)
    r = np.random.default_rng(11+sem); fib = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0); fib = fib/fib.std()*.0075+_ruido(h, w, 7, 12)*.0060+_ruido(h, w, 90, 13)*.0075
    im = cv2.addWeighted(im, .90, np.full_like(im, 40), .10, 0).astype(np.float32)/(.90*255+4)        # la tinta impresa nunca es negro puro
    im = im*(luz+fib)[..., None]*np.float32([246, 248, 250]); return np.clip(im, 0, 252).astype(np.uint8)
class Hoja:
    """textura + cámara. pinta(f, cam) devuelve el cuadro con la hoja, su sombra y la profundidad de campo"""
    def __init__(o, W, H): o.W, o.H, o.U = W, H, min(W, H); o.k = 8; o.gw, o.gh = W//8+2, H//8+2; y, x = np.mgrid[0:o.gh, 0:o.gw].astype(np.float32); o.px, o.py = x*8, y*8
    def ejes(o, c):
        a, b, r = (math.radians(c[k]) for k in ('pi', 'ya', 'ro')); Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); return Ry@Rx@Rz
    def proy(o, c, X, Y, Z):
        M = o.ejes(c); x, y, z = X-c['tx'], Y-c['ty'], -np.asarray(Z, np.float32); a = M[0, 0]*x+M[0, 1]*y+M[0, 2]*z; b = M[1, 0]*x+M[1, 1]*y+M[1, 2]*z; d = M[2, 0]*x+M[2, 1]*y+M[2, 2]*z+c['D']; f = c['esc']*c['D']; return c['cx']+f*a/d, c['cy']+f*b/d, d
    def homo(o, c, z=0.):
        P = np.float32([[0, 0], [1, 0], [1, ASP], [0, ASP]]); u, v, _ = o.proy(c, P[:, 0], P[:, 1], np.full(4, z)); return cv2.getPerspectiveTransform(P, np.float32(np.stack([u, v], 1)))
    def plano(o, c, z=0.):
        """punto de la mesa que ve cada nodo de la malla, y 1/distancia"""
        Hi = np.linalg.inv(o.homo(c, z)); w = Hi[2, 0]*o.px+Hi[2, 1]*o.py+Hi[2, 2]; return Hi, (Hi[0, 0]*o.px+Hi[0, 1]*o.py+Hi[0, 2])/w, (Hi[1, 0]*o.px+Hi[1, 1]*o.py+Hi[1, 2])/w
    def mapa(o, c, rel):
        Hi, X, Y = o.plano(c); X0, Y0 = X.copy(), Y.copy()
        for _ in range(5):
            u, v, _d = o.proy(c, X, Y, rel(np.clip(X, -.1, 1.1), np.clip(Y, -.1, ASP+.1))); w = Hi[2, 0]*u+Hi[2, 1]*v+Hi[2, 2]; X = X+X0-(Hi[0, 0]*u+Hi[0, 1]*v+Hi[0, 2])/w; Y = Y+Y0-(Hi[1, 0]*u+Hi[1, 1]*v+Hi[1, 2])/w
        return X, Y
    def _gr(o, a): return cv2.warpAffine(a.astype(np.float32), np.float32([[8, 0, 0], [0, 8, 0]]), (o.W, o.H), flags=cv2.INTER_LINEAR)
    def poner(o, f, tex, c, rel, dx=0, dy=0, rot=0, som=1.):
        """hoja con su sombra; dx,dy,rot = la hoja movida sobre la mesa"""
        th, tw = tex.shape[:2]; co, si = math.cos(math.radians(rot)), math.sin(math.radians(rot)); g = lambda X, Y: ((X-dx-.5)*co+(Y-dy-ASP/2)*si+.5, -(X-dx-.5)*si+(Y-dy-ASP/2)*co+ASP/2)
        X, Y = o.mapa(c, lambda X, Y: rel(*g(X, Y))); X, Y = g(X, Y); mx, my = o._gr(X*tw-.5), o._gr(Y*tw-.5)
        w = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        al = np.minimum(np.minimum(mx, tw-1-mx), np.minimum(my, th-1-my)); al = cv2.convertScaleAbs(cv2.max(al+.5, 0), alpha=255)     # borde con medio píxel de suavizado
        if som:   # la sombra cae sobre la mesa: contacto pegado + ambiente que se abre abajo a la derecha
            q = 4; S = np.diag([1/q, 1/q, 1.]); P = np.float32([[0, 0], [1, 0], [1, ASP], [0, ASP]])
            def caja(ex, ey, m): p = P*(1-2*m*np.float32([1, 1/ASP]))+m; d = p-np.float32([.5, ASP/2]); p = np.stack([d[:, 0]*co-d[:, 1]*si+.5+dx+ex, d[:, 0]*si+d[:, 1]*co+ASP/2+dy+ey], 1); u, v, _ = o.proy(c, p[:, 0], p[:, 1], 0*p[:, 0]); a = np.zeros((o.H//q, o.W//q), np.uint8); cv2.fillConvexPoly(a, np.int32(np.clip(np.stack([u, v], 1)/q, -4000, 4000)*16), 255, cv2.LINE_AA, 4); return a
            e = c['esc']/q; a = cv2.GaussianBlur(caja(.006, .010, 0), (0, 0), .010*e); b = cv2.GaussianBlur(caja(.030, .050, .012), (0, 0), .055*e); s = cv2.addWeighted(a, .30*som, b, .34*som, 0); s = cv2.resize(255-s, (o.W, o.H), interpolation=cv2.INTER_LINEAR); f = cv2.multiply(f, cv2.merge([cv2.addWeighted(s, .94, s, 0, 15), s, s]), scale=1/255)
        a = al.astype(np.float32)/255; return cv2.blendLinear(w, f, a, 1-a)
    def foco(o, f, c, k, fx, fy, tope=.016, nit=.035):
        """círculo de confusión: lineal en 1/distancia, que en pantalla también es lineal"""
        _, X, Y = o.plano(c); d = lambda x, y: 1/np.clip(o.proy(c, x, y, 0*np.asarray(x, np.float32))[2], .15, 50); s = np.abs(d(X, Y)-float(d(np.float32(fx), np.float32(fy))))*c['D']*k; s = np.minimum(np.maximum(s-nit*k, 0), tope)*o.U; U = o.U
        n = [0, .0021*U, .0058*U, .016*U]; ant = f
        for i in (1, 2, 3):
            if s.max() <= n[i-1]: break
            q = (1, 2, 4)[i-1]; g = f if q == 1 else cv2.resize(f, (o.W//q, o.H//q), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(g, (0, 0), n[i]/q); g = g if q == 1 else cv2.resize(g, (o.W, o.H), interpolation=cv2.INTER_LINEAR)
            w = o._gr(np.clip((s-n[i-1])/(n[i]-n[i-1]), 0, 1)); ant = cv2.blendLinear(ant, g, 1-w, w)
        return ant
def _mesa(s, q):
    """blanco de estudio con el tono medido en la referencia (centro ≈235, orillas ≈200) para que la hoja, más clara, se despegue"""
    def fn():
        W, H = s.W, s.H; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x-W*.47)/max(W, H)*1.6, (y-H*.42)/max(W, H)*1.6); b = 235-40*np.clip(r, 0, 1.3)**1.7+np.random.default_rng(4).normal(0, 1.0, (H, W)).astype(np.float32); return np.clip(np.dstack([b+1, b-2, b]), 0, 255).astype(np.uint8)
    return s.memo('papel_a_mesa', fn).copy()
def _sal(s, f, q):
    """el motor contiene las luces (s.curva) y luego suma halo a todo lo que pasa de 150: aquí se entrega ya descontado para que
    el blanco salga como se midió en la referencia (mesa ≈235, papel ≈250). Lee la curva que tenga el motor; con pre=0 no toca nada."""
    if not q.get('pre', 1): return f
    def fn():
        L = np.arange(256, dtype=np.float32); cur = None if q.get('sin_curva') or getattr(s, 'curva', None) is None else s.curva.astype(np.float32).ravel(); o = []
        for k in (.16, .22, .34):
            x = np.where(L > 150, (L+150*k)/(1+k), L)
            if cur is not None: y = np.interp(x, np.maximum.accumulate(cur)+L*1e-3, L); m = np.clip((L-90)/70, 0, 1); x = np.maximum.accumulate(L*(1-m)+y*m)
            o.append(np.clip(x+.5, 0, 255))
        return np.dstack(o).astype(np.uint8)
    return cv2.LUT(f, s.memo(('papel_a_pre', bool(q.get('sin_curva'))), fn))

# ───────────────────────── tinta ─────────────────────────
def _tinta(texto, sem, w=1180):
    """sello de goma: marco doble y letra; devuelve densidad 0..1 con bordes comidos, zonas secas y tinta acumulada en la orilla"""
    from PIL import Image, ImageDraw, ImageFont
    ren = texto.split('\n'); f = ImageFont.truetype(R+'/fonts/Montserrat-ExtraBold.ttf', 200); tr = -4; an = lambda t: sum(f.getlength(ch)+tr for ch in t); k = (w-190)/max(an(t) for t in ren); f = ImageFont.truetype(R+'/fonts/Montserrat-ExtraBold.ttf', int(200*k)); px = int(200*k); al = int(px*.98); h = al*len(ren)+int(px*.30)+130; m = 60
    im = Image.new('L', (w+2*m, h+2*m), 0); d = ImageDraw.Draw(im); d.rounded_rectangle((m, m, m+w, m+h), 34, outline=255, width=20); d.rounded_rectangle((m+34, m+34, m+w-34, m+h-34), 16, outline=255, width=7)
    for i, t in enumerate(ren):
        x = m+w/2-sum(f.getlength(ch)+tr*k for ch in t)/2; y = m+h/2+(i-(len(ren)-1)/2)*al
        for ch in t: d.text((x, y+px*.36), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch)+tr*k
    a = np.array(im).astype(np.float32)/255; H, W = a.shape; r = np.random.default_rng(sem)
    dx, dy = _ruido(H, W, 5, sem*7+1)*.9+_ruido(H, W, 60, sem*7+2)*2.2, _ruido(H, W, 5, sem*7+3)*.9+_ruido(H, W, 60, sem*7+4)*2.2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); a = cv2.remap(a, x+dx, y+dy, cv2.INTER_LINEAR)
    b = cv2.GaussianBlur(a, (0, 0), 3.2); a = np.clip((b-.46+.052*_ruido(H, W, 2.4, sem*7+5))*6, 0, 1)                    # contorno roído
    orilla = np.clip(1-cv2.GaussianBlur(a, (0, 0), 7), 0, 1)*a
    th = r.uniform(0, 2*math.pi); rampa = ((x/W-.5)*math.cos(th)+(y/H-.5)*math.sin(th)); pres = .90-.42*np.clip(rampa+.12, 0, 1)+.10*_ruido(H, W, 95, sem*7+6)          # un lado apoyó menos
    seco = _ruido(H, W, 3.0, sem*7+7)*.55+_ruido(H, W, 16, sem*7+8)*.45; huecos = 1-np.clip((seco-(.55+1.7*pres))*2.6, 0, 1)
    den = a*np.clip(pres*.92+.42*orilla+.05*_ruido(H, W, 3, sem*7+9), .18, 1)*huecos; vel = cv2.GaussianBlur(a, (0, 0), 12)*.035*(1+.5*_ruido(H, W, 8, sem*7+10)); return np.clip(np.maximum(den, vel), 0, 1).astype(np.float32)
ROJO = np.float32([44, 30, 206])/255        # BGR: lo que la tinta deja pasar
def _estampa(tex, den, cx, cy, an, rot, d=1.):
    """multiplica la tinta en la textura del papel"""
    th, tw = tex.shape[:2]; h, w = den.shape; e = an*tw/(w-120); M = cv2.getRotationMatrix2D((w/2, h/2), rot, e); M[0, 2] += cx*tw-w/2; M[1, 2] += cy*tw-h/2; c = np.abs(M[:, :2])@np.float32([w, h])/2+4; x0, x1, y0, y1 = max(0, int(cx*tw-c[0])), min(tw, int(cx*tw+c[0])), max(0, int(cy*tw-c[1])), min(th, int(cy*tw+c[1])); M[0, 2] -= x0; M[1, 2] -= y0
    a = cv2.warpAffine(cv2.GaussianBlur(den, (0, 0), .42/e) if e < .8 else den, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR)[..., None]*d; tex[y0:y1, x0:x1] = (tex[y0:y1, x0:x1]*(1-a*(1-ROJO))).astype(np.uint8)
# lugar (x, y en anchos de hoja), ancho y giro de cada sello según cuántos haya; el último cae al frente, más grande y entero
_ULT = (.60, 1.085, .56, -8)
LUG = {1: [], 2: [(.36, .56, .52, 8)], 3: [(.33, .41, .50, 8), (.67, .74, .49, -10)], 4: [(.31, .37, .48, 8), (.70, .57, .48, -11), (.30, .79, .47, 12)],
       5: [(.31, .37, .47, 8), (.71, .53, .47, -11), (.29, .735, .46, 13), (.725, .81, .45, 4)], 6: [(.30, .30, .45, 7), (.71, .41, .46, -10), (.29, .575, .45, 12), (.725, .69, .45, 4), (.27, .885, .44, -9)]}
def lugares(k): return LUG[k]+[_ULT] if k in LUG else [(.30+.42*(j % 2), .26+.70*j/k, .42, (8, -11, 13, 4, -7)[j % 5]) for j in range(k-1)]+[_ULT]

# ───────────────────────── v4: la hoja sobre una placa fotografiada (cenital) ─────────────────────────
def _papel2(im, sem=0, dob=(), vert=0):
    """impreso real: tinta que no es negra, fibra, manchas anchas y el doblez gastado. La luz la pone evid.Mesa"""
    h, w = im.shape[:2]; r = np.random.default_rng(31+sem); im = im.astype(np.float32)/255; im = im*.87+.105; im = im+(1-im)*np.clip(_ruido(h, w, 1.6, 41+sem)-1.1, 0, 2)[..., None]*.10       # a la tinta le faltan puntitos
    fib = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1); fib = fib/fib.std()*.012+_ruido(h, w, 5, 12+sem)*.008+_ruido(h, w, 26, 15+sem)*.009+_ruido(h, w, 160, 13+sem)*.016
    for c in dob:       # doblez: línea quebrada y clara, con su sombra pegada
        L = w if vert else h; x = np.arange(L, dtype=np.float32)-c*L; o = _ruido(h if vert else 1, 1 if vert else w, 40, 5)*.8; d = (x[None]+o) if vert else (x[:, None]+o); fib = fib-.085*np.exp(-(d/2.0)**2)*np.clip(.8+.3*_ruido(h, w, 7, 7), 0, 1.4)+.045*np.exp(-((d+5)/3.4)**2)
    return np.clip(im*(1+fib)[..., None]*np.float32([233, 243, 248]), 0, 255).astype(np.uint8)
def _rel2(asp, dob=(), vert=0, esq=1., sem=0, lev=(1, 1)):
    """alturas (en anchos de hoja): doblez apenas abierto, ondulación y una esquina que se despega (lev = qué esquina)"""
    def f(u, v):
        h = .0040*np.sin(u*3.3+sem)*np.sin(v/asp*2.7+.8*sem)+.0045+.0016*np.sin(u*7.1+v*5.3+sem)
        for c in dob: h = h+.0085*np.exp(-np.abs((u-c) if vert else (v-c*asp))/.075)
        e = lambda x, y, r: np.clip(1-np.hypot(u-x, v-y)/r, 0, None)**2
        return h+esq*(.078*e(lev[0], lev[1]*asp, .30)+.014*e(1-lev[0], (1-lev[1])*asp, .24)+.010*e(1-lev[0], lev[1]*asp, .2))
    return f
def _multiplica(C, o, den, u, v, an, rot, d=1., bl=0., bor=120):
    """tinta sobre la hoja ya iluminada del lienzo (multiplica). Devuelve la caja tocada"""
    h, w = den.shape; e = an*o.w/(w-bor); cx, cy = o.punto(u, v); M = cv2.getRotationMatrix2D((w/2, h/2), rot-o.giro, e); M[0, 2] += cx-w/2; M[1, 2] += cy-h/2; c = np.abs(M[:, :2])@np.float32([w, h])/2+4+bl*3; a, b, x1, y1 = o.caja; x0, y0, x1, y1 = max(a, int(cx-c[0])), max(b, int(cy-c[1])), min(x1, int(cx+c[0])), min(y1, int(cy+c[1])); M[0, 2] -= x0; M[1, 2] -= y0
    m = cv2.warpAffine(cv2.GaussianBlur(den, (0, 0), .45/e) if e < .8 else den, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); m = cv2.GaussianBlur(m, (0, 0), max(.5, bl)); m = m*o.al[y0-b:y1-b, x0-a:x1-a].astype(np.float32)/255*d; Z = C[y0:y1, x0:x1]; Z[:] = (Z*(1-m[..., None]*(1-np.float32([.19, .13, .90])))).astype(np.uint8); return x0, y0, x1, y1
LUG2 = {1: [(.178, .588, .245, -4), (.455, .500, .290, 8), (.785, .440, .290, -9), (.275, .285, .300, -13), (.585, .300, .430, 6)],         # apaisada: el primero cae en su recuadro; los demás, donde sea
        0: [(.290, 1.135, .390, -4), (.705, .975, .420, 9), (.270, .865, .400, -12), (.690, .245, .430, 7), (.530, .560, .660, -8)]}
def lugares2(k, ap):
    L = LUG2[ap]; return (L[:k-1]+L[-1:]) if k <= 5 else L[:4]+[(.30+.40*(j % 2), (.25+.5*j/k)*(1 if ap else 2), L[1][2], (8, -11, 13)[j % 3]) for j in range(k-5)]+L[-1:]
def _mesa_sol(s, q):
    q = {**({'alto_l': .50, 'luzamb': .27} if s.V else {}), **q}
    ap = int({'h': 1, 'v': 0}.get(q.get('hoja'), not s.V)); W0, H0 = (1414, 1000) if ap else (1000, 1414); pid = q['placa']; an = q.get('anchov', .77) if s.V else q.get('ancho', .455 if ap else .30); dob = (.5,)
    def fn():
        tex = _papel2(cv2.resize(_png2('sol2_'+('h' if ap else 'v'), _html_sol2(ap), W0, H0), (int(2*W0*.82), int(2*H0*.82)), interpolation=cv2.INTER_AREA), 0, dob, ap)
        return evid.Mesa(s.W, s.H, pid, tex, an, giro=q.get('giro', -4.2), zmax=q.get('zmax', 1.22), enc=q.get('enc'), hoja=q.get('posv' if s.V else 'pos', (.5, .50)), lampara=q.get('lampara'), relieve=_rel2(H0/W0, dob, ap, q.get('esquina', 1.)), exp=q.get('exp', .98), amb=q.get('luzamb', .22), sombra=q.get('sombra', 1.), calidez=q.get('calidez', .38), alto_l=q.get('alto_l', .36))
    return ap, s.memo(('evid_sol', pid, s.W, s.H, an, ap, str([q.get(k) for k in ('giro', 'zmax', 'enc', 'pos', 'posv', 'lampara', 'esquina', 'exp', 'luzamb', 'sombra', 'alto_l', 'calidez')])), fn)
def _sellos_placa(s, q, g, n):
    ap, o = _mesa_sol(s, q); U = s.U; G = list(q.get('golpes', [8, 15, 22, 29, 37]))[:q.get('n_sellos', 99)]; txt = q.get('texto_sello', 'VOLTE\nAMANHÃ'); K = len(G); L = list(q.get('lugares') or lugares2(K, ap)); T = lambda j: s.memo(('papel_a_tinta', txt, j), lambda: _tinta(txt, 21+j*4)); bor = 120
    fij = lambda k: s.memo(('evid_sol_n', id(o), txt, tuple(G), k, tuple(L)), lambda: o.N if k == 0 else _con(fij(k-1), k-1, 1., 0., .95))
    def _con(N, j, esc, bl, d, somb=0.):
        C = N[0].copy(); u, v, a, r = L[j]
        if somb:   # el sello que baja: su sombra, ancha y suelta
            h, w = T(j).shape; bk = np.zeros((h//4, w//4), np.float32); cv2.rectangle(bk, (15, 15), (w//4-15, h//4-15), 1., -1); e = a*o.w/(w-bor)*4*1.06; cx, cy = o.punto(u, v); M = cv2.getRotationMatrix2D((w/8, h/8), r-o.giro, e); M[0, 2] += cx-w/8; M[1, 2] += cy-h/8; c = np.abs(M[:, :2])@np.float32([w/4, h/4])/2+.09*o.w; x0, y0, x1, y1 = max(0, int(cx-c[0])), max(0, int(cy-c[1])), min(o.cw, int(cx+c[0])), min(o.ch, int(cy+c[1])); M[0, 2] -= x0; M[1, 2] -= y0; b = cv2.GaussianBlur(cv2.warpAffine(bk, M, (x1-x0, y1-y0)), (0, 0), .022*o.w)*somb; C[y0:y1, x0:x1] = (C[y0:y1, x0:x1]*(1-b[..., None])).astype(np.uint8); ca = (x0, y0, x1, y1)
        if d: cb = _multiplica(C, o, T(j), u, v, a*esc, r, d, bl, bor); ca = cb if not somb else (min(ca[0], cb[0]), min(ca[1], cb[1]), max(ca[2], cb[2]), max(ca[3], cb[3]))
        return o.niveles(C, ca, N[1])
    k = sum(g >= x for x in G); ult = g-G[k-1] if k else 99; e_ = .0016*o.w*4
    if k and ult == 0: N = _con(fij(k-1), k-1, 1.07, e_*1.1, .85, .34)                   # el golpe: grande, movido y con la sombra encima
    elif k and ult == 1: N = _con(fij(k-1), k-1, 1.018, e_*.30, 1., .10)                  # tinta fresca, más cargada
    elif k < K and G[k]-g == 1: N = _con(fij(k), k, 1., 0, 0, .24)                         # un cuadro antes: solo la sombra que baja
    else: N = fij(k)
    # cámara: cada golpe empuja un poco y se asienta; nunca regresa ni va pareja
    ps = q.get('pasov', .017) if s.V else q.get('paso', .034); z = 1.+.022*expo((g+2)/18); cx, cy = o.punto(.5, o.asp/2); W2, H2 = o.cw/2, o.ch/2; tx = ty = 0.
    for j, x in enumerate(G):
        e = evid.asienta(g-x+1, .50); z += ps*(1.5 if j == K-1 else 1.)*e; px, py = o.punto(*L[j][:2]); f = q.get('sigue', .05 if s.V else .10)*(1.4 if j == K-1 else 1.); e2 = evid.asienta(g-x+1, .30); tx = tx*(1-e2)+(px-cx)*f*e2; ty = ty*(1-e2)+(py-cy)*f*e2
    am = .52**ult if k else 0.; sg = (1, -1, 1, 1, -1)[(k-1) % 5]; bx, by = evid.pulso(g, .0011*o.w); sac = .0052*U
    f = o.camara(N, cx=W2+tx+bx, cy=H2+ty+by, z=z*(1+.010*am), rot=.20*sg*am+.35*evid.pulso(g+40)[0]*.4, cab=q.get('cab', 4.), lad=q.get('lad', -2.), sx=.5+sg*sac*.6*am/s.W, sy=.5+sac*am/s.H)
    return evid.foco(s, f, 'sol', .5, .5, .50, .72, q.get('foco', .0052), .22)
def _marca2(o):
    """trazo de marcatextos en el lienzo: densidad con vetas y orillas irregulares, entra de izquierda a derecha"""
    k = o.w/1000; h, w = int((FY2[1]-FY2[0]+36)*k), int((FX2[1]-FX2[0]+60)*k); y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = 30*k; r1, r2 = _ruido(1, w, 70*k, 71)*2.2*k, _ruido(1, w, 70*k, 72)*2.2*k; inc = (x/w-.5)*7*k; ar, ab = y-(24*k)-r1-inc, (h-24*k)+r2-inc*-1-y
    a = np.clip(ar/(1.4*k)+.5, 0, 1)*np.clip(ab/(1.4*k)+.5, 0, 1); vt = cv2.GaussianBlur(np.random.default_rng(73).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=90*k, sigmaY=1.5*k); vt /= vt.std(); bo = np.exp(-np.minimum(np.abs(ar), np.abs(ab))/(2.6*k)); un = 1+.12*np.exp(-((y-h*.52)/(3*k))**2)          # dos pasadas que se enciman
    return a*np.clip((.86+.05*vt+.10*bo+.03*_ruido(h, w, 5*k, 74))*un, 0, 1), x, y, k
def _estado_placa(s, q, g, n):
    tasa = str(q.get('tasa', '300')); pid = q['placa']; W, H, U, V = s.W, s.H, s.U, s.V; an = q.get('anchov', .80) if V else q.get('ancho', .47); fin = q.get('finv', 1.40) if V else q.get('fin', .86); zf = fin/an; dob = (1/3, 2/3); r0 = q.get('resalta', 14); dur = q.get('barrido', 8)
    def fn():
        tex = _papel2(cv2.resize(_png2('fat2_'+''.join(x for x in tasa if x.isalnum()), _html_fat2(tasa), 1000, 1414), (1700, int(1700*1.414)), interpolation=cv2.INTER_AREA), 2, dob, 0)
        return evid.Mesa(W, H, pid, tex, an, giro=q.get('giro', 3.6), zmax=zf*1.0, enc=q.get('enc'), hoja=q.get('posv' if V else 'pos', (.5, .47) if V else (.5, .655)), lampara=q.get('lampara'), relieve=_rel2(1.414, dob, 0, q.get('esquina', 1.), 2, (0, 0)), calidez=q.get('calidez', .20), exp=q.get('exp', 1.12 if V else 1.), amb=q.get('luzamb', .24), sombra=q.get('sombra', 1.), alto_l=q.get('alto_l', .70))
    o = s.memo(('evid_fat', pid, W, H, an, fin, tasa, str([q.get(k) for k in ('giro', 'enc', 'pos', 'posv', 'lampara', 'esquina', 'exp', 'luzamb', 'sombra', 'alto_l', 'calidez')])), fn)
    av = cl((g-r0+1)/dur); av = av*.5+sua(av)*.5; N = o.N
    if av > 0:
        def pinta(av):
            a, x, y, k = s.memo(('evid_marca', id(o)), lambda: _marca2(o)); h, w = a.shape; x0, x1 = 24*k, w-22*k; pt = x0+(x1-x0)*av; ink = (y-h/2)*.20; rr = lambda z: _ruido(h, 1, 7*k, z)*1.2*k; m = a*np.clip((pt-x-ink+rr(77))/(1.6*k)+.5, 0, 1)*np.clip((x-x0+ink+rr(78))/(1.6*k)+.5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), .7*k)
            cx, cy = o.punto((FX2[0]+FX2[1])/2000, (FY2[0]+FY2[1])/2000); M = cv2.getRotationMatrix2D((w/2, h/2), -o.giro+q.get('ladeo', .5), 1.); M[0, 2] += cx-w/2; M[1, 2] += cy-h/2; c = np.abs(M[:, :2])@np.float32([w, h])/2+3; X0, Y0, X1, Y1 = int(cx-c[0]), int(cy-c[1]), int(cx+c[0]), int(cy+c[1]); X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(o.cw, X1), min(o.ch, Y1); M[0, 2] -= X0; M[1, 2] -= Y0; m = cv2.warpAffine(m, M, (X1-X0, Y1-Y0)); C = o.C.copy(); Z = C[Y0:Y1, X0:X1].astype(np.float32); T_ = Z*(1-m[..., None]*(1-np.float32([.10, .93, 1.0]))); T_ = T_+m[..., None]*np.float32([0, .10, .10])*Z.max(2, keepdims=True); C[Y0:Y1, X0:X1] = np.clip(T_, 0, 255).astype(np.uint8); return o.niveles(C, (X0, Y0, X1, Y1), o.N[1])       # multiplica y además brilla un poco: tinta fluorescente
        N = s.memo(('evid_fat_ya', id(o)), lambda: pinta(1.)) if av >= 1 else pinta(av)
    # cámara: sale quieta, empuja hacia el renglón y se asienta poco después de que pasa el marcatextos
    fx, fy = q.get('focov', (.5, .40)) if V else q.get('focoh', (.5, .46)); px, py = o.punto(.5, (FY2[0]+FY2[1])/2000); W2, H2 = o.cw/2, o.ch/2
    def pose(g):
        t = cl((g+1)/(r0+dur+8)); e = t*t*t*(t*(6*t-15)+10); e = .72*e+.28*sua(t**.8); z = math.exp(math.log(zf)*e)*(1+.030*(1-math.exp(-max(0, g-(r0+dur))/40))); ez = min(1, (1-1/z)/(1-1/zf)) if zf > 1.001 else e; bx, by = evid.pulso(g, .0008*o.w); return dict(cx=W2+(px-W2)*ez+bx, cy=H2+(py-H2)*ez+by, z=z, rot=(-.55*o.giro)*e+.12*evid.pulso(g+30)[1], cab=q.get('cab', 5.)*(1-.3*e), lad=q.get('lad', 2.5), sx=.5+(fx-.5)*ez, sy=.5+(fy-.5)*ez), e
    p, e = pose(g); f = evid.barrido(o.camara(N, **p), o.matriz(**p), o.matriz(**pose(g+1)[0]), U)
    return evid.foco(s, f, 'fat', p['sx'], p['sy'], .20+.12*e, .55+.75*e, q.get('foco', .0062), .26-.12*e)

# ───────────────────────── escenas ─────────────────────────
def sellos(s, q, g, n):
    if q.get('placa'): return _sellos_placa(s, q, g, n)
    G = list(q.get('golpes', [8, 15, 22, 29, 37]))[:q.get('n_sellos', 99)]; txt = q.get('texto_sello', 'VOLTE\nAMANHÃ'); V = s.V; W, H, U = s.W, s.H, s.U; tw = 1560
    o = s.memo('papel_a_hoja', lambda: Hoja(W, H)); K = len(G); L = list(q.get('lugares') or lugares(K))
    base = s.memo('papel_a_sol', lambda: _papel(cv2.resize(_png('solicitud', _html_solicitud()), (tw, int(tw*ASP)), interpolation=cv2.INTER_AREA)))
    T = lambda j: s.memo(('papel_a_tinta', txt, j), lambda: _tinta(txt, 21+j*4))
    def textura(k, fresco):   # papel con los primeros k sellos; el último, recién puesto, está más cargado
        def fn():
            if k == 0: return base
            t = textura(k-1, 0).copy(); x, y, a, r = L[k-1]; _estampa(t, T(k-1), x, y, a, r, 1. if fresco else .94); return t
        return s.memo(('papel_a_tex', txt, k, fresco, tuple(L)), fn)
    k = sum(g >= x for x in G); ult = g-G[k-1] if k else 99; tex = textura(k, int(ult < 2))
    u = g/max(1, n-1); e = expo((g+3)/16); z = q.get('z', (1., 1.13)); z = (z[0]+(z[1]-z[0])*(u*.75+.25*sua(u)))*(.93+.07*e)
    am = .55**ult if k else 0; sg = (1, -1, 1, 1, -1)[(k-1) % 5]
    c = dict(pi=q.get('pi', 33)-5*u, ya=-9+4*u, ro=-7.5+2.5*u+sg*.45*am, tx=.5, ty=.70+.05*sua(u), D=3.0, esc=(.79*W if V else .74*U)*z*(1-.012*am), cx=W*(.5 if V else .5)+sg*.0032*U*am, cy=(H*.325 if V else H*.50)+.0055*U*am)
    esq = 1-.45*am      # al golpe la hoja se aplasta y rebota
    f = o.poner(_mesa(s, q), tex, c, lambda X, Y: _relieve(X, Y, 0, 1, esq))
    for j, x in enumerate(G):   # el sello que viene cayendo: grande, fuera de foco, con su sombra
        t = x-g
        if 0 < t <= 2:
            X, Y, a, r = L[j]; alt, bl, op, so = ((.20, .010, .72, .30), (.62, .030, .42, .16))[t-1]; den = T(j); h, w = den.shape; q4 = 4 if t == 2 else 2; e_ = a/(w-120); ca, sa = math.cos(math.radians(-r)), math.sin(math.radians(-r))
            def cap(alt, m, img):
                P = np.float32([[-w/2, -h/2], [w/2, -h/2], [w/2, h/2], [-w/2, h/2]])*e_*m; P = np.stack([P[:, 0]*ca-P[:, 1]*sa+X, P[:, 0]*sa+P[:, 1]*ca+Y], 1); uu, vv, _ = o.proy(c, P[:, 0], P[:, 1], np.full(4, alt)); a0, b0, _ = o.proy(c, np.float32([X]), np.float32([Y]), np.float32([0])); a1, b1, _ = o.proy(c, np.float32([X]), np.float32([Y]), np.float32([alt])); uu = uu-.72*(a1-a0); vv = vv-.72*(b1-b0); return cv2.warpPerspective(img, cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(np.stack([uu, vv], 1)/q4)), (W//q4, H//q4), flags=cv2.INTER_AREA)
            cuerpo = cv2.GaussianBlur(cap(0, .95, np.ones_like(den)), (0, 0), (.012+.05*alt)*U/q4)*so
            tin = cv2.GaussianBlur(cap(alt, 1.10+.15*(t-1), den), (0, 0), bl*U/q4)*op; m = np.dstack([(1-tin*(1-ROJO[i]))*(1-cuerpo) for i in range(3)]); f = cv2.multiply(f, cv2.resize((m*255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), scale=1/255)
    return _sal(s, o.foco(f, c, q.get('foco', .085), .5, .52+.46*sua(cl((g-6)/max(1, (G[-1] if G else n)-6)))), q)
def _marca(tw):
    """trazo de marcatextos en la textura: densidad con vetas de fieltro y orillas irregulares"""
    x0, x1, y0, y1 = [v*tw/1000 for v in (FILA_X[0]-6, FILA_X[1]+6, FILA_Y[0]+7, FILA_Y[1]-6)]; X0, Y0, w, h = int(x0-20), int(y0-20), int(x1-x0+40), int(y1-y0+40); y, x = np.mgrid[0:h, 0:w].astype(np.float32); r1, r2 = _ruido(1, w, 60, 71)*2.0, _ruido(1, w, 60, 72)*2.0; inc = (x/w-.5)*5
    a = np.clip(y-20-r1-inc, 0, 1.6)/1.6*np.clip(h-20+r2+inc-y, 0, 1.6)/1.6; veta = cv2.GaussianBlur(np.random.default_rng(73).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=90, sigmaY=1.3); veta /= veta.std(); bor = np.exp(-np.minimum(np.abs(y-20-r1-inc), np.abs(h-20+r2+inc-y))/2.5); return X0, Y0, a*np.clip(.90+.045*veta+.08*bor+.02*_ruido(h, w, 5, 74), 0, 1), x, y
def estado(s, q, g, n):
    if q.get('placa'): return _estado_placa(s, q, g, n)
    tasa = str(q.get('tasa', '300')); W, H, U, V = s.W, s.H, s.U, s.V; r0 = q.get('resalta', 14); dur = q.get('barrido', 8); tw = 2000
    o = s.memo('papel_a_hoja', lambda: Hoja(W, H)); base = s.memo(('papel_a_fat', tasa), lambda: _papel(cv2.resize(_png('fatura_'+''.join(x for x in tasa if x.isalnum()), _html_fatura(tasa)), (tw, int(tw*ASP)), interpolation=cv2.INTER_AREA), 2, .65))
    av = cl((g-r0+1)/dur); av = av*.55+sua(av)*.45
    if av > 0:
        X0, Y0, a, x, y = s.memo('papel_a_marca', lambda: _marca(tw)); h, w = a.shape; fin = 20+(w-40)*av; punta = np.clip((fin-x-(y-h/2)*.16+.8*_ruido(h, 1, 5, 77))/2, 0, 1)*np.clip((x-20+(y-h/2)*.16+.8*_ruido(h, 1, 5, 78))/2, 0, 1); a = (a*punta)[..., None]; tex = base.copy(); z = tex[Y0:Y0+h, X0:X0+w]; z[:] = (z*(1-a*(1-np.float32([.30, .885, .985])))).astype(np.uint8)
    else: tex = base
    u = g/max(1, n-1); e = sua(cl((g+1)/(r0+dur+6))); e = .35*expo((g+1)/(r0+dur+6))+.65*e; m = lambda a, b: a+(b-a)*e; p = 1+.045*u
    c = dict(pi=m(38, 24), ya=m(-13, 1.8), ro=m(-10, -4.5), tx=.5, ty=m(.47, .673), D=m(2.3, 1.9), esc=(m(.76*W, 1.20*W) if V else m(.68*U, 1.52*U))*p, cx=W*.5, cy=(H*m(.40, .40) if V else H*m(.50, .42)))
    f = _mesa(s, q)
    if q.get('hojas', 1):     # la factura anterior, debajo y corrida; va a media resolución porque casi no se ve y siempre está fuera de foco
        o2 = s.memo('papel_a_hoja2', lambda: Hoja(W//2, H//2)); deb = s.memo(('papel_a_deb', tasa), lambda: cv2.convertScaleAbs(cv2.resize(base, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), alpha=.965)); f = cv2.resize(o2.poner(cv2.resize(f, (W//2, H//2), interpolation=cv2.INTER_AREA), deb, {**c, 'esc': c['esc']/2, 'cx': c['cx']/2, 'cy': c['cy']/2}, lambda X, Y: 0*X, -.055, .05, 6.5, .8), (W, H), interpolation=cv2.INTER_LINEAR)
    f = o.poner(f, tex, c, lambda X, Y: _relieve(X, Y, 2, .8, .9))
    return _sal(s, o.foco(f, c, q.get('foco', .07)*m(.40, 4.2), .5, .20+.473*sua(cl((g-1)/max(4, r0-3))), .020, .008), q)
ESCENAS = {'sellos': sellos, 'estado': estado}
