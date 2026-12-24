"""Gera as imagens do perfil. Cada ponto que orbita o buraco negro é um repositório público real."""
import datetime as dt
import json
import math
import os
import re
import random
import urllib.request
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = 'Wesley-Alexsander'
SAIDA = Path(__file__).resolve().parents[2] / 'assets'
SANS = "font-family=\"'Segoe UI',Inter,-apple-system,'Helvetica Neue',Arial,sans-serif\""
MONO = "font-family=\"'JetBrains Mono',Consolas,Menlo,monospace\""
AMBAR, TEAL, CLARO, CINZA = '#ffb878', '#6fc7bd', '#f4f4f5', '#a3a8b3'
NARVAL = (
    f'<g class="corpo" fill="#141a24" stroke="{AMBAR}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">'
    '<path class="cauda" d="M-38 -2C-45 -4 -49 -12 -58 -14C-58 -7 -55 -2 -50 0C-55 3 -58 8 -57 14C-49 12 -44 5 -38 3Z"/>'
    '<path d="M21 -9L68 -16L23 -4.5Z" fill="#fff0da" stroke="#ffe0b8" stroke-width="1"/>'
    '<path d="M28 -10L30 -6.4M35 -11L37 -8M42 -12L44 -9.6M49 -13.2L50.6 -11.4" stroke="#b9783f" stroke-width="1.1"/>'
    '<path d="M25 -3C24 -13 11 -18 -6 -15C-21 -12.500 -32 -6 -41 -2L-41 3C-31 8 -17 13 -1 13C14 13 26 8 25 -3Z"/>'
    '<path d="M22 4C13 9 -8 10 -26 4" stroke-opacity=".45" stroke-width="1.1" fill="none"/>'
    '<path class="aba" d="M5 8C5 16 -1 22 -10 23C-9 17 -7 12 -5 9"/>'
    '<path d="M24 1C21 3 18 3 16 1.500" stroke-width="1.2" fill="none"/></g>'
    f'<g class="corpo" fill="{AMBAR}"><circle cx="14" cy="-3" r="1.7"/><g opacity=".5"><ellipse cx="3" cy="-11" rx="2.6" ry="1.3"/><ellipse cx="-6" cy="-9" rx="2" ry="1.2"/>'
    '<ellipse cx="-13" cy="-10" rx="2.4" ry="1.100"/><ellipse cx="-20" cy="-6" rx="2" ry="1.100"/><ellipse cx="-2" cy="-5" rx="1.500" ry=".9"/><ellipse cx="-28" cy="-4" rx="1.600" ry=".8"/><ellipse cx="-13" cy="-4" rx="1.500" ry=".8"/></g></g>'
)
CAUDA = '<path class="cauda" d="M-38 -2C-45 -4 -49 -12 -58 -14C-58 -7 -55 -2 -50 0C-55 3 -58 8 -57 14C-49 12 -44 5 -38 3Z"/>'
TRACO = f'fill="#141a24" stroke="{AMBAR}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"'
JUBARTE = (
    f'<g class="corpo" {TRACO}>{CAUDA}<path d="M46 1C40 -8 22 -13 2 -13L-9 -18L-13 -11C-24 -8 -33 -4 -41 -2L-41 3C-28 9 -10 15 10 14C28 13 42 9 46 1Z"/>'
    '<path d="M45 2C36 5 28 4 22 1M38 8C28 10 18 10 8 8M31 11C22 13 12 13 0 11" stroke-width="1" stroke-opacity=".6" fill="none"/>'
    f'<path class="aba" d="M10 7C5 18 -8 29 -25 31C-20 22 -12 12 -2 7Z"/><circle cx="21" cy="-3" r="1.500" fill="{AMBAR}" stroke="none"/></g>'
)
CACHALOTE = (
    f'<g class="corpo" {TRACO}>{CAUDA}<path d="M47 -13C51 -9 51 1 48 5L30 7C16 13 -4 13 -20 9C-30 7 -36 4 -41 3L-41 -2C-34 -5 -28 -8 -20 -9L-16 -12L-10 -10C6 -14 32 -17 47 -13Z"/>'
    '<path d="M45 6L27 11C24 11 23 9 24 8" fill="none"/><path d="M36 -10H42M34 -6H43M37 -2H44" stroke-width=".9" stroke-opacity=".45"/>'
    f'<path class="aba" d="M9 9C8 15 3 19 -4 19C-3 14 -1 11 2 10Z"/><circle cx="20" cy="2" r="1.500" fill="{AMBAR}" stroke="none"/></g>'
)
# (x, y, tamanho) de cada peixe do cardume
CARDUME = f'<g fill="{TEAL}">' + ''.join(
    f'<g transform="translate({x} {y}) scale({t})"><path class="peixe" style="animation-delay:-{i * .45:.2f}s" d="M7 0C3 -3.500 -2 -3 -5 0L-9 -3.200V3.200L-5 0C-2 3 3 3.500 7 0Z"/></g>'
    for i, (x, y, t) in enumerate([(0, 0, 1), (-18, -9, .8), (-21, 8, .9), (-39, -2, .75), (-44, 13, .7), (-41, -17, .65), (-62, 5, .6)])
) + '</g>'
ESTEIRA = '<g fill="#ffd9a8">' + ''.join(
    f'<circle class="bolha" style="animation-delay:-{i * .37:.2f}s" cx="{-62 - i * 11}" cy="{(-5, 4, -1, 6, -6, 2)[i % 6]}" r="{2.3 - i * .16:.1f}"/>' for i in range(11)
) + '</g>'
NADO = (
    '.corpo{animation:corpo 3.2s ease-in-out infinite}@keyframes corpo{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(4deg)}}'
    '.cauda{transform-origin:-39px 0;animation:cauda 1.6s ease-in-out infinite}@keyframes cauda{0%,100%{transform:scaleY(1) rotate(-13deg)}50%{transform:scaleY(.65) rotate(15deg)}}'
    '.aba{transform-origin:0 9px;animation:aba 3.2s ease-in-out infinite}@keyframes aba{50%{transform:rotate(-20deg)}}'
    '.peixe{animation:peixe 2.8s ease-in-out infinite}@keyframes peixe{0%,100%{transform:translateY(-1.5px) rotate(-4deg)}50%{transform:translateY(1.5px) rotate(4deg)}}'
    '.bolha{animation:bolha 2.4s ease-in-out infinite}@keyframes bolha{0%,100%{opacity:.15}50%{opacity:.9}}'
)
MESES = 'JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ'.split()


def buscar_repositorios():
    consulta = '''query($u:String!){user(login:$u){createdAt repositories(first:100,privacy:PUBLIC,
      ownerAffiliations:OWNER,isFork:false,orderBy:{field:CREATED_AT,direction:ASC}){nodes{name createdAt pushedAt primaryLanguage{name}
      defaultBranchRef{target{... on Commit{history{totalCount}}}}}}}}'''
    pedido = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': consulta, 'variables': {'u': USUARIO}}).encode(),
        headers={'Authorization': f"Bearer {os.environ['GITHUB_TOKEN']}", 'User-Agent': 'perfil'},
    )
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        dados = json.load(resposta)
    if dados.get('errors'):
        raise SystemExit(dados['errors'])
    usuario = dados['data']['user']
    repos = [n for n in usuario['repositories']['nodes'] if n['name'].lower() != USUARIO.lower()]
    return usuario['createdAt'], repos


def contribuicoes():
    """Total dos últimos 12 meses, como aparece no perfil para qualquer visitante.

    Inclui o trabalho em repositórios privados só como número, sem nome nem conteúdo.
    """
    pedido = urllib.request.Request(f'https://github.com/users/{USUARIO}/contributions', headers={'User-Agent': 'perfil'})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        pagina = resposta.read().decode()
    achado = re.search(r'([\d,]+)\s+contributions?\s+in the last year', pagina)
    if not achado:
        raise SystemExit('O GitHub mudou a página de contribuições.')
    return int(achado[1].replace(',', ''))


def data_curta(iso, com_ano=True):
    texto_data = f'{iso[8:10]} {MESES[int(iso[5:7]) - 1]}'
    return f'{texto_data} {iso[:4]}' if com_ano else texto_data


def commits(repo):
    ramo = repo['defaultBranchRef']
    return ramo['target']['history']['totalCount'] if ramo else 0


def svg(largura, altura, titulo, corpo, estilo=''):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" role="img" aria-label="{titulo}">'
        f'<title>{titulo}</title><style>{estilo}{NADO if 'cauda' in corpo else ''}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<defs><clipPath id="borda"><rect width="{largura}" height="{altura}" rx="12"/></clipPath></defs>'
        f'<g clip-path="url(#borda)"><rect width="{largura}" height="{altura}" fill="#07080b"/>{corpo}</g>'
        f'<rect x=".5" y=".5" width="{largura - 1}" height="{altura - 1}" rx="11.5" fill="none" stroke="#2a2f39"/></svg>\n'
    )


def texto(x, y, conteudo, tamanho=18, cor=CLARO, fonte=SANS, extra=''):
    return f'<text x="{x}" y="{y}" {fonte} font-size="{tamanho}" fill="{cor}" {extra}>{conteudo}</text>'


def topo(repos):
    sorte = random.Random(71)
    # Rede discreta ao fundo
    nos = [(sorte.randint(10, 830), sorte.randint(10, 450)) for _ in range(34)]
    rede = ''.join(
        f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}"/>' for i, a in enumerate(nos) for b in nos[i + 1:] if math.dist(a, b) < 105
    )
    # Quanto mais novo o repositório, mais perto do centro
    total, orbitas = len(repos), ['', '', '', '']
    for i in range(total):
        idade = 1 - i / max(total - 1, 1)
        raio, angulo = 98 + idade * 150, i * 2.39996
        cor = '#fff3df' if idade < .2 else '#ffc58c' if idade < .6 else '#e58a4a'
        orbitas[min(3, int(idade * 4))] += (
            f'<circle cx="{raio * math.cos(angulo):.1f}" cy="{raio * math.sin(angulo):.1f}" r="{6.4 - idade * 2.4:.1f}" fill="{cor}"/>'
        )
    poeira = ''
    for _ in range(260):
        raio, angulo = 88 + 175 * sorte.random() ** 1.6, sorte.uniform(0, math.tau)
        poeira += f'<circle cx="{raio * math.cos(angulo):.0f}" cy="{raio * math.sin(angulo):.0f}" r="{sorte.uniform(.7, 2):.1f}" opacity="{sorte.uniform(.15, .6):.2f}"/>'
    disco = (
        '<g transform="scale(1 .26)"><circle class="gas" r="170" fill="none" stroke="url(#disco)" stroke-width="150"/>'
        f'<g class="cai"><g class="o o4" fill="#ffb066">{poeira}</g></g>'
        + ''.join(f'<g class="cai" style="animation-delay:{5.3 + i * .35:.2f}s"><g class="o o{i}">{pontos}</g></g>' for i, pontos in enumerate(orbitas)) + '</g>'
    )
    ultimo = max(r['pushedAt'] for r in repos)
    sinal = data_curta(ultimo)
    camadas = ''
    for classe, quantas, tamanhos in (('longe', 90, (.6, .8)), ('perto', 34, (1.1, 1.5))):
        pontos = ''.join(
            f'<circle cx="{sorte.randint(0, 840)}" cy="{sorte.randint(4, 456)}" r="{sorte.choice(tamanhos)}" opacity="{sorte.uniform(.2, .8):.2f}"/>'
            for _ in range(quantas)
        )
        camadas += f'<g class="{classe}">{pontos}<g transform="translate(840 0)">{pontos}</g></g>'
    dobra = ''
    for _ in range(70):
        angulo, inicio = sorte.uniform(0, math.tau), sorte.randint(30, 150)
        fim = inicio + sorte.randint(30, 110)
        c, n = math.cos(angulo), math.sin(angulo)
        dobra += f'<path d="M{c * inicio:.0f} {n * inicio:.0f}L{c * fim:.0f} {n * fim:.0f}" vector-effect="non-scaling-stroke"/>'
    linhas = ['> ligar swordfish71', 'reator .............. ok', f'{total} repositórios ..... ok', 'horizonte à vista ... ok', '> observar']
    terminal = ''.join(
        f'<clipPath id="t{i}"><rect class="digita" style="animation-delay:{.2 + i * .55:.2f}s" x="34" y="{180 + i * 34}" width="420" height="34"/></clipPath>'
        f'<g clip-path="url(#t{i})">{texto(36, 204 + i * 34, linha, 20, AMBAR if linha[0] == ">" else "#c3c6cd", MONO, chr(120) + "ml:space=" + chr(34) + "preserve" + chr(34))}</g>'
        for i, linha in enumerate(linhas)
    )
    # (bicho, altura, escala, opacidade, segundos para cruzar, ponto de partida)
    bando = ''.join(
        f'<g class="bando" style="animation-duration:{tempo}s;animation-delay:-{tempo * inicio:.0f}s;transform:translateX({inicio * 980 - 70:.0f}px)" opacity="{luz}">'
        f'<g transform="translate(0 {altura}) rotate(-4) scale({escala})">{bicho}</g></g>'
        for bicho, altura, escala, luz, tempo, inicio in [
            (JUBARTE, 82, .72, .42, 170, .74), (NARVAL, 46, .32, .3, 190, .57), (CACHALOTE, 218, .62, .42, 150, .22),
            (CARDUME, 268, .8, .5, 105, .3), (CARDUME, 392, .6, .4, 130, .74),
        ]
    )
    nome = lambda cor, extra: texto(34, 107, 'Wesley Alexsander', 46, cor, SANS, f'font-weight="600" letter-spacing="-.8" {extra}')
    corpo = f'''<defs>
<radialGradient id="halo"><stop offset=".2" stop-color="#ffb066" stop-opacity=".34"/><stop offset=".55" stop-color="#ff8a3c" stop-opacity=".09"/><stop offset="1" stop-color="#ff8a3c" stop-opacity="0"/></radialGradient>
<radialGradient id="disco" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="245"><stop offset=".37" stop-color="#fff0da" stop-opacity="0"/><stop offset=".43" stop-color="#fff0da" stop-opacity=".9"/><stop offset=".54" stop-color="#ffa95c" stop-opacity=".45"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient>
<linearGradient id="lente" x1="0" x2="1"><stop offset="0" stop-color="#ff9a4a" stop-opacity="0"/><stop offset=".3" stop-color="#ffc98f"/><stop offset=".7" stop-color="#fff0da"/><stop offset="1" stop-color="#ff9a4a" stop-opacity="0"/></linearGradient>
<linearGradient id="rastro"><stop offset="0" stop-color="#e5262b" stop-opacity="0"/><stop offset=".8" stop-color="#e5262b"/><stop offset="1" stop-color="#ffd9d2"/></linearGradient>
<linearGradient id="motor"><stop offset="0" stop-color="#ffb066" stop-opacity="0"/><stop offset="1" stop-color="#ffd9a8"/></linearGradient>
<filter id="brilho" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="tras"><rect x="-300" y="-200" width="600" height="200"/></clipPath><clipPath id="frente"><rect x="-300" y="0" width="600" height="200"/></clipPath>
<g id="d">{disco}</g></defs>
<g fill="#fff">{camadas}</g><g stroke="{TEAL}" stroke-width=".7" opacity=".17">{rede}</g>
<g class="surge">{bando}</g>
<g transform="translate(545 282)"><g transform="rotate(-9)"><circle class="halo" r="235" fill="url(#halo)"/>
<path class="lente l2" pathLength="100" d="M-128 4A128 116 0 0 1 128 4" fill="none" stroke="url(#lente)" stroke-width="20" opacity=".55" filter="url(#brilho)"/>
<path class="lente" pathLength="100" d="M-104 2A104 98 0 0 1 104 2" fill="none" stroke="url(#lente)" stroke-width="5" opacity=".8"/>
<g clip-path="url(#tras)"><use href="#d"/></g>
<g class="halo"><circle class="pulsa" r="79" fill="none" stroke="#ffb878" stroke-width="13" filter="url(#brilho)"/></g><circle class="sombra" r="73" fill="#000"/>
<circle class="anel" pathLength="100" r="72" fill="none" stroke="#ffe9cf" stroke-width="3.5" transform="rotate(150)"/>
<g clip-path="url(#frente)"><use href="#d"/></g></g>
<g class="dobra" stroke="#ffe9cf" stroke-width="1.4" stroke-linecap="round" opacity=".8">{dobra}</g></g>
<g class="nave">{ESTEIRA}{NARVAL}</g>
<g class="moto"><rect x="-330" y="-1.6" width="330" height="3.2" rx="1.6" fill="url(#rastro)"/><circle r="2.6" fill="#fff"/></g>
<g class="terminal">{terminal}</g>
<g class="surge">{texto(36, 56, 'swordfish71', 21, AMBAR, MONO)}
<g class="falha f1">{nome('#e5262b', 'x="31"').replace('x="34" ', '', 1)}</g><g class="falha f2">{nome(TEAL, 'x="37"').replace('x="34" ', '', 1)}</g>{nome(CLARO, '')}
{texto(36, 141, 'Dados e Engenharia de Dados', 21, '#c3c6cd')}
{texto(36, 372, str(total), 40, CLARO, SANS, 'font-weight="600"')}
{texto(36, 397, 'repositórios em órbita', 17, CINZA)}
{texto(36, 432, f'último sinal {sinal}', 15, CINZA, MONO)}
{texto(804, 432, 'a rede é vasta', 14, TEAL, MONO, 'text-anchor="end" opacity=".75"')}</g>'''
    estilo = (
        '.o{animation:gira 60s linear infinite}.o0{animation-duration:30s}.o1{animation-duration:46s}.o2{animation-duration:64s}'
        '.o3{animation-duration:88s}.o4{animation-duration:52s}@keyframes gira{to{transform:rotate(360deg)}}'
        '.longe{animation:deriva 160s linear infinite}.perto{animation:deriva 70s linear infinite}@keyframes deriva{to{transform:translateX(-840px)}}'
        '.moto{transform:translate(-20px,452px);animation:moto 11s 5s cubic-bezier(.5,0,.4,1) infinite}'
        '@keyframes moto{0%{transform:translate(-20px,452px)}32%,100%{transform:translate(1220px,452px)}}'
        '.terminal,.dobra,.falha{opacity:0}'
        '.terminal{animation:some 3.4s linear}@keyframes some{0%,92%{opacity:1}100%{opacity:0}}'
        '.digita{transform-origin:34px 0;animation:digita .5s steps(22) both}@keyframes digita{from{transform:scaleX(0)}}'
        '.dobra{animation:dobra 1.5s 2.9s cubic-bezier(.5,0,.9,.4)}@keyframes dobra{0%{opacity:0;transform:scale(5) rotate(0)}30%{opacity:.6}85%{opacity:.8}100%{opacity:0;transform:scale(.3) rotate(70deg)}}'
        '.sombra{animation:acende 1.1s 3.5s ease-out both}@keyframes acende{from{opacity:0}}'
        '.anel,.lente{stroke-dasharray:100}.anel{animation:risca 1.7s 4.2s cubic-bezier(.5,0,.2,1) both}.lente{animation:risca 1.3s 5.2s ease-out both}.l2{animation-delay:5.500s}@keyframes risca{0%{opacity:0;stroke-dashoffset:100}8%{opacity:.8}100%{stroke-dashoffset:0}}'
        '.halo{animation:acende 2.4s 4.8s ease-out both}.gas{animation:acende 2.6s 5.4s ease-out both}'
        '.cai{animation:cai 2.6s 5s cubic-bezier(.1,.7,.2,1) both}@keyframes cai{0%{opacity:0;transform:scale(2.4) rotate(-150deg)}}'
        '.surge{animation:surge 1.2s 5.8s both}@keyframes surge{from{opacity:0}}'
        '.falha{mix-blend-mode:screen;animation:falha 8s 6.2s steps(1) infinite}.f2{animation-direction:reverse}'
        '@keyframes falha{0%{opacity:.9;transform:translateX(-7px)}2%{opacity:.8;transform:translate(8px,2px)}4%{opacity:.9;transform:translateX(-3px)}6%{opacity:0}94%{opacity:0}96%{opacity:.8;transform:translateX(6px)}98%{opacity:.7;transform:translateX(-5px)}100%{opacity:0}}'
        '.pulsa{opacity:.6;animation:pulsa 5s ease-in-out infinite}@keyframes pulsa{50%{opacity:.95}}'
        '.bando{animation:bando 100s linear infinite}@keyframes bando{from{transform:translateX(-70px)}to{transform:translateX(910px)}}'
        '.nave{opacity:0;offset-path:path("M-160 250C120 330 250 420 420 330S640 90 1010 40");offset-rotate:auto;animation:voa 24s 7s cubic-bezier(.35,.2,.6,.9) infinite}'
        '@keyframes voa{0%{opacity:1;offset-distance:0%}50%,100%{opacity:1;offset-distance:100%}}'
    )
    return svg(840, 460, f'swordfish71, Wesley Alexsander. Dados e engenharia de dados. {total} repositórios públicos orbitam um buraco negro.', corpo, estilo)


def ficha():
    linhas = [
        ('CLASSE', 'Dados e engenharia de dados'),
        ('MISSÃO', 'Construir uma plataforma do zero, com FastAPI'),
        ('FOCO', 'Pipelines de dados, APIs e modelos'),
        ('ACADEMIA', 'Pós em Data Analytics, FIAP'),
        ('UNIDADE', 'N7WAL26521 · incept MAI 2021'),
        ('SETOR', '2071'),
    ]
    corpo = '<defs><linearGradient id="luz" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffb878" stop-opacity="0"/><stop offset="1" stop-color="#ffb878" stop-opacity=".16"/></linearGradient></defs>'
    corpo += texto(36, 46, 'FICHA DE PILOTO', 17, AMBAR, MONO, 'letter-spacing="2"')
    for i, (rotulo, valor) in enumerate(linhas):
        y = 92 + i * 37
        corpo += texto(36, y, rotulo, 15, CINZA, MONO) + f'<g class="linha" style="animation-delay:{i * .16:.2f}s">{texto(146, y, valor, 20)}</g>'
    marcas = ''.join(f'<path d="M0 -92V-86" transform="rotate({g})"/>' for g in range(0, 360, 15))
    corpo += (
        f'<g transform="translate(704 150)"><g class="roda" stroke="#5a606d" stroke-width="1.4">{marcas}</g>'
        f'<g fill="none"><circle r="82" stroke="#3a3f4a" stroke-width="1.5"/><circle r="82" class="arco" stroke="{AMBAR}" stroke-width="2.4" stroke-dasharray="70 446"/>'
        f'<circle r="74" class="arco volta" stroke="{TEAL}" stroke-width="1.4" stroke-dasharray="30 435"/></g>'
        f'<g class="nada"><g transform="rotate(-20) scale(1.3)">{NARVAL}</g></g></g>'
        + texto(704, 280, '71', 20, AMBAR, MONO, 'text-anchor="middle"')
        + '<rect class="leitor" y="-70" width="840" height="70" fill="url(#luz)"/>'
    )
    titulo = 'Ficha de piloto. ' + '. '.join(f'{a.capitalize()}: {b}' for a, b in linhas)
    return svg(840, 312, titulo, corpo, (
        '.arco{animation:a 9s linear infinite}.volta{animation-duration:6s;animation-direction:reverse}.roda{animation:a 60s linear infinite}@keyframes a{to{transform:rotate(360deg)}}'
        '.nada{animation:n 4s ease-in-out infinite}@keyframes n{0%,100%{transform:translate(-4px,3px) rotate(-3deg)}50%{transform:translate(5px,-4px) rotate(4deg)}}'
        '.leitor{animation:l 7s linear infinite}@keyframes l{0%,45%{transform:translateY(0)}100%{transform:translateY(390px)}}'
        '.linha{animation:i 7s infinite}@keyframes i{0%,44%{opacity:1}47%{opacity:.25;transform:translateX(5px)}49%{opacity:1;transform:translateX(-3px)}51%,100%{opacity:1;transform:none}}'
    ))


def telemetria(criada, repos, total):
    """Tudo aqui vem da API pública do GitHub, nada é digitado à mão."""
    hoje = dt.datetime.now(dt.timezone.utc)
    dias = (hoje - dt.datetime.fromisoformat(criada.replace('Z', '+00:00'))).days
    recentes = sorted(repos, key=lambda r: r['pushedAt'], reverse=True)
    milhar = lambda n: f'{n:,}'.replace(',', '.')
    corpo = texto(36, 46, 'TELEMETRIA', 17, AMBAR, MONO, 'letter-spacing="2"')
    corpo += f'<circle class="vivo" cx="{804 - 218}" cy="41" r="5" fill="{TEAL}"/>' + texto(804, 46, f'sinal de {data_curta(hoje.isoformat())}', 16, TEAL, MONO, 'text-anchor="end"')
    for i, (numero, rotulo) in enumerate([(total, 'contribuições em 12 meses'), (len(repos), 'projetos à mostra'), (dias, 'dias a bordo')]):
        corpo += texto(36 + i * 262, 112, milhar(numero), 42, CLARO, SANS, 'font-weight="600"') + texto(36 + i * 262, 138, rotulo, 18, CINZA)
    corpo += '<path d="M36 164H804" stroke="#2a2f39"/>'
    linguagens = Counter(r['primaryLanguage']['name'] for r in recentes if r['primaryLanguage']).most_common(5)
    cores = {nome: cor for (nome, _), cor in zip(linguagens, [AMBAR, TEAL, '#f4f4f5', '#d9705f', '#8d9be0'])}
    cx, cy, volta = 206, 368, 8
    corpo += (
        f'<defs><linearGradient id="feixe" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset="1" stop-color="{TEAL}" stop-opacity=".4"/></linearGradient></defs>'
        f'<g transform="translate({cx} {cy})" fill="none" stroke="{TEAL}" stroke-opacity=".25">' + ''.join(f'<circle r="{r}"/>' for r in (56, 112, 168)) + '<path d="M-176 0H176M0 -176V176"/>'
        f'<g class="varre"><path d="M0 0V-168A168 168 0 0 0 -118.8 -118.8Z" fill="url(#feixe)" stroke="none"/><path d="M0 0V-168" stroke-opacity=".9" stroke-width="1.6"/></g></g>'
    )
    for i, repo in enumerate(recentes):
        raio, angulo = 26 + 134 * (i / max(len(recentes) - 1, 1)) ** .7, (i * 137.508) % 360
        cor = cores.get((repo['primaryLanguage'] or {}).get('name'), '#6b7280')
        corpo += f'<circle class="alvo" style="animation-delay:{angulo / 360 * volta - volta:.2f}s" cx="{cx + raio * math.sin(math.radians(angulo)):.1f}" cy="{cy - raio * math.cos(math.radians(angulo)):.1f}" r="{6.5 if i < 5 else 4.6}" fill="{cor}"/>'
    corpo += texto(420, 200, 'radar de repositórios', 18, CLARO) + texto(420, 224, 'mais perto do centro, envio mais recente', 16, CINZA)
    outros = len(repos) - sum(q for _, q in linguagens)
    for i, (nome, quantos) in enumerate(linguagens + ([('outros', outros)] if outros else [])):
        x, y = 420 + (i % 2) * 196, 260 + i // 2 * 29
        corpo += f'<circle cx="{x + 6}" cy="{y - 5}" r="5.500" fill="{cores.get(nome, "#6b7280")}"/>' + texto(x + 20, y, f'{escape("Jupyter" if nome == "Jupyter Notebook" else nome)} {quantos}', 17, CLARO, MONO)
    corpo += '<path d="M420 344H804" stroke="#2a2f39"/>' + texto(420, 378, 'diário de bordo: últimos envios', 18, CLARO)
    for i, repo in enumerate(recentes[:5]):
        y, nome = 410 + i * 29, repo['name']
        nome = nome if len(nome) <= 29 else nome[:28] + '…'
        corpo += texto(420, y, data_curta(repo['pushedAt'], False), 16, TEAL, MONO) + texto(496, y, escape(nome), 16, CLARO, MONO)
    resumo = f'Telemetria ao vivo. {total} contribuições em 12 meses, {len(repos)} projetos à mostra, {dias} dias no GitHub.'
    return svg(840, 560, resumo, corpo, (
        '.vivo{animation:vivo 1.6s ease-in-out infinite}@keyframes vivo{50%{opacity:.15}}'
        '.varre{animation:v 8s linear infinite}@keyframes v{to{transform:rotate(360deg)}}'
        '.alvo{opacity:.85;animation:b 8s linear infinite}@keyframes b{0%,3%{opacity:1}70%,99%{opacity:.4}}'
    ))


def tecnologia(titulo, para_que, itens, icone, cor):
    corpo = texto(24, 38, titulo, 16, cor, MONO, 'letter-spacing="1.5"')
    for i, linha in enumerate(para_que):
        corpo += texto(24, 68 + i * 22, linha, 16.5, '#c3c6cd')
    x, y = 24, 112
    for i, item in enumerate(itens):
        largura = round(len(item) * 9.4 + 22)
        if x + largura > 384:
            x, y = 24, y + 38
        corpo += f'<rect class="luz" style="animation-delay:{i * .5:.1f}s" x="{x}" y="{y}" width="{largura}" height="30" rx="6" fill="{cor}" fill-opacity=".09" stroke="{cor}" stroke-opacity=".6"/>'
        corpo += texto(x + largura / 2, y + 20.5, item, 15.5, CLARO, MONO, f'text-anchor="middle" textLength="{largura - 22}" lengthAdjust="spacingAndGlyphs"')
        x += largura + 8
    corpo += f'<g transform="translate(314 18)" color="{cor}" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONES[icone]}</g>'
    return svg(400, 236, f'{titulo}: {", ".join(itens)}', corpo, MOVIMENTO + '.luz{animation:luz 6s ease-in-out infinite}@keyframes luz{0%,30%,100%{fill-opacity:.09}12%{fill-opacity:.38}}')


MOVIMENTO = (
    '.cai{animation:cai 5s infinite both}@keyframes cai{0%{opacity:0;transform:translateY(-26px)}9%,85%{opacity:1;transform:none}95%,100%{opacity:0}}'
    '.corre{animation:corre 3.3s linear infinite}@keyframes corre{0%{opacity:0;transform:translateX(4px)}15%,85%{opacity:1}100%{opacity:0;transform:translateX(60px)}}'
    '.sobe{animation:sobe 5s ease-in-out infinite}@keyframes sobe{0%,8%{transform:none}22%,30%{transform:translate(14px,-14px)}44%,52%{transform:translate(28px,-28px)}66%,90%{transform:translate(43px,-43px)}100%{transform:none}}'
    '.agulha{animation:ag 4s ease-in-out infinite}@keyframes ag{0%,100%{transform:rotate(-58deg)}40%{transform:rotate(48deg)}55%{transform:rotate(30deg)}70%{transform:rotate(42deg)}}'
    '.traca{stroke-dasharray:100;animation:tr 5s ease-in-out infinite}@keyframes tr{0%{stroke-dashoffset:100}45%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}'
    '.vai{animation:vai 2.2s ease-in-out infinite alternate}@keyframes vai{to{transform:translateX(17px)}}'
)
ICONES = {
    'caixas': ''.join(f'<rect class="cai" style="animation-delay:{i * .35:.2f}s" x="{x}" y="{y}" width="18" height="18" rx="2"/>' for i, (x, y) in enumerate([(2, 40), (22, 40), (42, 40), (12, 20), (32, 20), (22, 0)])),
    'camadas': '<path d="M4 10H60M4 30H60M4 50H60" opacity=".45"/>' + ''.join(f'<circle class="corre" style="animation-delay:{-i * .55:.2f}s" cx="0" cy="{10 + (i % 3) * 20}" r="3.4" fill="currentColor"/>' for i in range(6)),
    'degraus': '<path d="M2 58H16V44H30V30H44V16H60"/><circle class="sobe" cx="9" cy="51" r="5" fill="currentColor"/>',
    'medidor': '<path d="M4 48A28 28 0 0 1 60 48"/><path d="M14 48A18 18 0 0 1 50 48" stroke-dasharray="3 5" opacity=".6"/><g transform="translate(32 48)"><path class="agulha" d="M0 0V-22" stroke-width="3"/><circle r="4" fill="currentColor"/></g>',
    'grafico': '<path d="M4 2V58H62" opacity=".5"/><path class="traca" pathLength="100" d="M8 48L20 38L30 42L42 20L52 24L62 6" stroke-width="2.6"/>',
    'chave': '<rect x="2" y="18" width="18" height="26" rx="3"/><rect x="44" y="18" width="18" height="26" rx="3"/><path d="M20 31H44" stroke-dasharray="2 4" opacity=".6"/><circle class="vai" cx="24" cy="31" r="3.6" fill="currentColor"/><path d="M8 26H14M50 26H56M50 32H56"/>',
}


def missao(rotulo, titulo, descricao, tecnologias, icone, em_curso=False, repo=None):
    cor = AMBAR if em_curso else TEAL
    corpo = f'<circle cx="30" cy="31" r="4.5" fill="{cor}" class="{"pulsa" if em_curso else "fixa"}"/>'
    corpo += texto(44, 36, rotulo, 14, cor, MONO, 'letter-spacing="1"')
    corpo += texto(24, 74, titulo, 23, CLARO, SANS, 'font-weight="600"')
    for i, linha in enumerate(descricao):
        corpo += texto(24, 104 + i * 23, linha, 16.5, '#c3c6cd')
    corpo += texto(24, 172, tecnologias, 14, CINZA, MONO)
    if repo:
        quantos = commits(repo)
        ao_vivo = (f'{quantos} commits · ' if quantos >= 5 else 'atualizado em ') + data_curta(repo['pushedAt'])
    else:
        ao_vivo = 'em construção'
    corpo += texto(24, 198, ao_vivo, 14, cor, MONO)
    corpo += f'<g transform="translate(314 22)" color="{cor}" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONES[icone]}</g>'
    corpo += f'<rect class="borda" pathLength="100" x="1" y="1" width="398" height="216" rx="11" fill="none" stroke="{cor}" stroke-width="2" stroke-dasharray="12 88"/>'
    return svg(400, 218, f'{rotulo}. {titulo}. {" ".join(descricao)} {tecnologias}', corpo, (
        '.pulsa{animation:p 1.8s ease-in-out infinite}@keyframes p{50%{opacity:.2}}'
        '.borda{animation:c 9s linear infinite}@keyframes c{to{stroke-dashoffset:-100}}' + MOVIMENTO
    ))


def trilha(invertida=False):
    """Rastro vermelho que liga uma parte da página à outra."""
    lado = 'transform="translate(840 0) scale(-1 1)"' if invertida else ''
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 26" aria-hidden="true"><style>.r{transform:translateX(-10px);animation:r 5s cubic-bezier(.5,0,.4,1) infinite}'
        '@keyframes r{0%{transform:translateX(-10px)}60%,100%{transform:translateX(1320px)}}@media (prefers-reduced-motion:reduce){.r{animation:none}}</style>'
        '<defs><linearGradient id="v"><stop offset="0" stop-color="#e5262b" stop-opacity="0"/><stop offset=".85" stop-color="#e5262b"/><stop offset="1" stop-color="#ffd9d2"/></linearGradient></defs>'
        f'<g {lado}><path d="M0 13H840" stroke="#7d8590" stroke-opacity=".3"/><g class="r"><rect x="-460" y="11" width="460" height="4" rx="2" fill="url(#v)"/><circle cy="13" r="3.4" fill="#ff6a5c"/></g></g></svg>\n'
    )


def rodape():
    sorte = random.Random(2071)
    estrelas = ''.join(f'<circle class="{"c" if i % 4 == 0 else "k"}" style="animation-delay:-{i % 7 * .6:.1f}s" cx="{sorte.randint(4, 836)}" cy="{sorte.choice([sorte.randint(4, 62), sorte.randint(112, 175)])}" r="{sorte.choice([.7, 1, 1.4])}"/>' for i in range(90))
    corpo = (
        '<defs><radialGradient id="sol"><stop offset="0" stop-color="#ffd9a8" stop-opacity=".9"/><stop offset=".25" stop-color="#ff9a4a" stop-opacity=".45"/><stop offset="1" stop-color="#ff8a3c" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="motor"><stop offset="0" stop-color="#ffb066" stop-opacity="0"/><stop offset="1" stop-color="#ffd9a8"/></linearGradient>'
        '<clipPath id="frase"><rect class="escreve" x="20" y="60" width="800" height="50"/></clipPath></defs>'
        f'<g fill="#fff">{estrelas}</g><ellipse class="nasce" cx="420" cy="216" rx="330" ry="120" fill="url(#sol)"/>'
        '<circle cx="420" cy="1010" r="806" fill="#050609" stroke="#ffc98f" stroke-width="2"/>'
        f'<g class="parte filhote"><g transform="translate(-30 26) scale(.8)">{JUBARTE}</g></g><g class="parte filhote f3"><g transform="translate(-70 -10) scale(.55)">{CACHALOTE}</g></g><g class="parte filhote f4"><g transform="translate(-60 34) scale(.8)">{CARDUME}</g></g><g class="parte">{ESTEIRA}{NARVAL}</g>'
        + f'<g clip-path="url(#frase)">{texto(420, 94, "Até a próxima, cowboy do espaço.", 27, CLARO, MONO, chr(116) + "ext-anchor=" + chr(34) + "middle" + chr(34))}</g>'
    )
    return svg(840, 250, 'Até a próxima, cowboy do espaço.', corpo, (
        '.c{animation:c 4s ease-in-out infinite}@keyframes c{50%{opacity:.15}}.nasce{animation:s 9s ease-in-out infinite}@keyframes s{50%{opacity:.65}}'
        '.escreve{transform-origin:20px 0;animation:e 12s steps(40) infinite}@keyframes e{0%{transform:scaleX(0)}30%,100%{transform:none}}'
        '.parte{offset-path:path("M-170 205C160 150 560 175 1010 70");offset-rotate:auto;animation:q 16s ease-in-out infinite}'
        '.filhote{animation-delay:1.2s;opacity:.85}.f3{animation-delay:1.8s;opacity:.7}.f4{animation-delay:2.500s;opacity:.6}@keyframes q{0%{offset-distance:0%}70%,100%{offset-distance:100%}}'
    ))


def main():
    SAIDA.mkdir(exist_ok=True)
    criada, repos = buscar_repositorios()
    por_nome = {r['name']: r for r in repos}
    imagens = {
        'abertura-2': topo(repos),
        'painel': telemetria(criada, repos, contribuicoes()),
        'ficha': ficha(),
        'tec-dados': tecnologia('DADOS', ['Consulto, trato e cruzo', 'bases grandes.'], ['SQL', 'Python', 'Teradata', 'SAS', 'Databricks', 'pandas'], 'camadas', AMBAR),
        'tec-sistemas': tecnologia('SISTEMAS', ['Construo APIs com banco', 'de dados e testes.'], ['FastAPI', 'PostgreSQL', 'SQLAlchemy', 'Alembic', 'Pydantic', 'pytest'], 'chave', AMBAR),
        'tec-planilhas': tecnologia('PLANILHAS', ['Automatizo o que hoje', 'é feito à mão.'], ['Excel', 'VBA', 'Python'], 'grafico', AMBAR),
        'tec-evolucao': tecnologia('EM EVOLUÇÃO', ['O que estou estudando', 'e praticando.'], ['Git', 'Linux', 'Docker', 'AWS', 'Azure', 'Google Cloud', 'PySpark', 'Hadoop', 'Hive'], 'degraus', TEAL),
        'trilha-1': trilha(),
        'rodape': rodape(),
        'missao-plataforma': missao('MISSÃO EM CURSO', 'Plataforma de gestão', ['Automação de processos e dados', 'para decidir melhor.'], 'FastAPI · PostgreSQL', 'caixas', True),
        'missao-pnad': missao('MISSÃO CONCLUÍDA', 'Pipeline da PNAD COVID', ['1,5 milhão de registros do IBGE', 'tratados em três camadas na AWS.'], 'Glue · S3 · Athena · PySpark', 'camadas', repo=por_nome.get('FIAP_Tech_Challenge_03_PNAD_COVID')),
        'missao-passos': missao('MISSÃO EM GRUPO', 'Passos Mágicos', ['Modelo que estima o risco de', 'defasagem escolar, com aplicativo.'], 'scikit-learn · Streamlit · pytest', 'degraus', repo=por_nome.get('FIAP_Datathon_Passos_Magicos')),
        'missao-obesidade': missao('MISSÃO EM GRUPO', 'Nível de obesidade', ['Classificação, aplicativo e exame', 'das limitações dos dados.'], 'LightGBM · Streamlit', 'medidor', repo=por_nome.get('FIAP_Tech_Challenge_04_Obesidade')),
        'missao-vinhos': missao('MISSÃO CONCLUÍDA', 'Exportação de vinhos', ['16 anos de dados públicos da', 'Embrapa em uma base única.'], 'Python · Jupyter', 'grafico', repo=por_nome.get('FIAP_Tech_Challenge_01')),
        'missao-api': missao('MISSÃO CONCLUÍDA', 'API de tarefas', ['Usuários, login por token e banco', 'versionado por migrações.'], 'FastAPI · SQLAlchemy · Alembic', 'chave', repo=por_nome.get('fastapi_sync')),
    }
    for nome, conteudo in imagens.items():
        (SAIDA / f'{nome}.svg').write_text(conteudo, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
