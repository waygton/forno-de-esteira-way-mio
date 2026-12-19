# -*- coding: utf-8 -*-
"""
WAY-MIO v1 - PDF de MONTAGEM E MATERIAIS.
Usa o mesmo modelo de gerar_forno.py: desenha cada passo da montagem (pecas novas em laranja),
separa os parafusos de cada passo e junta as listas de pecas, parafusos e compras.
Saida: saida/WAY-MIO_v1_montagem_e_materiais.pdf  (rodar depois de gerar_forno.py)
"""
import os, re, datetime, subprocess, html
from collections import OrderedDict

import markdown
import gerar_forno as gf

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "saida")
PASTA_IMG = os.path.join(SAIDA, "montagem")
RAIZ = os.path.dirname(AQUI)
os.makedirs(PASTA_IMG, exist_ok=True)
LARANJA = (0.98, 0.52, 0.12)

# ---------------------------------------------------------------------
# PASSOS DA MONTAGEM: (titulo, regex das pecas/locais, texto)
# ---------------------------------------------------------------------
PASSOS = [
    ("Base: fundo da carcaça, pés e isolamento do fundo",
     r"^Pe regulavel|^Carcaca - fundo|^Isolamento - fundo|Fundo da carcaca|Pes regulaveis",
     ["Toda junta é **chapa sobre aba dobrada de 15 mm**: o parafuso atravessa uma chapa e entra na porca rebite da aba da outra. Antes de começar, coloque as **porcas rebite** nas abas: broca de 7 mm para M5 e de 9 mm para M6. É bem mais fácil com a chapa solta.",
      "Vire o **fundo da carcaça** de cabeça para baixo (abas para baixo) e prenda os **4 pés reguláveis** pela flange de 4 furos (M6 com 2 arruelas e porca autotravante).",
      "Desvire o fundo e deite a **manta cerâmica de 50 mm** sobre ele. Use luvas, manga comprida e máscara PFF2: a fibra irrita a pele e não deve ser respirada."]),
    ("Câmara interna e túneis (caixa de cozimento)",
     r"^Camara - |^Tunel |Tunel na camara|Camara interna",
     ["Monte a **câmara interna**: piso, paredes e cabeceiras, unidos pelas abas com M5 e porca rebite.",
      "Monte os **túneis** de entrada e de saída e prenda-os nas cabeceiras da câmara (M5 por dentro).",
      "A câmara é **flutuante**: a 350 °C o inox cresce cerca de 4 mm. Nos suportes de furo oblongo, aperte o parafuso M5 com arruela larga e porca autotravante **só até encostar e volte 1/4 de volta**. Ela precisa poder escorregar, senão a chapa empena.",
      "Apoie a câmara sobre a manta do fundo, centralizada."]),
    ("Resistências, termopares e isolamento",
     r"^Resistencia|^Isolamento|Termopar|Resistencias: passagem",
     ["Passe as **8 resistências do teto (500 W)** e as **8 do fundo (440 W)** pelos furos das paredes da frente e de trás, com a porca e a arruela do terminal dos dois lados. Aperte com a mão e dê só mais 1/4 de volta: o terminal é de cerâmica e trinca.",
      "Coloque os **2 termopares tipo K** (rosca M8), um no teto e um no fundo, entrando pela traseira, com a ponta a uns 30 mm da resistência mais próxima.",
      "Envolva a câmara com a **manta de 50 mm** (laterais, cabeceiras e topo), sem tampar os terminais. Deixe 10 mm de folga em volta dos túneis."]),
    ("Carcaça externa: laterais e cabeceiras",
     r"^Carcaca - lateral|^Cabeceira|Lateral (frontal|traseira)|Cabeceiras|Tunel na carcaca",
     ["Feche a **lateral da frente**, a **lateral de trás** e as **duas cabeceiras** com M5 ISO 7380 nas porcas rebite das abas.",
      "Ligue os túneis à carcaça pelos **furos oblongos** (o mesmo aperto do passo 2). Na linha de cima use o **escareado**, porque ele fica atrás da placa de abertura.",
      "Confira o esquadro medindo as duas diagonais da boca de cada cabeceira: a diferença deve ser menor que 2 mm."]),
    ("Mecânica da esteira: braços, mancais, eixos, engrenagens e esticador",
     r"Braco|Mancal|esticador|Esticador|Trilho|Barra|Engrenagens|Travessas|^Eixo|^Engrenagem|^Dente|^Cubo|^Placa do esticador|^Batente|^Parafuso esticador|^Porca e contraporca",
     ["Prenda os **4 braços de suporte** (inox 2 mm, em L) nas cabeceiras: 2 M6 em cada aba.",
      "Prenda os **mancais UCFL204** nos braços com M10. No eixo livre (entrada) o mancal corre no **rasgo da placa do esticador**.",
      "Monte as **3 engrenagens** em cada eixo de Ø 20 e trave cada uma com o parafuso sem cabeça M6. Elas ficam nos **vãos da tela**: confira com um pedaço da tela antes de apertar.",
      "Coloque os **trilhos laterais** e as **5 barras de apoio** de Ø 6 mm. Confira se os dois eixos estão **paralelos**: meça a distância entre eles dos dois lados, a diferença deve ser menor que 1 mm."]),
    ("Tela flat-flex e tensão",
     r"^Haste|^Fita longitudinal|^Tela flat",
     ["Passe a **tela flat-flex de 520 × 3000 mm** por cima dos trilhos, abraçando as engrenagens dos dois eixos, e feche a emenda com o elo que vem com a tela.",
      "**Tensão:** aperte os 2 parafusos esticadores M10 por igual, meia volta de cada vez. No meio do forno, a tela deve **levantar cerca de 25 mm** puxada com a mão. Tela esticada demais quebra as hastes e gasta os mancais.",
      "Gire o eixo à mão por umas 5 voltas completas. A tela não pode encostar num trilho só: se ela puxar para um lado, solte o esticador desse lado."]),
    ("Caixa do motor, motor, polias e correia",
     r"Caixa do motor|Cantoneira interna|Mao-francesa|Placa de fixacao|Reforco|Bucha|Redutor|Placa do motor|Flange da caixa|Veneziana da caixa|Polias|^Motor|^Polia|^Correia|^Eixo de saida",
     ["Monte a **caixa do motor**: o fundo e os 4 lados, com as cantoneiras internas e M5. Prenda a **flange** (lado 1) no comando com 6 M6 e as **buchas de 20 mm**, e coloque a **mão-francesa** por baixo.",
      "Prenda o **NEMA 17 com redutor** na placa (4 M4, conforme a furação do redutor) e a placa no fundo da caixa pelos **rasgos** (4 M6).",
      "Coloque as **polias HTD 20T** (furo de 8 mm no redutor, furo de 20 mm no eixo), alinhadas com uma régua, e trave os parafusos sem cabeça M5.",
      "O motor fica **na altura do eixo da esteira**, a 90 mm dele. Coloque a **correia HTD 280-5M-15** e deslize a placa do motor pelos **rasgos horizontais**, afastando-a do eixo, até a correia **ceder cerca de 5 mm** com o dedo no meio. Aperte os 4 M6 da placa.",
      "Feche a caixa com a **tampa removível** (4 parafusos recartilhados)."]),
    ("Caixa de comando e parte elétrica",
     r"^Comando -|Canal de bornes|Painel frontal|Tampa do comando|Fundo do comando|Trilho DIN|Dissipador|Aterramento|SSR|Ventilador|Tela touch|^Moldura|^Botao|^Base do botao|^Chave|^Sinaleiro|^Grelha|^Prensa",
     ["Monte a **caixa de comando**: fundo, laterais, painel frontal (com a moldura da tela) e tampa, com M5.",
      "No fundo, coloque os **2 trilhos DIN** com o contator de 40 A, o driver do motor, a fonte de 24 V, a fonte de 5 V e os bornes. Os **SSR** vão sobre o dissipador, com pasta térmica.",
      "No painel ficam a **tela touch de 7\"** (4 M3 com espaçador), o **botão de emergência**, a **chave geral** e os **sinaleiros**. Instale também o **ventilador de 120 mm** com a grelha.",
      "O **termostato de segurança** (rearme manual, cerca de 380 °C) e o botão de emergência cortam a **bobina do contator**: com eles abertos, nada esquenta e o motor não anda.",
      "A força entra pelo **prensa-cabo PG21** atrás, com cabo PP de 3 × 6 mm² (2 fases e terra). Ligue o **terra** na carcaça (M6 com arruela dentada). No quadro: **disjuntor bipolar de 40 A e DR**. **Ligação feita por eletricista (NR-10).**"]),
    ("Fechamento: tampo, tampa ventilada, coifas, bocas e proteções",
     r".*",
     ["Feche o **tampo da carcaça** com M5. Por cima vão a **tampa ventilada** e os 4 espaçadores (M6 × 40), que deixam 30 mm de ar entre as duas chapas.",
      "Prenda as **coifas defletoras** nas cabeceiras e as **placas de abertura** com os manípulos. Regule as bocas na altura da pizza mais alta mais 10 mm.",
      "Coloque as **bandejas de migalhas** e as **4 proteções dos mancais**, cuja tampa sai com os recartilhados para esticar a tela.",
      "**Primeira queima:** com o forno vazio, ligue a 300 °C por 1 hora, em local ventilado. A manta e o óleo das chapas soltam fumaça e cheiro nessa primeira vez, e isso é normal.",
      "**Testes finais:** o botão de emergência corta tudo; abrir o termostato desliga o contator; a esteira anda nos dois sentidos; a temperatura estabiliza no valor marcado na tela (±5 °C)."]),
]
# ordem de verificacao (o mais especifico primeiro); o ultimo passo pega o resto
PRIORIDADE = [8, 0, 2, 1, 3, 5, 6, 7, 4]
RE_FECHO = r"Protecao do mancal|Protecoes dos mancais|Tampa das protecoes|Veneziana da protecao|Tampa ventilada|Espacador da tampa|Carcaca - tampo|Tampo da carcaca|Coifa|Placa de abertura|Placas de abertura|Manipulo|Bandeja"


def passo_de(texto):
    if re.search(RE_FECHO, texto):
        return 8
    for i in PRIORIDADE:
        if i == 8:
            continue
        if re.search(PASSOS[i][1], texto):
            return i
    return 8


def desenho_fixadores(png):
    """Desenho tecnico das 4 juntas tipicas, em corte (rosca na convencao ISO 6410:
    linha grossa no diametro externo, fina no diametro de raiz)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Polygon
    P = {4: .7, 5: .8, 6: 1.0, 10: 1.5}
    JUNTAS = [
        dict(t="Chapa sobre aba + porca rebite\nISO 7380 M5 × 12 (aperto 3 N·m)", d=5, L=12, cab="abaulada", dk=9.5, k=2.75, s=3,
             chapas=[1, 1], porca="rebite", rc=3.45, lc=13, rb=5, kb=1.0),
        dict(t="Furo oblongo (câmara flutuante)\nDIN 933 M5 × 16 + arruela larga\n+ autotravante (encostar e voltar 1/4)", d=5, L=16, cab="sext", sw=8, k=3.5,
             chapas=[1, 1], porca="sext", ra=7.5, ta=1.2, rs=4.62, hs=6.3, oblongo=True),
        dict(t="Placa do motor / pés\nDIN 933 M6 × 16 + 2 arruelas\n+ autotravante (aperto 6 N·m)", d=6, L=16, cab="sext", sw=10, k=4,
             chapas=[1, 1], porca="sext", ra=6, ta=1.6, rs=5.77, hs=8, arr_cima=True),
        dict(t="Mancal UCFL204 no braço\nDIN 933 M10 × 35 + 2 arruelas\n+ autotravante (aperto 25 N·m)", d=10, L=35, cab="sext", sw=16, k=6.4,
             chapas=[2, 11], porca="sext", ra=10, ta=2, rs=9.24, hs=12, arr_cima=True),
    ]
    fig, axs = plt.subplots(1, 4, figsize=(12.5, 6.2))
    for ax, j in zip(axs, JUNTAS):
        d, L, Pp = j["d"], j["L"], P[j["d"]]
        rmin = d / 2 - .6134 * Pp
        W = max(26, d * 4)
        y = 0
        # arruela sob a cabeca
        if j.get("arr_cima"):
            ax.add_patch(Rectangle((-j["ra"], 0), 2 * j["ra"], j["ta"], fc="#dfe3e8", ec="k", lw=.8, hatch="////"))
            y0c = j["ta"]
        else:
            y0c = 0
        # chapas em corte
        for i, t in enumerate(j["chapas"]):
            folga = d / 2 + (2.5 if j.get("oblongo") and i == 0 else .3)
            for sx in (-1, 1):
                ax.add_patch(Rectangle((sx * folga if sx > 0 else -W / 2, y - t), W / 2 - folga, t,
                                       fc="#c9ccd1", ec="k", lw=.8, hatch="\\\\\\\\" if i % 2 else "////"))
            y -= t
            if i == 0 and j["porca"] == "rebite":
                y -= j["kb"]                # a cabeca plana da porca rebite fica entre as chapas
        g = -y
        # cabeca
        if j["cab"] == "abaulada":
            import numpy as np
            th = np.linspace(0, np.pi, 30)
            pts = [(-j["dk"] / 2, y0c)] + [(-j["dk"] / 2 * np.cos(a), y0c + .35 + (j["k"] - .35) * np.sin(a)) for a in th] + [(j["dk"] / 2, y0c)]
            ax.add_patch(Polygon(pts, fc="#e9ebee", ec="k", lw=1.3))
            ax.plot([-j["s"] / 2, -j["s"] / 2, j["s"] / 2, j["s"] / 2], [y0c + j["k"], y0c + j["k"] - j["s"] * .75, y0c + j["k"] - j["s"] * .75, y0c + j["k"]], "k--", lw=.6)
        else:
            e = j["sw"] / .866
            ax.add_patch(Rectangle((-e / 2, y0c), e, j["k"], fc="#e9ebee", ec="k", lw=1.3))
            ax.plot([-e / 4, -e / 4], [y0c, y0c + j["k"]], "k-", lw=.6); ax.plot([e / 4, e / 4], [y0c, y0c + j["k"]], "k-", lw=.6)
        # corpo + rosca
        ax.add_patch(Rectangle((-d / 2, -L), d, L, fc="#f4f5f7", ec="k", lw=1.3))
        ax.plot([-rmin, -rmin], [-L + Pp, 0], "k-", lw=.5); ax.plot([rmin, rmin], [-L + Pp, 0], "k-", lw=.5)
        ax.plot([-d / 2, -rmin, rmin, d / 2], [-L + Pp * .6, -L, -L, -L + Pp * .6], "k-", lw=1.0)
        # porca
        if j["porca"] == "rebite":
            rc, lc, rb, kb = j["rc"], j["lc"], j["rb"], j["kb"]
            ya = -j["chapas"][0] - kb       # face da aba (a cabeca da porca fica entre as chapas)
            rr = rc + 1.3
            for sx in (-1, 1):
                ax.add_patch(Polygon([(sx * d / 2, ya + kb), (sx * rb, ya + kb), (sx * rb, ya), (sx * rc, ya), (sx * rc, -g),
                                      (sx * rr, -g - .9), (sx * rr, -g - 1.6), (sx * rc, -g - 2.8), (sx * rc, ya - lc),
                                      (sx * d / 2, ya - lc)], fc="#b8bec7", ec="k", lw=1.0, hatch="xx"))
            ax.annotate("porca rebite cabeça plana\n(tipo Tubtara®) M5:\nD 6,9 · L 13 · B 10 · K 1\nfuro 7 mm · chapa 0,5 a 2", (rr, -g - 1.2),
                        (W / 2 + 4, ya - lc - 3), fontsize=6.5, ha="right", arrowprops=dict(arrowstyle="-", lw=.5))
        else:
            ra, ta, rs, hs = j["ra"], j["ta"], j["rs"], j["hs"]
            ax.add_patch(Rectangle((-ra, -g - ta), 2 * ra, ta, fc="#dfe3e8", ec="k", lw=.8, hatch="////"))
            e = rs * 2
            ax.add_patch(Rectangle((-e / 2, -g - ta - hs * .72), e, hs * .72, fc="#e9ebee", ec="k", lw=1.2))
            ax.add_patch(Rectangle((-e / 2 * .86, -g - ta - hs), e * .86, hs * .28, fc="#7fa6e6", ec="k", lw=.8))
            ax.text(e / 2 + .6, -g - ta - hs * .86, "nylon", fontsize=6.5, va="center")
        # cotas
        xd = W / 2 + 1.5
        ax.annotate("", (xd, 0), (xd, -L), arrowprops=dict(arrowstyle="<->", lw=.6))
        ax.text(xd + .6, -L / 2, f"L = {L}", fontsize=7.5, rotation=90, va="center")
        ax.annotate("", (-d / 2, -L - 2.2), (d / 2, -L - 2.2), arrowprops=dict(arrowstyle="<->", lw=.6))
        ax.text(0, -L - 3.6, f"M{d} × {Pp:g}".replace(".", ","), fontsize=7.5, ha="center", va="top")
        ax.text(-W / 2, 0.4, "chapa 1 mm" if j["chapas"][0] == 1 else "braço 2 mm", fontsize=6.5)
        ax.set_title(j["t"], fontsize=8.5, loc="left")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-W / 2 - 1, W / 2 + 5); ax.set_ylim(-max(L, g + 20) - 7, 12)
    fig.suptitle("Juntas parafusadas típicas, em corte (tudo em inox A2; rosca métrica grossa ISO 261)", fontsize=11, x=.01, ha="left")
    fig.tight_layout()
    fig.savefig(png, dpi=170)
    plt.close(fig)


def md(texto):
    return markdown.markdown(texto, extensions=["tables"])


def main():
    gf.montar_modelo()
    # passo de cada peca
    for p in gf.PECAS:
        p["_passo"] = passo_de(p["nome"] + " | " + p.get("local", ""))
    # parafusos por passo
    fix_passo = [OrderedDict() for _ in PASSOS]
    for spec, f in gf.FIXADORES.items():
        for loc, n in f["locais"].items():
            i = passo_de(loc + " | " + spec)
            fix_passo[i].setdefault(spec, []).append((loc, n))

    # imagens de cada passo (acumulado; pecas novas em laranja)
    imgs = []
    for k, (tit, _, _) in enumerate(PASSOS):
        for p in gf.PECAS:
            p["_cor"] = LARANJA if p["_passo"] == k else None
        png = os.path.join(PASTA_IMG, f"passo_{k + 1:02d}.png")
        vista = (1.0, -1.25, 0.95) if k < 6 else (1.0, -1.25, 0.85)
        gf.render_zbuffer(lambda p, k=k: p["_passo"] <= k, png, f"PASSO {k + 1} - {tit.upper()}", vista=vista, largura=1500)
        imgs.append(png)
        print("passo", k + 1, "ok")
    for p in gf.PECAS:
        p["_cor"] = None

    def rel(caminho):
        return os.path.relpath(caminho, SAIDA).replace("\\", "/")

    hoje = datetime.date.today().strftime("%d/%m/%Y")
    H = []
    H.append(f"""<section class="capa">
<p class="sobre">Manual de montagem e lista de materiais</p>
<h1>WAY-MIO v1</h1>
<p class="sub">Forno elétrico de esteira para pizza, em inox 304 de 1 mm, montagem parafusada</p>
<img src="forno_v1_3D_externo.png" alt="Vista externa do forno">
<table class="fig"><tr>
<td><b>500 mm</b>esteira flat-flex</td><td><b>500 × 700 mm</b>câmara</td><td><b>7,5 kW</b>220 V, 2 fases, 34 A</td>
<td><b>1 a 15 min</b>tempo de forno</td><td><b>até 400 °C</b>teto e fundo, controle PID</td></tr></table>
<p class="data">Projeto preliminar · {hoje} · medidas em mm · gerado por gerar_forno.py e gerar_pdf.py</p>
</section>""")

    H.append("""<section><h2>Antes de começar</h2>
<h3>Ferramentas</h3>
<ul><li>Rebitadeira de porca rebite (M5 e M6), furadeira, brocas de 7 e 9 mm (as de 4, 6,5 e 12 mm também são usadas)</li>
<li>Chaves Allen de 3 e 4 mm (ISO 7380), chaves de boca de 8, 10, 13 e 16 mm, chave Allen de 2,5 mm (sem cabeça M5/M6)</li>
<li>Trena, esquadro, régua de 1 m (alinhar polias), nível</li>
<li>Luvas, óculos e máscara PFF2 (manta cerâmica)</li></ul>
<h3>Regras gerais</h3>
<ul><li>Todos os parafusos são de <b>inox A2</b>: <b>M5</b> para chapa com chapa e <b>M6</b> onde há carga. Só fogem disso os furos que a peça comprada impõe (M10 nos mancais e no esticador, M4 no redutor, no SSR e no ventilador, M3 na tela).</li>
<li>Inox com inox <b>gripa</b> (a rosca trava). Passe um pouco de pasta antigripante nas roscas e não use parafusadeira em alta rotação.</li>
<li>As chapas são cortadas a laser e dobradas a partir dos DXF. As abas de 15 a 20 mm recebem as porcas rebite.</li>
<li>Nas imagens de cada passo, as peças <b style="color:#e07a10">em laranja</b> são as que entram naquele passo.</li></ul>
</section>""")

    for k, (tit, _, textos) in enumerate(PASSOS):
        lis = "".join(f"<li>{md(t)[3:-4]}</li>" for t in textos)
        tab = ""
        if fix_passo[k]:
            linhas = ""
            for spec, locs in fix_passo[k].items():
                n = sum(q for _, q in locs)
                onde = "; ".join(f"{html.escape(l)} ({q})" for l, q in locs)
                linhas += f"<tr><td class='n'>{n}</td><td>{html.escape(spec)}</td><td>{onde}</td></tr>"
            tab = f"<h3>Parafusos deste passo</h3><table class='lista'><tr><th>Qtd</th><th>Conjunto</th><th>Onde</th></tr>{linhas}</table>"
        H.append(f"""<section class="passo"><h2><span>Passo {k + 1}</span> {tit}</h2>
<img src="{rel(imgs[k])}" alt="Passo {k + 1}"><ol>{lis}</ol>{tab}</section>""")

    png_fix = os.path.join(PASTA_IMG, "juntas_parafusadas.png")
    desenho_fixadores(png_fix)
    H.append(f"""<section class="paisagem"><h2>Parafusos e roscas: as 4 juntas típicas</h2>
<img src="{rel(png_fix)}" alt="Juntas parafusadas">
<table class="lista"><tr><th>Rosca</th><th>Passo</th><th>Chave</th><th>Onde</th><th>Aperto recomendado (inox A2-70, com antigripante)</th></tr>
<tr><td>M4</td><td>0,7</td><td>Allen 3</td><td>redutor, SSR, ventilador</td><td>2 N·m</td></tr>
<tr><td>M5</td><td>0,8</td><td>Allen 3 (ISO 7380) / boca 8</td><td>chapas, em porca rebite</td><td>3 N·m (mais que isso gira a porca rebite na chapa de 1 mm)</td></tr>
<tr><td>M6</td><td>1,0</td><td>Allen 4 / boca 10</td><td>braços, motor, pés, tampa ventilada</td><td>5 N·m em porca rebite; 6 N·m com autotravante</td></tr>
<tr><td>M10</td><td>1,5</td><td>boca 16</td><td>mancais e esticador</td><td>25 N·m</td></tr></table>
</section>""")
    H.append("""<section class="paisagem"><h2>Desenho 2D: vistas, cortes e cotas</h2>
<img src="forno_v1_vistas_2D.png" alt="Vistas 2D"></section>""")
    H.append("""<section><h2>Vistas 3D</h2>
<img class="meia" src="forno_v1_3D_externo_traseira.png" alt="Traseira">
<img class="meia" src="forno_v1_3D_interior.png" alt="Interior">
<img class="meia" src="forno_v1_3D_detalhe_tracao.png" alt="Tração">
<img class="meia" src="forno_v1_3D_detalhe_esticador.png" alt="Esticador"></section>""")

    for nome, arq in (("Materiais: lista de peças e parafusos", os.path.join(SAIDA, "LISTA_DE_PECAS.md")),
                      ("Materiais: lista de compras", os.path.join(RAIZ, "LISTA_DE_COMPRAS.md"))):
        txt = open(arq, encoding="utf-8").read()
        txt = re.sub(r"^# .*\n", "", txt, count=1)
        H.append(f"<section class='materiais'><h2>{nome}</h2>{md(txt)}</section>")

    css = """
@page{size:A4;margin:14mm 13mm 16mm}
@page paisagem{size:A4 landscape;margin:10mm}
body{font:10pt/1.45 'Segoe UI',Arial,sans-serif;color:#1a1a1a}
h1{font-size:44pt;margin:0;letter-spacing:-1px}
h2{font-size:17pt;margin:0 0 8px;border-bottom:2px solid #c8331f;padding-bottom:4px}
h2 span{color:#c8331f;margin-right:6px}
h3{font-size:11.5pt;margin:12px 0 4px}
section{break-before:page}
section.capa{break-before:auto;text-align:center;padding-top:20mm}
.capa .sobre{color:#c8331f;font-weight:700;letter-spacing:2px;text-transform:uppercase;margin:0}
.capa .sub{font-size:13pt;color:#444;margin:4px 0 10mm}
.capa img{width:100%;max-height:120mm;object-fit:contain}
table.fig{width:100%;margin:8mm 0;border-collapse:collapse}
table.fig td{border-left:3px solid #c8331f;padding:2px 8px;text-align:left;font-size:9pt;color:#555;vertical-align:top}
table.fig b{display:block;font-size:14pt;color:#111}
.data{color:#777;font-size:9pt;margin-top:14mm}
.passo img{display:block;width:100%;max-height:118mm;object-fit:contain;margin:6px 0 8px}
ol{padding-left:18px;margin:0}ol li{margin-bottom:5px}
table{border-collapse:collapse;width:100%;font-size:8pt;margin:4px 0 10px}
th,td{border:1px solid #ccc;padding:3px 5px;vertical-align:top;text-align:left}
th{background:#f1efea}
td.n{text-align:right;font-weight:700;white-space:nowrap}
section.paisagem{page:paisagem}
section.paisagem img{width:100%;max-height:175mm;object-fit:contain}
img.meia{width:49%;max-height:115mm;object-fit:contain}
.materiais table{font-size:7.5pt}
.materiais a{color:#1a4f8a;word-break:break-all}
.materiais h2{font-size:15pt}
.materiais h1{font-size:15pt}
.materiais h3{font-size:11pt}
tr{break-inside:avoid}
"""
    doc = f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>WAY-MIO v1 - montagem e materiais</title><style>{css}</style></head><body>{''.join(H)}</body></html>"
    arq_html = os.path.join(SAIDA, "_montagem.html")
    open(arq_html, "w", encoding="utf-8").write(doc)
    pdf = os.path.join(SAIDA, "WAY-MIO_v1_montagem_e_materiais.pdf")
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", "file:///" + arq_html.replace("\\", "/")],
                   check=True, timeout=180, capture_output=True)
    os.remove(arq_html)
    print("PDF:", pdf, os.path.getsize(pdf), "bytes")


if __name__ == "__main__":
    main()
