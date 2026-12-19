# -*- coding: utf-8 -*-
"""
Forno de esteira eletrico v1 - modelo parametrico.
Gera, numa unica rodada:
  saida/forno_v1_vistas_2D.dxf   vistas, cortes e cotas (AutoCAD)
  saida/forno_v1_3D.dxf          modelo 3D (polyface, uma camada por grupo)
  saida/forno_v1.step            sólidos 3D (AP214), um por peca, com cor
  saida/forno_v1_completo.stl    3D para o Visualizador 3D do Windows
  saida/forno_v1_interno.stl     3D sem a carcaca (mostra o interior)
  saida/forno_v1_vistas_2D.svg / .png
  saida/forno_v1_iso_externo.svg / .png
  saida/forno_v1_iso_interno.svg / .png
  saida/LISTA_DE_PECAS.md
Unidades: mm. Material das chapas: inox AISI 304, 1 mm.
Rodar:  python gerar_forno.py
"""
import math, os, struct, datetime
from collections import OrderedDict

import numpy as np
import ezdxf
from ezdxf.enums import TextEntityAlignment
from ezdxf.render import MeshBuilder

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "saida")
os.makedirs(SAIDA, exist_ok=True)

# =====================================================================
# PARAMETROS (mude aqui e rode de novo)
# =====================================================================
T = 1.0              # espessura das chapas (inox 304)
L_CAM = 700.0        # comprimento interno da camara (X)
W_CAM = 560.0        # largura interna da camara (Y)
W_BELT = 520.0       # largura da tela (util 500)
ISO = 50.0           # espessura do isolamento
H_PE = 100.0         # altura dos pes
Z_PISO = H_PE + T + ISO          # piso interno da camara = 151
Z_RES_INF = 180.0                # eixo das resistencias de baixo
Z_RETORNO = 204.0                # ramo de retorno da esteira
Z_ESTEIRA = 250.0                # face de cima da esteira
Z_ABERT_INF = 195.0              # abertura do tunel (embaixo)
Z_ABERT_SUP = 360.0              # abertura do tunel (em cima) -> util 110 acima da esteira
Z_RES_SUP = 385.0                # eixo das resistencias de cima
Z_TETO = 420.0                   # teto interno da camara
Z_TOPO = Z_TETO + T + ISO        # topo da carcaca = 471
Y_ABERT = 275.0                  # meia largura da abertura do tunel
X_ESTEIRA = 715.0                # posicao dos eixos da esteira (+-)
N_RES = 8                        # resistencias por banco
D_RES = 8.0                      # diametro das resistencias
P_SUP, P_INF = 500, 440          # potencia (W) por resistencia
COMANDO_PROF = 130.0             # profundidade da caixa de comando (frente)
CANAL_TRAS = 40.0                # canal de bornes atras

XI = L_CAM / 2                   # 350
XO = XI + ISO + T                # 401  (face externa das cabeceiras)
YI = W_CAM / 2                   # 280
YO = YI + ISO + T                # 331
Y_FRENTE = -(YO + COMANDO_PROF)  # -461
Y_TRAS = YO + CANAL_TRAS         # 371

# =====================================================================
# MODELO 3D: lista de pecas
# =====================================================================
CAMADAS = OrderedDict([
    # nome: (cor ACI, rgb, descricao)
    ("CARCACA",      (9,   (0.78, 0.80, 0.83), "Carcaca externa inox 1 mm")),
    ("PROTECOES",    (9,   (0.80, 0.82, 0.86), "Caixas inox 1 mm (comando, motor, protecoes)")),
    ("CAMARA",       (8,   (0.62, 0.63, 0.66), "Camara interna inox 1 mm")),
    ("ISOLAMENTO",   (2,   (0.96, 0.86, 0.45), "Manta ceramica 50 mm")),
    ("RESISTENCIAS", (30,  (0.95, 0.40, 0.10), "Resistencias tubulares")),
    ("ESTEIRA",      (4,   (0.30, 0.32, 0.36), "Tela, trilhos, apoios")),
    ("EIXOS",        (6,   (0.70, 0.30, 0.70), "Eixos, engrenagens, mancais")),
    ("MOTOR",        (5,   (0.15, 0.20, 0.45), "Motor de passo e correia")),
    ("COMANDO",      (7,   (0.20, 0.20, 0.22), "Painel e componentes")),
    ("BANDEJAS",     (9,   (0.85, 0.86, 0.88), "Bandejas de migalhas")),
    ("PORTAS",       (9,   (0.70, 0.72, 0.76), "Placas de abertura regulavel")),
    ("PES",          (250, (0.10, 0.10, 0.10), "Pes regulaveis")),
    ("FIXACAO",      (1,   (0.95, 0.72, 0.10), "Parafusos e fixadores inox A2")),
])

PECAS = []
PARAM_TELA = {}


def caixa(nome, camada, x0, x1, y0, y1, z0, z1, chapa=False, corte=False, vis="all"):
    """Bloco retangular. chapa=True entra na lista de chapas. corte=True some na vista interna.
    vis: 'all' (2D e 3D), '2d' (so desenhos 2D), '3d' (so modelos 3D)."""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    PECAS.append(dict(tipo="caixa", nome=nome, camada=camada, ext=(x0, x1, y0, y1, z0, z1),
                      chapa=chapa, corte=corte, vis=vis))


def cilindro(nome, camada, eixo, c1, c2, r, a0, a1, lados=16, corte=False, vis="all"):
    """Cilindro ao longo de eixo ('x','y','z'); c1,c2 = coordenadas dos outros dois eixos em ordem xyz."""
    a0, a1 = sorted((a0, a1))
    PECAS.append(dict(tipo="cil", nome=nome, camada=camada, eixo=eixo, c=(c1, c2), r=r,
                      a=(a0, a1), lados=lados, chapa=False, corte=corte, vis=vis))


def prisma8(nome, camada, base, topo, corte=False, vis="3d"):
    """Solido convexo de 8 vertices: base = 4 pontos (x,y,z) e topo = 4 pontos, na mesma ordem."""
    PECAS.append(dict(tipo="poli", nome=nome, camada=camada, V=[tuple(p) for p in base] + [tuple(p) for p in topo],
                      chapa=False, corte=corte, vis=vis))


def fita_xz(nome, camada, p0, p1, y, larg, esp, vis="3d"):
    """Fita reta no plano XZ, de p0=(x,z) a p1=(x,z), centrada em y, com largura larg (Y) e espessura esp."""
    (x0, z0), (x1, z1) = p0, p1
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz)
    nx, nz = -dz / L * esp / 2, dx / L * esp / 2
    ya, yb = y - larg / 2, y + larg / 2
    base = [(x0 - nx, ya, z0 - nz), (x1 - nx, ya, z1 - nz), (x1 + nx, ya, z1 + nz), (x0 + nx, ya, z0 + nz)]
    topo = [(x0 - nx, yb, z0 - nz), (x1 - nx, yb, z1 - nz), (x1 + nx, yb, z1 + nz), (x0 + nx, yb, z0 + nz)]
    prisma8(nome, camada, base, topo, vis=vis)


# ---- abas dobradas (recebem a outra chapa e a porca rebite) ----
A_ABA = 15.0   # largura da aba dobrada


def aba(nome, camada, x0, x1, y0, y1, z0, z1, corte=True):
    """Aba dobrada a 90 graus: faz parte da chapa (nao e peca separada); so aparece no 3D."""
    caixa(nome + " - aba dobrada 15 mm", camada, x0, x1, y0, y1, z0, z1, corte=corte, vis="3d")


def abas_gabinete(prefixo, camada, X0, X1, Y0, Y1, Z0, Z1, corte=True):
    """Gabinete de chapa: paredes da frente/tras com abas em cima, embaixo e nas bordas verticais
    (recebem as pontas); paredes das pontas com abas em cima e embaixo. Tampo e fundo
    parafusam de cima/de baixo nas abas horizontais."""
    t, a = T, A_ABA
    for yw, sg, nm in ((Y0, 1, "frente"), (Y1, -1, "tras")):
        ya, yb = yw + sg * t, yw + sg * (t + a)
        aba(f"{prefixo}: parede {nm}, em cima", camada, X0 + t, X1 - t, ya, yb, Z1 - 2 * t, Z1 - t, corte)
        aba(f"{prefixo}: parede {nm}, embaixo", camada, X0 + t, X1 - t, ya, yb, Z0 + t, Z0 + 2 * t, corte)
        aba(f"{prefixo}: parede {nm}, borda vertical", camada, X0 + t, X0 + 2 * t, ya, yb, Z0 + 2 * t, Z1 - 2 * t, corte)
        aba(f"{prefixo}: parede {nm}, borda vertical", camada, X1 - 2 * t, X1 - t, ya, yb, Z0 + 2 * t, Z1 - 2 * t, corte)
    for xw, sg in ((X0, 1), (X1, -1)):
        xa, xb = xw + sg * t, xw + sg * (t + a)
        aba(f"{prefixo}: ponta, em cima", camada, xa, xb, Y0 + t + a, Y1 - t - a, Z1 - 2 * t, Z1 - t, corte)
        aba(f"{prefixo}: ponta, embaixo", camada, xa, xb, Y0 + t + a, Y1 - t - a, Z0 + t, Z0 + 2 * t, corte)


# ---- parafusos e fixadores (todos inox A2) ----
FIXADORES = OrderedDict()   # especificacao -> {n, locais}
CABECA = {  # raio, altura da cabeca, lados
    "M5": (4.75, 2.75, 10),    # ISO 7380 M5 (abaulada, sextavado interno)
    "M6": (5.25, 3.3, 10),     # ISO 7380 M6
    "M5c": (4.25, 5.0, 10),    # DIN 912 M5 (cilindrica)
    "M6h": (5.0, 4.0, 6),      # DIN 933 M6 (sextavada)
    "M10": (8.5, 6.4, 6),      # DIN 933 M10 (sextavada)
    "M5r": (8.0, 6.0, 14),     # parafuso recartilhado M5 (aperto a mao)
    "M4c": (3.5, 4.0, 10),     # DIN 912 M4
    "M5h": (4.62, 3.5, 6),     # DIN 933 M5 (sextavada, chave 8)
}
DIAM = {"M5": 5, "M6": 6, "M5c": 5, "M6h": 6, "M10": 10, "M5r": 5, "M4c": 4, "M5h": 5}
PASSO_ROSCA = {4: 0.7, 5: 0.8, 6: 1.0, 10: 1.5}           # rosca metrica grossa (ISO 261)
# porca rebite de cabeca plana (tipo Tubtara), medidas do fornecedor: D (corpo), L, B (cabeca), K (cabeca)
PORCA_REBITE = {5: (3.45, 13.0, 5.0, 1.0), 6: (4.45, 15.0, 6.25, 1.3)}  # raio corpo, L, raio cabeca, K
PORCA_SEXT = {5: (4.62, 6.3), 6: (5.77, 8.0), 10: (9.24, 12.0)}   # autotravante (com nylon): raio, altura
ARRUELA = {5: (5.0, 1.0), 6: (6.0, 1.6), 10: (10.0, 2.0)}         # raio externo, espessura
FIX_DET = []   # dados de cada parafuso para o visualizador (rosca helicoidal de verdade)


def fixador(spec, local, n=1):
    """So lista (sem desenho): para fixadores escondidos ou que vem com o componente."""
    f = FIXADORES.setdefault(spec, dict(n=0, locais=OrderedDict()))
    f["n"] += n
    f["locais"][local] = f["locais"].get(local, 0) + n


def parafuso(spec, local, eixo, c1, c2, face, sentido, tam="M5", corte=False):
    """Conjunto completo: cabeca apoiada na face (coordenada no eixo, voltada para 'sentido' +1/-1),
    corpo roscado atravessando as chapas e, do outro lado, a porca rebite cravada ou a
    arruela + porca autotravante. No STEP a rosca e 'cosmetica' (corpo no diametro nominal),
    como fazem os programas de CAD; o visualizador desenha a helice de verdade."""
    import re as _re
    if tam == "M5" and "DIN 933" in spec:
        tam = "M5h"
    r, k, lados = CABECA[tam]
    d = DIAM[tam]
    m = _re.search(r"M\d+x(\d+)", spec)
    L = float(m.group(1)) if m else 12.0
    # aperto (espessura atravessada ate a porca)
    if "espacador" in spec:
        g = 30.0
    elif tam == "M10":
        g = 13.0
    elif "bucha" in local.lower():
        g = 22.0
    elif tam == "M4c":
        g = 1.0
    else:
        g = 2 * T
    sv = "3d"
    n0 = len(PECAS)
    # cabeca
    if tam in ("M5", "M6"):          # ISO 7380: cabeca abaulada em 3 degraus
        for f0, f1, fr in ((0, .5, 1.0), (.5, .8, .78), (.8, 1.0, .5)):
            cilindro(spec, "FIXACAO", eixo, c1, c2, r * fr, face + sentido * k * f0, face + sentido * k * f1, 16, corte=corte, vis=sv)
            PECAS[-1]["local"] = local
            PECAS[-1]["fxsub"] = f0 > 0
    else:
        cilindro(spec, "FIXACAO", eixo, c1, c2, r, face, face + sentido * k, lados, corte=corte, vis=sv)
        PECAS[-1]["local"] = local
    cab = len(PECAS) - (3 if tam in ("M5", "M6") else 1)
    PECAS[cab]["fx"] = True
    # corpo roscado (rosca metrica, passo grosso)
    cilindro(f"Rosca M{d} x {PASSO_ROSCA[d]:g} ({spec.split(' +')[0]})", "FIXACAO", eixo, c1, c2, d / 2,
             face, face - sentido * L, 12, corte=corte, vis=sv)
    PECAS[-1]["fxsub"] = True
    porca = "nenhuma"
    if "porca rebite" in spec.lower() and d in PORCA_REBITE:
        porca = "rebite"
        rc, lc, rb, kb = PORCA_REBITE[d]
        ab = g - T                       # face da aba onde a porca entra (lado da chapa parafusada)
        cilindro(f"Porca rebite M{d} inox cabeca plana (cabeca {2 * rb:g} x {kb:g})", "FIXACAO", eixo, c1, c2, rb,
                 face - sentido * (ab - kb), face - sentido * ab, 16, corte=corte, vis=sv)
        PECAS[-1]["fxsub"] = True
        cilindro(f"Porca rebite M{d} inox (corpo d{2 * rc:g} x {lc:g}, recartilhado)", "FIXACAO", eixo, c1, c2, rc,
                 face - sentido * ab, face - sentido * (ab + lc), 12, corte=corte, vis=sv)
        PECAS[-1]["fxsub"] = True
        cilindro(f"Porca rebite M{d} inox (ressalto cravado atras da aba)", "FIXACAO", eixo, c1, c2, rc + 1.3,
                 face - sentido * g, face - sentido * (g + 2.5), 12, corte=corte, vis=sv)
        PECAS[-1]["fxsub"] = True
    elif "autotravante" in spec.lower() and d in PORCA_SEXT:
        porca = "sext"
        ra, ta = ARRUELA[d]
        rs, hs = PORCA_SEXT[d]
        cilindro(f"Arruela lisa M{d} inox", "FIXACAO", eixo, c1, c2, ra, face - sentido * g, face - sentido * (g + ta), 16, corte=corte, vis=sv)
        PECAS[-1]["fxsub"] = True
        cilindro(f"Porca autotravante M{d} inox (anel de nylon)", "FIXACAO", eixo, c1, c2, rs,
                 face - sentido * (g + ta), face - sentido * (g + ta + hs), 6, corte=corte, vis=sv)
        PECAS[-1]["fxsub"] = True
    for q in PECAS[n0:]:
        q["local"] = local
    FIX_DET.append(dict(spec=spec, local=local, eixo=eixo, c=(c1, c2), face=face, s=sentido, tam=tam, d=d,
                        L=L, g=g, porca=porca, corte=corte))
    fixador(spec, local)


P_M5 = "Parafuso M5x12 ISO 7380 inox A2 + porca rebite M5 inox"
P_M5_PORCA = "Parafuso M5x12 ISO 7380 inox A2 + arruela + porca autotravante M5"
P_M5_OBL = "Parafuso M5x16 DIN 933 inox A2 + arruela larga + porca autotravante M5 (furo oblongo, dilatacao)"
P_M5_ESC = "Parafuso M5x12 ISO 10642 escareado inox A2 + porca rebite M5"
P_M6 = "Parafuso M6x16 ISO 7380 inox A2 + porca rebite M6 inox"
P_M6_PORCA = "Parafuso M6x16 DIN 933 inox A2 + 2 arruelas + porca autotravante M6"


# ---- esteira flat-flex (parametros) ----
PASSO_TELA = 12.7      # passo entre hastes (1/2"), padrao flat-flex
D_HASTE = 1.6          # diametro das hastes transversais
N_FITAS = 20           # fitas longitudinais (formam as aberturas)
D_ENGR = 46.0          # diametro primitivo das engrenagens


def montar_modelo():
    # ---------------- carcaca externa (inox 1 mm) ----------------
    caixa("Carcaca - tampo", "CARCACA", -XO, XO, -YO, YO, Z_TOPO - T, Z_TOPO, chapa=True, corte=True)
    caixa("Carcaca - fundo", "CARCACA", -XO, XO, -YO, YO, H_PE, H_PE + T, chapa=True, corte=True)
    caixa("Carcaca - lateral frontal", "CARCACA", -XO, XO, -YO, -YO + T, H_PE, Z_TOPO, chapa=True, corte=True)
    caixa("Carcaca - lateral traseira", "CARCACA", -XO, XO, YO - T, YO, H_PE, Z_TOPO, chapa=True, corte=True)
    for s, lado in ((-1, "esquerda (entrada)"), (1, "direita (saida)")):
        xa, xb = s * (XO - T), s * XO
        caixa(f"Cabeceira {lado} - baixo", "CARCACA", xa, xb, -YO, YO, H_PE, Z_ABERT_INF, chapa=True, corte=True)
        caixa(f"Cabeceira {lado} - cima", "CARCACA", xa, xb, -YO, YO, Z_ABERT_SUP, Z_TOPO, chapa=True, corte=True)
        caixa(f"Cabeceira {lado} - lado frente", "CARCACA", xa, xb, -YO, -Y_ABERT, Z_ABERT_INF, Z_ABERT_SUP, chapa=True, corte=True)
        caixa(f"Cabeceira {lado} - lado tras", "CARCACA", xa, xb, Y_ABERT, YO, Z_ABERT_INF, Z_ABERT_SUP, chapa=True, corte=True)
    # tampa ventilada (escudo termico) 30 mm acima
    caixa("Tampa ventilada superior", "CARCACA", -XO - 10, XO + 10, -YO - 10, YO + 10, Z_TOPO + 29, Z_TOPO + 30, chapa=True, corte=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            caixa("Espacador da tampa", "CARCACA", sx * 300 - 10, sx * 300 + 10, sy * 250 - 10, sy * 250 + 10,
                  Z_TOPO, Z_TOPO + 29, corte=True)

    # ---------------- camara interna (inox 1 mm) ----------------
    caixa("Camara - piso", "CAMARA", -XI - T, XI + T, -YI - T, YI + T, Z_PISO - T, Z_PISO, chapa=True)
    caixa("Camara - teto", "CAMARA", -XI - T, XI + T, -YI - T, YI + T, Z_TETO, Z_TETO + T, chapa=True, corte=True)
    caixa("Camara - parede frontal", "CAMARA", -XI - T, XI + T, -YI - T, -YI, Z_PISO, Z_TETO, chapa=True, corte=True)
    caixa("Camara - parede traseira", "CAMARA", -XI - T, XI + T, YI, YI + T, Z_PISO, Z_TETO, chapa=True)
    for s, lado in ((-1, "entrada"), (1, "saida")):
        xa, xb = s * XI, s * (XI + T)
        caixa(f"Camara - cabeceira {lado} baixo", "CAMARA", xa, xb, -YI, YI, Z_PISO, Z_ABERT_INF, chapa=True)
        caixa(f"Camara - cabeceira {lado} cima", "CAMARA", xa, xb, -YI, YI, Z_ABERT_SUP, Z_TETO, chapa=True)
        caixa(f"Camara - cabeceira {lado} lado frente", "CAMARA", xa, xb, -YI, -Y_ABERT, Z_ABERT_INF, Z_ABERT_SUP, chapa=True)
        caixa(f"Camara - cabeceira {lado} lado tras", "CAMARA", xa, xb, Y_ABERT, YI, Z_ABERT_INF, Z_ABERT_SUP, chapa=True)
        # tunel (liga a camara a carcaca)
        x0, x1 = s * (XI + T), s * (XO - T)
        caixa(f"Tunel {lado} - teto", "CAMARA", x0, x1, -Y_ABERT, Y_ABERT, Z_ABERT_SUP, Z_ABERT_SUP + T, chapa=True)
        caixa(f"Tunel {lado} - piso", "CAMARA", x0, x1, -Y_ABERT, Y_ABERT, Z_ABERT_INF - T, Z_ABERT_INF, chapa=True)
        caixa(f"Tunel {lado} - lado frente", "CAMARA", x0, x1, -Y_ABERT - T, -Y_ABERT, Z_ABERT_INF, Z_ABERT_SUP, chapa=True)
        caixa(f"Tunel {lado} - lado tras", "CAMARA", x0, x1, Y_ABERT, Y_ABERT + T, Z_ABERT_INF, Z_ABERT_SUP, chapa=True)

    # ---------------- isolamento ----------------
    caixa("Isolamento - topo", "ISOLAMENTO", -XO + T, XO - T, -YO + T, YO - T, Z_TETO + T, Z_TOPO - T, corte=True)
    caixa("Isolamento - fundo", "ISOLAMENTO", -XO + T, XO - T, -YO + T, YO - T, H_PE + T, Z_PISO - T, corte=True)
    caixa("Isolamento - frente", "ISOLAMENTO", -XI - T, XI + T, -YO + T, -YI - T, Z_PISO, Z_TETO, corte=True)
    caixa("Isolamento - tras", "ISOLAMENTO", -XI - T, XI + T, YI + T, YO - T, Z_PISO, Z_TETO, corte=True)
    for s in (-1, 1):
        xa, xb = s * (XI + T), s * (XO - T)
        caixa("Isolamento - cabeceira baixo", "ISOLAMENTO", xa, xb, -YO + T, YO - T, Z_PISO, Z_ABERT_INF - T, corte=True)
        caixa("Isolamento - cabeceira cima", "ISOLAMENTO", xa, xb, -YO + T, YO - T, Z_ABERT_SUP + T, Z_TETO, corte=True)
        caixa("Isolamento - cabeceira lado", "ISOLAMENTO", xa, xb, -YO + T, -Y_ABERT - T, Z_ABERT_INF - T, Z_ABERT_SUP + T, corte=True)
        caixa("Isolamento - cabeceira lado", "ISOLAMENTO", xa, xb, Y_ABERT + T, YO - T, Z_ABERT_INF - T, Z_ABERT_SUP + T, corte=True)

    # ---------------- resistencias (atravessam a camara em Y) ----------------
    passo = L_CAM / N_RES
    for i in range(N_RES):
        x = -XI + passo / 2 + i * passo
        cilindro(f"Resistencia teto {P_SUP} W", "RESISTENCIAS", "y", x, Z_RES_SUP, D_RES / 2, -YO - 15, YO + 15, 12)
        cilindro(f"Resistencia fundo {P_INF} W", "RESISTENCIAS", "y", x, Z_RES_INF, D_RES / 2, -YO - 15, YO + 15, 12)

    # ---------------- esteira ----------------
    z_eixo = (Z_ESTEIRA + Z_RETORNO) / 2
    # nos desenhos 2D a tela aparece simplificada (contorno); no 3D, modelada haste por haste
    caixa("Tela flat-flex inox 304 520 x 3000 (loop)", "ESTEIRA", -X_ESTEIRA, X_ESTEIRA, -W_BELT / 2, W_BELT / 2, Z_ESTEIRA - 2, Z_ESTEIRA, vis="2d")
    caixa("Tela da esteira (ramo de retorno)", "ESTEIRA", -X_ESTEIRA, X_ESTEIRA, -W_BELT / 2, W_BELT / 2, Z_RETORNO - 1, Z_RETORNO + 1, vis="2d")

    # --- tela flat-flex real: hastes transversais + fitas longitudinais, abracando as engrenagens ---
    r_h = D_HASTE / 2
    zt = Z_ESTEIRA - r_h                 # centro das hastes no ramo de cima
    Rp = zt - z_eixo                     # raio primitivo do abraco
    zb = z_eixo - Rp                     # ramo de retorno
    A = math.pi * Rp
    reta = 2 * X_ESTEIRA
    L_loop = 2 * reta + 2 * A
    n_hastes = round(L_loop / PASSO_TELA)
    passo = L_loop / n_hastes

    def pos(s):
        s %= L_loop
        if s < reta:
            return (-X_ESTEIRA + s, zt)
        s -= reta
        if s < A:
            th = math.pi / 2 - s / Rp
            return (X_ESTEIRA + Rp * math.cos(th), z_eixo + Rp * math.sin(th))
        s -= A
        if s < reta:
            return (X_ESTEIRA - s, zb)
        s -= reta
        th = -math.pi / 2 - s / Rp
        return (-X_ESTEIRA + Rp * math.cos(th), z_eixo + Rp * math.sin(th))

    meia = W_BELT / 2 - 3
    for k in range(n_hastes):
        x, z = pos(k * passo)
        cilindro("Haste transversal da tela d1,6", "ESTEIRA", "y", x, z, r_h, -W_BELT / 2, W_BELT / 2, 6, vis="3d")
    ys_fitas = [(-meia + i * (2 * meia) / (N_FITAS - 1)) for i in range(N_FITAS)]
    PARAM_TELA.update(dict(x=X_ESTEIRA, zt=zt, zb=zb, ze=z_eixo, Rp=Rp, n=n_hastes, passo=passo,
                           L=L_loop, w=W_BELT, rh=r_h, fitas=ys_fitas, lcam=L_CAM))
    pts_arco = 10
    for y in ys_fitas:
        fita_xz("Fita longitudinal da tela", "ESTEIRA", (-X_ESTEIRA, zt), (X_ESTEIRA, zt), y, 2.0, 1.0)
        fita_xz("Fita longitudinal da tela", "ESTEIRA", (X_ESTEIRA, zb), (-X_ESTEIRA, zb), y, 2.0, 1.0)
        for (s0, s1) in ((reta, reta + A), (2 * reta + A, L_loop)):
            for j in range(pts_arco):
                a = pos(s0 + (s1 - s0) * j / pts_arco)
                b = pos(s0 + (s1 - s0) * (j + 1) / pts_arco - 1e-6)
                fita_xz("Fita longitudinal da tela", "ESTEIRA", a, b, y, 2.0, 1.0)

    for s in (-1, 1):
        caixa("Trilho lateral da esteira (perfil U)", "ESTEIRA", -X_ESTEIRA - 25, X_ESTEIRA + 25,
              s * 265, s * 266.5, Z_ABERT_INF + 2, Z_ESTEIRA + 8, chapa=True)
    for y in (-200, -100, 0, 100, 200):
        cilindro("Barra de apoio da tela d6", "ESTEIRA", "x", y, Z_ESTEIRA - D_HASTE - 3, 3, -X_ESTEIRA + 40, X_ESTEIRA - 40, 8)

    # ---------------- eixos, engrenagens (com dentes), mancais, esticador ----------------
    # engrenagens no centro dos vaos entre fitas (o dente entra na abertura da tela)
    vaos = [(ys_fitas[i] + ys_fitas[i + 1]) / 2 for i in range(N_FITAS - 1)]
    y_engr = [min(vaos, key=lambda v: abs(v - alvo)) for alvo in (-185, 0, 185)]
    n_dentes = max(8, round(2 * math.pi * Rp / passo))
    for s, nome in ((-1, "Eixo livre (esticador)"), (1, "Eixo de tracao")):
        xs = s * X_ESTEIRA
        y0 = -345 if s == 1 else -316
        cilindro(f"{nome} d20 inox", "EIXOS", "y", xs, z_eixo, 10, y0, 316, 16)
        for ye in y_engr:
            cilindro("Engrenagem da tela d46 (com parafuso de trava)", "EIXOS", "y", xs, z_eixo, D_ENGR / 2, ye - 6, ye + 6, 20, vis="2d")
            cilindro("Cubo da engrenagem", "EIXOS", "y", xs, z_eixo, 16, ye - 10, ye + 10, 20, vis="3d")
            off = math.pi / n_dentes  # dente entre duas hastes
            for k in range(n_dentes):
                th = 2 * math.pi * k / n_dentes + off
                dr = (math.cos(th), math.sin(th)); dt = (-math.sin(th), math.cos(th))

                def P(r, t, yy):
                    return (xs + r * dr[0] + t * dt[0], yy, z_eixo + r * dr[1] + t * dt[1])
                base = [P(15, -3.2, ye - 4), P(15, 3.2, ye - 4), P(Rp + 3.5, 1.4, ye - 4), P(Rp + 3.5, -1.4, ye - 4)]
                topo = [P(15, -3.2, ye + 4), P(15, 3.2, ye + 4), P(Rp + 3.5, 1.4, ye + 4), P(Rp + 3.5, -1.4, ye + 4)]
                prisma8("Dente da engrenagem", "EIXOS", base, topo)
        for sy in (-1, 1):
            caixa("Mancal flangeado UCFL204", "EIXOS", xs - 20, xs + 20, sy * 285, sy * 305, z_eixo - 25, z_eixo + 25)
    # esticador no eixo livre: o mancal corre num rasgo e 2 parafusos M10 puxam o eixo
    for sy in (-1, 1):
        caixa("Placa do esticador (rasgo 40 mm)", "ESTEIRA", -X_ESTEIRA - 55, -X_ESTEIRA + 45, sy * 305, sy * 307,
              z_eixo - 30, z_eixo + 30, chapa=True)
        caixa("Batente do parafuso esticador", "ESTEIRA", -X_ESTEIRA - 75, -X_ESTEIRA - 55, sy * 287, sy * 305,
              z_eixo - 15, z_eixo + 15)
        cilindro("Parafuso esticador M10 x 80 inox", "EIXOS", "x", sy * 295, z_eixo, 5, -X_ESTEIRA - 95, -X_ESTEIRA - 20, 12)
        cilindro("Porca e contraporca M10", "EIXOS", "x", sy * 295, z_eixo, 9, -X_ESTEIRA - 95, -X_ESTEIRA - 85, 6)

    # ---------------- motor ----------------
    # motor de passo + redutor planetario 10:1, eixo em Y, preso numa placa vertical dentro da
    # CAIXA DE APOIO DO MOTOR (chapa inox parafusada na cabeceira de saida do forno).
    # motor NA ALTURA DO EIXO da esteira, ao lado dele (correia horizontal): caixa baixa e compacta.
    # HTD 280-5M com 2 polias de 20 dentes (d primitivo 31,8): distancia entre centros = (280 - 100) / 2 = 90 mm
    xm = X_ESTEIRA - 90          # eixo do motor (X) = 625
    zm = z_eixo                  # eixo do motor (Z) = 227
    Y_PLACA = -351.0             # placa de fixacao do motor (face do redutor)
    # NEMA 17 com redutor planetario 10:1 integrado (StepperOnline 17HS19-1684S-HG10):
    # motor 42,3 x 42,3 x 48, redutor de 41 mm, saida d8. Torque util ~3,5 N.m (a esteira pede ~1,1 com folga)
    RED = 45.0                   # comprimento do redutor (conferir no desenho do fornecedor)
    caixa("Motor de passo NEMA 17 (42 x 42 x 48) 17HS19-1684S", "MOTOR", xm - 21.15, xm + 21.15, Y_PLACA - RED - 48, Y_PLACA - RED, zm - 21.15, zm + 21.15)
    caixa("Redutor planetario 10:1 NEMA 17 (41 mm, HG10)", "MOTOR", xm - 20.5, xm + 20.5, Y_PLACA - RED, Y_PLACA - 1, zm - 20.5, zm + 20.5)
    cilindro("Eixo de saida do redutor d8", "MOTOR", "y", xm, zm, 4, Y_PLACA, -330, 12)
    cilindro("Polia HTD 5M 20 dentes (motor)", "MOTOR", "y", xm, zm, 16, -345, -330, 20)
    cilindro("Polia HTD 5M 20 dentes (eixo)", "MOTOR", "y", X_ESTEIRA, z_eixo, 16, -345, -330, 20)
    caixa("Correia sincronizada HTD 280-5M-15 (ramo de cima)", "MOTOR", xm, X_ESTEIRA, -344, -331, z_eixo + 15.9, z_eixo + 17.5)
    caixa("Correia sincronizada HTD 280-5M-15 (ramo de baixo)", "MOTOR", xm, X_ESTEIRA, -344, -331, z_eixo - 17.5, z_eixo - 15.9)
    # placa do motor: vertical, com 4 rasgos verticais (tensiona a correia deslizando o motor) e aba de base
    PZB = z_eixo - 42            # fundo da caixa do motor (= fundo das protecoes dos mancais)
    caixa("Placa de fixacao do motor (rasgos horizontais p/ tensao)", "PROTECOES", xm - 45, xm + 45, Y_PLACA - 1, Y_PLACA, PZB + 1, z_eixo + 40, chapa=True)
    caixa("Placa de fixacao do motor - aba de base", "PROTECOES", xm - 45, xm + 45, Y_PLACA - 61, Y_PLACA, PZB + 1, PZB + 2, chapa=True)
    caixa("Reforco da placa do motor (mao-francesa)", "PROTECOES", xm - 45, xm - 44, Y_PLACA - 60, Y_PLACA, PZB + 2, PZB + 50, chapa=True)
    caixa("Reforco da placa do motor (mao-francesa)", "PROTECOES", xm + 44, xm + 45, Y_PLACA - 60, Y_PLACA, PZB + 2, PZB + 50, chapa=True)

    # ---------------- caixa de comando (frente) ----------------
    xc = XO - 20
    caixa("Comando - painel frontal", "PROTECOES", -xc, xc, Y_FRENTE, Y_FRENTE + T, H_PE, Z_TOPO, chapa=True, corte=True)
    caixa("Comando - tampa", "PROTECOES", -xc, xc, Y_FRENTE, -YO, Z_TOPO - T, Z_TOPO, chapa=True, corte=True)
    caixa("Comando - fundo", "PROTECOES", -xc, xc, Y_FRENTE, -YO, H_PE, H_PE + T, chapa=True, corte=True)
    for s in (-1, 1):
        caixa("Comando - lateral", "PROTECOES", s * (xc - T), s * xc, Y_FRENTE, -YO, H_PE, Z_TOPO, chapa=True, corte=True)
    yf = Y_FRENTE
    # tela touch 7" (ESP32-S3, 800x480): controla teto, fundo, tempo da esteira, sentido e receitas
    caixa("Moldura da tela (inox, recorte 165x100)", "COMANDO", -215, -5, yf - 2, yf, 325, 450, corte=True)
    caixa("Tela touch 7 pol. ESP32-S3 800x480 (controle e temperatura)", "COMANDO", -200, -20, yf - 7, yf - 2, 335, 440, corte=True)
    cilindro("Botao de emergencia (cogumelo, trava)", "COMANDO", "y", 280, 384, 20, yf - 30, yf, 16, corte=True)
    cilindro("Base do botao de emergencia d22", "COMANDO", "y", 280, 384, 15, yf - 8, yf, 16, corte=True)
    caixa("Chave geral (rotativa 40 A)", "COMANDO", -300, -260, yf - 15, yf, 280, 320, corte=True)
    cilindro("Sinaleiro verde (ligado) d22", "COMANDO", "y", 130, 384, 11, yf - 10, yf, 14, corte=True)
    cilindro("Sinaleiro laranja (aquecendo) d22", "COMANDO", "y", 180, 384, 11, yf - 10, yf, 14, corte=True)
    # canal de bornes atras
    caixa("Canal de bornes - tampa traseira", "CARCACA", -XI - 10, XI + 10, Y_TRAS - T, Y_TRAS, 140, 430, chapa=True, corte=True)
    caixa("Canal de bornes - tampa cima", "CARCACA", -XI - 10, XI + 10, YO, Y_TRAS, 429, 430, chapa=True, corte=True)
    caixa("Canal de bornes - tampa baixo", "CARCACA", -XI - 10, XI + 10, YO, Y_TRAS, 140, 141, chapa=True, corte=True)
    for sx in (-1, 1):
        caixa("Canal de bornes - lateral", "CARCACA", sx * (XI + 9), sx * (XI + 10), YO, Y_TRAS - T, 141, 429, chapa=True, corte=True)
        aba("Canal de bornes - lateral: tras", "CARCACA", sx * (XI + 9), sx * (XI + 9 - A_ABA), Y_TRAS - 2 * T, Y_TRAS - T, 141 + A_ABA, 429 - A_ABA)
    aba("Canal de bornes - tampa cima: tras", "CARCACA", -XI - 9, XI + 9, Y_TRAS - 2 * T, Y_TRAS - T, 429 - A_ABA, 429)
    aba("Canal de bornes - tampa baixo: tras", "CARCACA", -XI - 9, XI + 9, Y_TRAS - 2 * T, Y_TRAS - T, 141, 141 + A_ABA)

    # ---------------- bandejas de migalhas ----------------
    for s, lado in ((-1, "entrada"), (1, "saida")):
        x0, x1 = s * (XO + 10), s * (X_ESTEIRA - 30)
        caixa(f"Bandeja de migalhas {lado}", "BANDEJAS", x0, x1, -255, 255, 170, 185)

    # ---------------- placas de abertura regulavel ----------------
    for s, lado in ((-1, "entrada"), (1, "saida")):
        caixa(f"Placa de abertura regulavel {lado}", "PORTAS", s * (XO + 2), s * (XO + 3), -290, 290, 300, 420, chapa=True)
        for y in (-240, 240):
            cilindro("Manipulo", "PORTAS", "x", y, 400, 10, s * (XO + 3), s * (XO + 23), 12)

    # ---------------- coifas defletoras (seguram o ar quente nas aberturas) ----------------
    # chapa inclinada sobre cada abertura: desvia o ar quente que sai pela boca para cima,
    # para baixo da tampa ventilada, em vez de jogar no operador.
    for s, lado in ((-1, "entrada"), (1, "saida")):
        caixa(f"Coifa defletora {lado} - teto", "PORTAS", s * XO, s * (XO + 110), -300, 300, 440, 441, chapa=True, corte=True)
        caixa(f"Coifa defletora {lado} - aba frontal", "PORTAS", s * (XO + 109), s * (XO + 110), -300, 300, 425, 441, chapa=True, corte=True)
        for y0 in (-301, 300):
            caixa(f"Coifa defletora {lado} - lateral", "PORTAS", s * XO, s * (XO + 110), y0, y0 + 1, 425, 441, chapa=True, corte=True)

    # ---------------- ventilacao da caixa de comando ----------------
    cilindro("Ventilador 120 mm 220 V (comando)", "COMANDO", "x", -400, 300, 58, -XO + 20 - 25, -XO + 20, 20, corte=True)
    caixa("Grelha de protecao do ventilador", "COMANDO", -XO + 20 - 27, -XO + 20 - 25, -460, -340, 240, 360, corte=True)
    caixa("Grelha de saida de ar (comando)", "COMANDO", XO - 20, XO - 18, -450, -350, 380, 440, corte=True)

    # ---------------- CAIXA DE APOIO DO MOTOR (inox 1 mm, parafusada) ----------------
    # Fundo + 4 lados + tampa removivel. O lado interno e uma flange parafusada na cabeceira de
    # saida do forno (x = XO); o fundo recebe a placa do motor; o lado de tras tem furo para o
    # eixo de tracao passar. Tambem e a protecao da correia (NR-12).
    CX0, CX1 = XO + 1, X_ESTEIRA + 50          # 402 .. 765
    CY0, CY1 = Y_FRENTE, -321.0                # alinhada com a frente da caixa de comando
    CZ0, CZ1 = z_eixo - 42, z_eixo + 43        # 185 .. 270 (mesma altura das protecoes dos mancais)
    caixa("Caixa do motor - fundo (apoio)", "PROTECOES", CX0, CX1, CY0, CY1, CZ0, CZ0 + T, chapa=True)
    caixa("Caixa do motor - lado 1: flange na cabeceira do forno", "PROTECOES", CX0, CX0 + T, CY0, CY1, CZ0, CZ1, chapa=True)
    caixa("Caixa do motor - lado 2: ponta", "PROTECOES", CX1 - T, CX1, CY0, CY1, CZ0, CZ1, chapa=True, corte=True)
    caixa("Caixa do motor - lado 3: frente (com veneziana)", "PROTECOES", CX0, CX1, CY0, CY0 + T, CZ0, CZ1, chapa=True, corte=True)
    caixa("Caixa do motor - lado 4: tras (furo do eixo d30)", "PROTECOES", CX0, CX1, CY1 - T, CY1, CZ0, CZ1, chapa=True, corte=True)
    for z in range(int(CZ0) + 30, int(CZ1) - 25, 16):     # veneziana da frente (ar do motor)
        caixa("Veneziana da caixa do motor (aleta estampada)", "PROTECOES", CX0 + 90, CX1 - 60, CY0 - 3, CY0, z, z + 6, corte=True, vis="3d")
    aba("Caixa do motor - fundo: frente", "PROTECOES", CX0 + T + 16, CX1 - T - 16, CY0 + T, CY0 + 2 * T, CZ0 + T, CZ0 + T + A_ABA)
    aba("Caixa do motor - fundo: ponta", "PROTECOES", CX1 - 2 * T, CX1 - T, CY0 + T + 16, CY1 - T - 16, CZ0 + T, CZ0 + T + A_ABA)
    caixa("Caixa do motor - tampa removivel", "PROTECOES", CX0, CX1, CY0, CY1, CZ1 - T, CZ1, chapa=True, corte=True)
    # cantoneiras internas (abas dobradas) que unem os lados com porca rebite M5
    for (xa, ya) in ((CX0 + T, CY0 + T), (CX1 - T - 15, CY0 + T), (CX0 + T, CY1 - T - 15), (CX1 - T - 15, CY1 - T - 15)):
        caixa("Cantoneira interna 15x15 (porca rebite M5)", "PROTECOES", xa, xa + 15, ya, ya + 15, CZ0 + T, CZ1 - T, chapa=True, corte=True)
    # mao-francesa sob a caixa: triangulo de reforco, aba presa no lado do comando (com bucha)
    caixa("Mao-francesa da caixa do motor", "PROTECOES", CX0, CX0 + 100, (CY0 + CY1) / 2 - 1, (CY0 + CY1) / 2, CZ0 - 60, CZ0,
          chapa=True)
    caixa("Mao-francesa - aba no lado do comando", "PROTECOES", CX0, CX0 + T, (CY0 + CY1) / 2 - 20, (CY0 + CY1) / 2 + 20, CZ0 - 60, CZ0,
          chapa=True)

    # ---------------- entrada de forca ----------------
    # sai pela traseira, longe do motor e das bocas quentes
    cilindro("Prensa-cabo PG21", "COMANDO", "y", -300, 120, 14, YO - 5, YO + 20, 16, corte=True)
    # o cabo PP 3 x 6 mm2 (2F+T) entra pelo prensa-cabo; nao e desenhado (fica na lista de compras)

    # ---------------- pes ----------------
    for x in (-XO + 40, XO - 40):
        for y in (Y_FRENTE + 40, YO - 30):
            cilindro("Pe regulavel", "PES", "z", x, y, 20, 0, H_PE, 16)

    montar_fixacao(z_eixo, CX0, CX1, CY0, CY1, CZ0, CZ1, xm, zm, Y_PLACA, xc)


def montar_fixacao(z_eixo, CX0, CX1, CY0, CY1, CZ0, CZ1, xm, zm, Y_PLACA, xc):
    """Bracos de suporte dos eixos + TODOS os parafusos (inox A2, M5 nas chapas, M6 nas cargas)."""
    # ---------- bracos de suporte dos eixos (os mancais nao podem ficar no ar) ----------
    # chapa inox 2 mm em L: aba parafusada na cabeceira, braco levando o mancal ate x = +-715
    for s, lado in ((-1, "entrada (eixo livre)"), (1, "saida (tracao)")):
        for sy in (-1, 1):
            y0 = sy * (307 if s == -1 else 305)
            xa, xb = s * (XO + T), s * (X_ESTEIRA + (80 if s == -1 else 50))
            caixa(f"Braco de suporte do eixo {lado} (inox 2 mm, furo do mancal)", "ESTEIRA",
                  xa, xb, y0, y0 + sy * 2, z_eixo - 35, z_eixo + 35, chapa=True)
            caixa(f"Braco de suporte do eixo - aba na cabeceira", "ESTEIRA",
                  s * XO, s * (XO + T), sy * 285, sy * 309, z_eixo - 35, z_eixo + 35, chapa=True)
            yb = y0 + sy * 2                     # face externa do braco
            for z in (z_eixo - 22, z_eixo + 22):
                parafuso(P_M6, "Aba do braco de suporte na cabeceira", "x", sy * 297, z, s * (XO + T), s, "M6")
            # mancal UCFL204: 2 parafusos M10 (furo do mancal e 12 mm)
            for z in (z_eixo - 26, z_eixo + 26):
                parafuso("Parafuso M10x35 DIN 933 inox A2 + 2 arruelas + porca autotravante M10",
                         "Mancal UCFL204 no braco", "y", s * X_ESTEIRA, z, yb, sy, "M10")
            if s == -1:
                for x in (-X_ESTEIRA - 45, -X_ESTEIRA + 35):
                    for z in (z_eixo - 22, z_eixo + 22):
                        parafuso(P_M6_PORCA, "Placa do esticador no braco", "y", x, z, yb, sy, "M6h")
                fixador(P_M6_PORCA, "Batente do parafuso esticador no braco", 2)

    # ---------- caixas de protecao dos bracos / mancais (NR-12: nada girando exposto) ----------
    # Uma por braco (4). Inox 1 mm: fundo, parede interna (furo do eixo d30), parede externa,
    # ponta (com veneziana) e tampa removivel com parafusos recartilhados (acesso ao esticador
    # sem ferramenta). Abas internas presas na cabeceira com porca rebite M5.
    PZ0, PZ1 = z_eixo - 42, z_eixo + 43            # 185 .. 270
    for s, lado in ((-1, "entrada"), (1, "saida")):
        for sy, face in ((-1, "frente"), (1, "tras")):
            x0 = s * (XO + T)
            x1 = s * (X_ESTEIRA + (105 if s == -1 else 70))
            yi, ye = sy * 280, sy * 320
            nm = f"Protecao do mancal {lado} {face}"
            caixa(f"{nm} - fundo", "PROTECOES", x0, x1, yi, ye, PZ0, PZ0 + T, chapa=True, corte=True)
            caixa(f"{nm} - tampa removivel", "PROTECOES", x0, x1, yi, ye, PZ1 - T, PZ1, chapa=True, corte=True)
            caixa(f"{nm} - parede interna (furo do eixo d30)", "PROTECOES", x0, x1, yi, yi + sy * T, PZ0, PZ1, chapa=True, corte=True)
            comum = (s == 1 and sy == -1)    # do lado do motor a parede externa e o lado 4 da caixa do motor
            if not comum:
                caixa(f"{nm} - parede externa", "PROTECOES", x0, x1, ye - sy * T, ye, PZ0, PZ1, chapa=True, corte=True)
            caixa(f"{nm} - ponta (veneziana)", "PROTECOES", x1 - s * T, x1, yi, ye, PZ0, PZ1, chapa=True, corte=True)
            for z in (PZ0 + 25, PZ0 + 40, PZ0 + 55):   # veneziana na ponta (ventila o mancal)
                caixa("Veneziana da protecao do mancal", "PROTECOES", x1, x1 + s * 2.5, sy * 290, sy * 310, z, z + 5, corte=True, vis="3d")
            # cantoneiras internas 15x15 nos cantos da ponta (no eixo livre so do lado de fora:
            # do lado de dentro passa o parafuso esticador)
            cantos = [ye] if s == -1 else [yi, ye]
            for yc in cantos:
                sgy = -sy if yc == ye else sy                # para dentro da caixa
                caixa("Cantoneira interna 15x15 da protecao (porca rebite M5)", "PROTECOES",
                      x1 - s * T, x1 - s * (T + 15), yc + sgy * T, yc + sgy * (T + 15), PZ0 + T, PZ1 - T, chapa=True, corte=True)
            # aba de apoio da tampa na cabeceira e aba da ponta (eixo livre) para a tampa
            aba(f"{nm}: apoio da tampa na cabeceira", "PROTECOES", x0, x0 + s * A_ABA, yi + sy * T, ye - sy * T, PZ1 - 2 * T, PZ1 - T)
            aba(f"{nm}: ponta, em cima (apoio da tampa)", "PROTECOES", x1 - s * T, x1 - s * (T + A_ABA), yi + sy * T, ye - sy * (T + 15), PZ1 - 2 * T, PZ1 - T)
            # abas do fundo (sobem por dentro das paredes)
            aba(f"{nm}: fundo, junto da parede interna", "PROTECOES", x0, x1 - s * (T + 16), yi + sy * T, yi + sy * 2 * T, PZ0 + T, PZ0 + T + A_ABA)
            if not comum:
                aba(f"{nm}: fundo, junto da parede externa", "PROTECOES", x0, x1 - s * (T + 16), ye - sy * 2 * T, ye - sy * T, PZ0 + T, PZ0 + T + A_ABA)
                aba(f"{nm}: parede externa na cabeceira", "PROTECOES", x0, x0 + s * T, ye - sy * (T + A_ABA), ye - sy * T, PZ0 + T, PZ1 - T)
            aba(f"{nm}: parede interna na cabeceira", "PROTECOES", x0, x0 + s * T, yi + sy * T, yi + sy * (T + A_ABA), PZ0 + T, PZ1 - T)
            # tampa: 4 recartilhados (2 na aba de apoio da cabeceira, 2 na ponta)
            for x in (x0 + s * 8, x1 - s * (T + 7.5)):
                for y in (yi + sy * (T + 7.5), ye - sy * (T + 7.5)):
                    parafuso("Parafuso recartilhado M5x12 inox (aperto a mao) + porca rebite M5",
                             "Tampa das protecoes dos mancais", "z", x, y, PZ1, 1, "M5r", corte=True)
            # parede externa e ponta nas cantoneiras
            if not comum:
                for z in (PZ0 + 20, PZ1 - 20):
                    parafuso(P_M5, "Protecoes dos mancais: parede externa na cantoneira", "y", x1 - s * (T + 7.5), z, ye, sy, corte=True)
            for yc in cantos:
                for z in (PZ0 + 20, PZ1 - 20):
                    yy = yc + (-sy if yc == ye else sy) * (T + 7.5)
                    parafuso(P_M5, "Protecoes dos mancais: ponta na cantoneira", "x", yy, z, x1, s, corte=True)
            fixador(P_M5, "Protecoes dos mancais: abas das paredes e apoio da tampa na cabeceira", 4 if not comum else 3)
            fixador(P_M5_ESC, "Protecoes dos mancais: fundo nas paredes (escareado)", 4 if not comum else 2)

    # ---------- carcaca: tampo e fundo (abas dobradas para baixo/cima, porca rebite) ----------
    for z, sz, peca in ((Z_TOPO, 1, "Tampo da carcaca"), (H_PE, -1, "Fundo da carcaca")):
        for sy in (-1, 1):
            for x in (-340, -204, -68, 68, 204, 340):
                parafuso(P_M5, peca, "z", x, sy * (YO - 10), z, sz, corte=True)
        for sx in (-1, 1):
            for y in (-240, -80, 80, 240):
                parafuso(P_M5, peca, "z", sx * (XO - 10), y, z, sz, corte=True)
    # abas dobradas: laterais (cima, baixo, bordas verticais) e cabeceiras (cima, baixo)
    abas_gabinete("Carcaca", "CARCACA", -XO, XO, -YO, YO, H_PE, Z_TOPO)
    abas_gabinete("Camara interna", "CAMARA", -XI - T, XI + T, -YI - T, YI + T, Z_PISO - T, Z_TETO + T)
    # cabeceiras nas abas verticais das laterais (cantos)
    for s in (-1, 1):
        for sy in (-1, 1):
            for z in (150, 300, 380, 450):   # pula a faixa 185-270 (fica a protecao do mancal)
                parafuso(P_M5, "Cabeceiras nas abas das laterais (cantos)", "x", sy * (YO - T - 7.5), z, s * XO, s, corte=True)
        # abas dos tuneis: na ponta de fora (atras da cabeceira) e na de dentro (atras da camara)
        for xf, nm_ in ((s * (XO - 2 * T), "carcaca"), (s * (XI + T), "camara")):
            xg = xf + s * T
            aba(f"Tunel: aba na {nm_}, em cima", "CAMARA", xf, xg, -Y_ABERT - A_ABA, Y_ABERT + A_ABA, Z_ABERT_SUP + T, Z_ABERT_SUP + T + A_ABA)
            aba(f"Tunel: aba na {nm_}, embaixo", "CAMARA", xf, xg, -Y_ABERT - A_ABA, Y_ABERT + A_ABA, Z_ABERT_INF - T - A_ABA, Z_ABERT_INF - T)
            for sy in (-1, 1):
                aba(f"Tunel: aba na {nm_}, lado", "CAMARA", xf, xg, sy * (Y_ABERT + T), sy * (Y_ABERT + T + A_ABA), Z_ABERT_INF, Z_ABERT_SUP)
        # tunel <-> carcaca (furo oblongo: a camara dilata e escorrega)
        for y in (-200, 0, 200):
            parafuso(P_M5_OBL, "Tunel na carcaca (boca)", "x", y, Z_ABERT_INF - 12, s * XO, s, corte=True)
        for sy in (-1, 1):
            parafuso(P_M5_OBL, "Tunel na carcaca (boca)", "x", sy * (Y_ABERT + 12), 277, s * XO, s, corte=True)
        fixador(P_M5_ESC, "Tunel na carcaca, linha de cima (escareado, atras da placa de abertura)", 3)
        # tunel <-> camara interna (por dentro da camara)
        for y in (-200, 0, 200):
            for z in (Z_ABERT_INF - 12, Z_ABERT_SUP + 12):
                parafuso(P_M5_OBL, "Tunel na camara interna", "x", y, z, s * XI, -s)
        for sy in (-1, 1):
            parafuso(P_M5_OBL, "Tunel na camara interna", "x", sy * (Y_ABERT + 12), 277, s * XI, -s)
    fixador(P_M5_OBL, "Camara interna: suportes no fundo (camara flutua sobre furo oblongo)", 8)
    fixador(P_M5, "Camara interna: paredes entre si (abas)", 32)

    # ---------- tampa ventilada (escudo termico): M6 passa pelo espacador ----------
    for sx in (-1, 1):
        for sy in (-1, 1):
            parafuso("Parafuso M6x40 ISO 7380 inox A2 + porca rebite M6 (passa no espacador)",
                     "Tampa ventilada sobre o tampo", "z", sx * 300, sy * 250, Z_TOPO + 30, 1, "M6", corte=True)

    # ---------- coifas defletoras: aba parafusada na cabeceira ----------
    for s in (-1, 1):
        caixa("Coifa defletora - aba de fixacao", "PORTAS", s * XO, s * (XO + T), -300, 300, 441, 456, chapa=True, corte=True)
        for y in (-225, -75, 75, 225):
            parafuso(P_M5, "Coifa defletora na cabeceira", "x", y, 448.5, s * (XO + T), s, corte=True)
    fixador("Porca rebite M6 inox (rosca do manipulo da placa de abertura)", "Placas de abertura regulavel", 4)

    # ---------- trilhos da tela ----------
    for sy in (-1, 1):
        for x in (-(XO + 60), -(XI - 40), XI - 40, XO + 60):
            parafuso(P_M5_PORCA, "Trilhos laterais nos suportes", "y", x, 205, sy * 266.5, sy)
    fixador("Porca autotravante M6 inox + arruela (ponta roscada da barra de apoio d6)", "Barras de apoio da tela", 10)
    fixador(P_M5, "Travessas das barras de apoio nos trilhos", 8)
    fixador("Parafuso sem cabeca M6x8 DIN 916 inox (trava da engrenagem no eixo)", "Engrenagens da tela", 6)

    # ---------- caixa de comando ----------
    yf = Y_FRENTE
    for z in (H_PE + 10, Z_TOPO - 10):
        for x in (-340, -204, -68, 68, 204, 340):
            parafuso(P_M5, "Painel frontal do comando", "y", x, z, yf, -1, corte=True)
    for sx in (-1, 1):
        for z in (200, 290, 380):
            parafuso(P_M5, "Painel frontal do comando", "y", sx * (xc - 10), z, yf, -1, corte=True)
    # abas da caixa de comando: laterais (frente, cima, baixo, tras) e tampa/fundo (dobra na frente)
    for sx in (-1, 1):
        xa, xb = sx * (xc - T), sx * (xc - T - A_ABA)
        aba("Comando - lateral: frente (recebe o painel)", "PROTECOES", xa, xb, yf + T, yf + 2 * T, H_PE + 2 * T, Z_TOPO - 2 * T)
        aba("Comando - lateral: em cima (recebe a tampa)", "PROTECOES", xa, xb, yf + 2 * T, -YO - 2 * T, Z_TOPO - 2 * T, Z_TOPO - T)
        aba("Comando - lateral: embaixo (recebe o fundo)", "PROTECOES", xa, xb, yf + 2 * T, -YO - 2 * T, H_PE + T, H_PE + 2 * T)
        aba("Comando - lateral: tras (presa na carcaca)", "PROTECOES", xa, xb, -YO - T, -YO, H_PE + 2 * T, Z_TOPO - 2 * T)
    aba("Comando - tampa: dobra da frente", "PROTECOES", -(xc - T - A_ABA), xc - T - A_ABA, yf + T, yf + 2 * T, Z_TOPO - T - A_ABA, Z_TOPO - T)
    aba("Comando - fundo: dobra da frente", "PROTECOES", -(xc - T - A_ABA), xc - T - A_ABA, yf + T, yf + 2 * T, H_PE + T, H_PE + T + A_ABA)
    for z, sz, peca in ((Z_TOPO, 1, "Tampa do comando nas abas das laterais"), (H_PE, -1, "Fundo do comando nas abas das laterais")):
        for sx in (-1, 1):
            for y in (-440, -396, -352):
                parafuso(P_M5, peca, "z", sx * (xc - T - 7.5), y, z, sz, corte=True)
    fixador(P_M5, "Laterais do comando na carcaca (aba de tras)", 6)
    fixador(P_M5, "Trilho DIN 35 mm (2 trilhos)", 4)
    fixador(P_M5, "Dissipador dos SSR na chapa de fundo", 4)
    fixador(P_M6_PORCA, "Aterramento (carcaca e porta) com arruela dentada e terminal olhal", 2)
    fixador("Porca M8 inox (rosca do termopar tipo K)", "Termopares teto e fundo", 2)

    # ---------- canal de bornes atras ----------
    for z in (148, 422):
        for x in (-300, -150, 0, 150, 300):
            parafuso(P_M5, "Tampa do canal de bornes", "y", x, z, Y_TRAS, 1, corte=True)
    fixador(P_M5, "Canal de bornes: tampas de cima/baixo e laterais na carcaca (abas)", 12)
    for sx in (-1, 1):
        for z in (220, 350):
            parafuso(P_M5, "Tampa do canal de bornes", "y", sx * (XI + 9 - 7.5), z, Y_TRAS, 1, corte=True)

    # ---------- caixa de apoio do motor ----------
    # flange (lado 1) presa no lado do comando com bucha espacadora de 20 mm
    for y in (-435, -391, -347):
        for z in (CZ0 + 20, CZ1 - 20):
            parafuso("Parafuso M6x30 DIN 933 inox A2 + arruela + porca rebite M6",
                     "Flange da caixa do motor no comando (com bucha)", "x", y, z, CX0 + T, 1, "M6h")
            cilindro("Bucha espacadora inox d10 x 20", "PROTECOES", "x", y, z, 5, xc, CX0, 10)
    fixador(P_M5_ESC, "Caixa do motor: lado 1 nas cantoneiras (escareado)", 4)
    for x in (CX0 + T + 7.5, CX1 - T - 7.5):
        for z in (CZ0 + 30, CZ1 - 30):
            parafuso(P_M5, "Caixa do motor: lado 3 (frente) nas cantoneiras", "y", x, z, CY0, -1, corte=True)
    # o lado 4 (tras) e tambem a parede da protecao do mancal de tracao: parafuso escareado
    fixador(P_M5_ESC, "Caixa do motor: lado 4 (tras, comum com a protecao do mancal) nas cantoneiras", 4)
    for y in (CY0 + T + 7.5, CY1 - T - 7.5):
        for z in (CZ0 + 30, CZ1 - 30):
            parafuso(P_M5, "Caixa do motor: lado 2 (ponta) nas cantoneiras", "x", y, z, CX1, 1, corte=True)
    for x in (500, 700):
        parafuso(P_M5, "Caixa do motor: fundo nos lados (abas)", "y", x, CZ0 + 8, CY0, -1, corte=True)
    fixador(P_M5_ESC, "Caixa do motor: fundo no lado 4 (escareado)", 2)
    for y in (-420, -360):
        parafuso(P_M5, "Caixa do motor: fundo nos lados (abas)", "x", y, CZ0 + 8, CX1, 1, corte=True)
    fixador(P_M5_ESC, "Caixa do motor: fundo no lado 1 (escareado)", 2)
    for x in (CX0 + T + 7.5, CX1 - T - 7.5):
        for y in (CY0 + T + 7.5, CY1 - T - 7.5):
            parafuso("Parafuso recartilhado M5x12 inox (aperto a mao) + porca rebite M5",
                     "Tampa removivel da caixa do motor", "z", x, y, CZ1, 1, "M5r", corte=True)
    # mao-francesa
    for z in (CZ0 - 45, CZ0 - 15):
        parafuso("Parafuso M6x30 DIN 933 inox A2 + arruela + porca rebite M6",
                 "Mao-francesa no lado do comando (com bucha)", "x", (CY0 + CY1) / 2, z, CX0 + T, 1, "M6h")
        cilindro("Bucha espacadora inox d10 x 20", "PROTECOES", "x", (CY0 + CY1) / 2, z, 5, xc, CX0, 10)
    fixador(P_M6_PORCA, "Mao-francesa no fundo da caixa do motor", 2)
    # motor: redutor na placa (NEMA 17: furacao de 31 mm, rosca M4 no redutor)
    for dx in (-15.5, 15.5):
        for dz in (-15.5, 15.5):
            parafuso("Parafuso M4x10 DIN 912 inox A2 + arruela de pressao (rosca do redutor NEMA 17; conferir furacao)",
                     "Redutor planetario na placa do motor", "y", xm + dx, zm + dz, Y_PLACA, 1, "M4c")
    # placa do motor no fundo da caixa (rasgos: tensiona a correia)
    for dx in (-35, 35):
        for y in (Y_PLACA - 15, Y_PLACA - 50):
            parafuso(P_M6_PORCA, "Placa do motor no fundo da caixa (rasgos de tensao)", "z", xm + dx, y, CZ0 + 2, 1, "M6h")
    fixador("Parafuso M5x8 sem cabeca DIN 916 inox (trava da polia)", "Polias HTD", 4)
    fixador(P_M5_PORCA, "Reforcos (maos-francesas) da placa do motor", 4)

    # ---------- pes ----------
    fixador(P_M6_PORCA, "Pes regulaveis (flange de 4 furos) no fundo", 16)

    # ---------- itens que vem com o componente (furo nao aceita M5/M6) ----------
    fixador("M4x10 inox + porca (furo do SSR-40DA e de 4,5 mm)", "SSR no dissipador", 4)
    fixador("M4x35 inox + porca (furo do ventilador 120 mm e de 4,3 mm)", "Ventilador do comando", 4)
    fixador("M3x8 inox + espacador M3x10 (furos da placa da tela 7 pol.)", "Tela touch na moldura", 4)
    fixador("Porca do terminal da resistencia (vem com a resistencia)", "Resistencias: passagem na parede", 32)


# =====================================================================
# Geometria: poliedros
# =====================================================================
def poliedro(p):
    """Retorna (vertices Nx3, faces lista de listas) com faces orientadas para fora."""
    if p["tipo"] == "poli":
        V = np.array(p["V"], float)
        F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    elif p["tipo"] == "caixa":
        x0, x1, y0, y1, z0, z1 = p["ext"]
        V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                      [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
        F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    else:
        n = p["lados"]; r = p["r"]; a0, a1 = p["a"]; c1, c2 = p["c"]
        V = []
        for a in (a0, a1):
            for k in range(n):
                t = 2 * math.pi * k / n
                u, v = c1 + r * math.cos(t), c2 + r * math.sin(t)
                if p["eixo"] == "x":
                    V.append([a, u, v])
                elif p["eixo"] == "y":
                    V.append([u, a, v])
                else:
                    V.append([u, v, a])
        V = np.array(V, float)
        F = [list(range(n))[::-1], list(range(n, 2 * n))]
        for k in range(n):
            k2 = (k + 1) % n
            F.append([k, k2, n + k2, n + k])
    # orientar para fora (solidos convexos)
    c = V.mean(axis=0)
    F2 = []
    for f in F:
        pts = V[f]
        nrm = np.zeros(3)
        for i in range(len(f)):
            a, b = pts[i], pts[(i + 1) % len(f)]
            nrm += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
        if np.dot(nrm, pts.mean(axis=0) - c) < 0:
            f = f[::-1]
        F2.append(f)
    return V, F2


def normal(pts):
    nrm = np.zeros(3)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nrm += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
    l = np.linalg.norm(nrm)
    return nrm / l if l > 0 else nrm


# =====================================================================
# STEP AP214 (B-rep com faces planas, um solido por peca, com cor)
# =====================================================================
def gerar_step(caminho):
    linhas = []
    cont = [0]

    def ent(s):
        cont[0] += 1
        linhas.append(f"#{cont[0]}={s};")
        return f"#{cont[0]}"

    def f(v):
        return f"{v:.6f}"

    def ponto(p):
        return ent(f"CARTESIAN_POINT('',({f(p[0])},{f(p[1])},{f(p[2])}))")

    def direcao(d):
        return ent(f"DIRECTION('',({f(d[0])},{f(d[1])},{f(d[2])}))")

    app = ent("APPLICATION_CONTEXT('automotive design')")
    ent(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    pctx = ent(f"PRODUCT_CONTEXT('',{app},'mechanical')")
    prod = ent(f"PRODUCT('FORNO_ESTEIRA_V1','Forno de esteira v1 - esteira 500 mm','',({pctx}))")
    ent(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({prod}))")
    pdc = ent(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
    pdf_ = ent(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pd = ent(f"PRODUCT_DEFINITION('design','',{pdf_},{pdc})")
    pds = ent(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
    u_len = ent("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    u_ang = ent("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    u_sol = ent("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = ent(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-03),{u_len},'distance_accuracy_value','')")
    ctx = ent(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
              f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({u_len},{u_ang},{u_sol})) REPRESENTATION_CONTEXT('','') )")
    origem = ent(f"AXIS2_PLACEMENT_3D('',{ponto((0, 0, 0))},{direcao((0, 0, 1))},{direcao((1, 0, 0))})")

    estilos = {}
    for cam, (_, rgb, _) in CAMADAS.items():
        col = ent(f"COLOUR_RGB('{cam}',{f(rgb[0])},{f(rgb[1])},{f(rgb[2])})")
        fasc = ent(f"FILL_AREA_STYLE_COLOUR('',{col})")
        fas = ent(f"FILL_AREA_STYLE('',({fasc}))")
        ssfa = ent(f"SURFACE_STYLE_FILL_AREA({fas})")
        sss = ent(f"SURFACE_SIDE_STYLE('',({ssfa}))")
        ssu = ent(f"SURFACE_STYLE_USAGE(.BOTH.,{sss})")
        estilos[cam] = ent(f"PRESENTATION_STYLE_ASSIGNMENT(({ssu}))")

    solidos, styled = [], []
    for idx, p in enumerate(PECAS):
        if p["vis"] == "2d":
            continue
        V, F = poliedro(p)
        vp = [ent(f"VERTEX_POINT('',{ponto(v)})") for v in V]
        arestas = {}

        def aresta(i, j):
            k = (min(i, j), max(i, j))
            if k not in arestas:
                a, b = V[k[0]], V[k[1]]
                d = b - a
                L = float(np.linalg.norm(d))
                vec = ent(f"VECTOR('',{direcao(d / L)},{f(L)})")
                ln = ent(f"LINE('',{ponto(a)},{vec})")
                arestas[k] = ent(f"EDGE_CURVE('',{vp[k[0]]},{vp[k[1]]},{ln},.T.)")
            return arestas[k], (i < j)

        faces = []
        for fc in F:
            oes = []
            for n_ in range(len(fc)):
                i, j = fc[n_], fc[(n_ + 1) % len(fc)]
                e, mesmo = aresta(i, j)
                oes.append(ent(f"ORIENTED_EDGE('',*,*,{e},{'.T.' if mesmo else '.F.'})"))
            loop = ent(f"EDGE_LOOP('',({','.join(oes)}))")
            bnd = ent(f"FACE_OUTER_BOUND('',{loop},.T.)")
            pts = V[fc]
            nrm = normal(pts)
            ref = pts[1] - pts[0]
            ref = ref - np.dot(ref, nrm) * nrm
            ref = ref / np.linalg.norm(ref)
            ax = ent(f"AXIS2_PLACEMENT_3D('',{ponto(pts[0])},{direcao(nrm)},{direcao(ref)})")
            pl = ent(f"PLANE('',{ax})")
            faces.append(ent(f"ADVANCED_FACE('',({bnd}),{pl},.T.)"))
        shell = ent(f"CLOSED_SHELL('',({','.join(faces)}))")
        nome = p["nome"].replace("'", "")[:60]
        sol = ent(f"MANIFOLD_SOLID_BREP('{idx + 1:03d} {nome}',{shell})")
        solidos.append(sol)
        styled.append(ent(f"STYLED_ITEM('',({estilos[p['camada']]}),{sol})"))

    rep = ent(f"ADVANCED_BREP_SHAPE_REPRESENTATION('forno_v1',({origem},{','.join(solidos)}),{ctx})")
    ent(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
    ent(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{ctx})")

    agora = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    cab = ("ISO-10303-21;\nHEADER;\n"
           "FILE_DESCRIPTION(('Forno de esteira v1 - esteira 500 mm, camara 500x700, inox 1 mm'),'2;1');\n"
           f"FILE_NAME('forno_v1.step','{agora}',(''),(''),'gerar_forno.py','gerar_forno.py','');\n"
           "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
    with open(caminho, "w", encoding="ascii", errors="replace") as fh:
        fh.write(cab + "\n".join(linhas) + "\nENDSEC;\nEND-ISO-10303-21;\n")


# =====================================================================
# STL e DXF 3D
# =====================================================================
def gerar_stl(caminho, filtro):
    tris = []
    for p in PECAS:
        if p["vis"] == "2d" or not filtro(p):
            continue
        V, F = poliedro(p)
        for fc in F:
            for k in range(1, len(fc) - 1):
                tri = V[[fc[0], fc[k], fc[k + 1]]]
                tris.append((normal(tri), tri))
    with open(caminho, "wb") as fh:
        fh.write(b"Forno de esteira v1 (mm)".ljust(80, b" "))
        fh.write(struct.pack("<I", len(tris)))
        for n, t in tris:
            fh.write(struct.pack("<12fH", *n, *t[0], *t[1], *t[2], 0))
    return len(tris)


def gerar_dxf3d(caminho):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    for cam, (aci, rgb, desc) in CAMADAS.items():
        lay = doc.layers.add(cam, color=aci)
        lay.rgb = tuple(int(c * 255) for c in rgb)
        lay.description = desc
    msp = doc.modelspace()
    for p in PECAS:
        if p["vis"] == "2d":
            continue
        V, F = poliedro(p)
        mb = MeshBuilder()
        mb.add_mesh(vertices=[tuple(v) for v in V], faces=F)
        mb.render_polyface(msp, dxfattribs={"layer": p["camada"]})
    doc.set_modelspace_vport(height=2500, center=(0, 0))
    doc.saveas(caminho)


# =====================================================================
# DESENHO 2D (vistas, cortes, cotas) -> DXF + SVG + PNG
# =====================================================================
class Desenho:
    def __init__(self):
        self.linhas = []    # (p1, p2, camada)
        self.rets = []      # (x0,y0,x1,y1, camada, preench)
        self.circs = []     # (cx,cy,r,camada,preench)
        self.textos = []    # (x,y,txt,altura,camada, alinh)
        self.cotas = []     # (p1,p2,base,angulo,texto)

    def ret(self, x0, y0, x1, y1, cam, preench=None):
        self.rets.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), cam, preench))

    def linha(self, p1, p2, cam):
        self.linhas.append((p1, p2, cam))

    def circ(self, cx, cy, r, cam, preench=None):
        self.circs.append((cx, cy, r, cam, preench))

    def texto(self, x, y, t, h, cam="TEXTO", alinh="L"):
        self.textos.append((x, y, t, h, cam, alinh))

    def cota(self, p1, p2, base, ang, txt=None):
        self.cotas.append((p1, p2, base, ang, txt))


EIXO_IDX = {"x": 0, "y": 1, "z": 2}


def projetar_vista(d, ox, oy, u_eixo, u_sinal, v_eixo, v_sinal, prof_eixo, filtro, corte=None):
    """Projeta pecas numa vista. corte=(valor) faz um corte no plano prof_eixo=valor."""
    ui, vi, pi = EIXO_IDX[u_eixo], EIXO_IDX[v_eixo], EIXO_IDX[prof_eixo]
    for p in PECAS:
        if p["vis"] == "3d" or not filtro(p):
            continue
        if p["tipo"] == "caixa":
            e = p["ext"]
            lo = [e[0], e[2], e[4]]; hi = [e[1], e[3], e[5]]
            if corte is not None and not (lo[pi] - 1e-6 <= corte <= hi[pi] + 1e-6):
                continue
            us = sorted((u_sinal * lo[ui], u_sinal * hi[ui]))
            vs = sorted((v_sinal * lo[vi], v_sinal * hi[vi]))
            preench = None
            if corte is not None and p["camada"] == "ISOLAMENTO":
                preench = "ISOL"
            d.ret(ox + us[0], oy + vs[0], ox + us[1], oy + vs[1], p["camada"], preench)
        else:
            ei = EIXO_IDX[p["eixo"]]
            outros = [k for k in range(3) if k != ei]
            cen = [0, 0, 0]
            cen[outros[0]], cen[outros[1]] = p["c"]
            a0, a1 = p["a"]
            r = p["r"]
            lo = cen[:]; hi = cen[:]
            for k in outros:
                lo[k] -= r; hi[k] += r
            lo[ei], hi[ei] = a0, a1
            if corte is not None and not (lo[pi] - 1e-6 <= corte <= hi[pi] + 1e-6):
                continue
            if ei == pi:
                d.circ(ox + u_sinal * cen[ui], oy + v_sinal * cen[vi], r, p["camada"],
                       "CHEIO" if corte is not None else None)
            else:
                us = sorted((u_sinal * lo[ui], u_sinal * hi[ui]))
                vs = sorted((v_sinal * lo[vi], v_sinal * hi[vi]))
                d.ret(ox + us[0], oy + vs[0], ox + us[1], oy + vs[1], p["camada"])


def montar_desenho():
    d = Desenho()
    externo = lambda p: p["camada"] not in ("ISOLAMENTO", "CAMARA", "RESISTENCIAS")
    tudo = lambda p: True

    # posicoes das vistas (1o diedro, ABNT)
    VF = (0, 0)          # vista frontal  (u=X, v=Z)
    VS = (0, -1150)      # vista superior (u=X, v=-Y) abaixo da frontal
    VL = (1500, 0)       # vista lateral esquerda (u=-Y, v=Z) a direita
    CA = (0, 1000)       # corte A-A (plano y=0)
    CB = (1500, 1000)    # corte B-B (plano x da 4a resistencia)
    x_corte_b = -XI + (L_CAM / N_RES) / 2 + 3 * (L_CAM / N_RES)

    projetar_vista(d, *VF, "x", 1, "z", 1, "y", externo)
    projetar_vista(d, *VS, "x", 1, "y", -1, "z", externo)
    projetar_vista(d, *VL, "y", -1, "z", 1, "x", externo)
    projetar_vista(d, *CA, "x", 1, "z", 1, "y", tudo, corte=0.0)
    projetar_vista(d, *CB, "y", -1, "z", 1, "x", tudo, corte=x_corte_b)

    H = 28
    d.texto(VF[0] - 760, VF[1] + 620, "VISTA FRONTAL", H, "TITULOS")
    d.texto(VS[0] - 760, VS[1] + 560, "VISTA SUPERIOR", H, "TITULOS")
    d.texto(VL[0] - 380, VL[1] + 620, "VISTA LATERAL ESQUERDA (ENTRADA)", H, "TITULOS")
    d.texto(CA[0] - 760, CA[1] + 620, "CORTE A-A (LONGITUDINAL, CENTRO DA ESTEIRA)", H, "TITULOS")
    d.texto(CB[0] - 380, CB[1] + 620, "CORTE B-B (TRANSVERSAL, NA RESISTENCIA 4)", H, "TITULOS")

    # linhas de corte na vista superior
    d.linha((VS[0] - 800, VS[1]), (VS[0] + 800, VS[1]), "EIXOS_CORTE")
    d.texto(VS[0] - 840, VS[1] - 10, "A", 30, "TITULOS")
    d.texto(VS[0] + 810, VS[1] - 10, "A", 30, "TITULOS")
    d.linha((VS[0] + x_corte_b, VS[1] - 520), (VS[0] + x_corte_b, VS[1] + 520), "EIXOS_CORTE")
    d.texto(VS[0] + x_corte_b - 10, VS[1] + 530, "B", 30, "TITULOS")
    d.texto(VS[0] + x_corte_b - 10, VS[1] - 560, "B", 30, "TITULOS")

    # ---- cotas vista frontal ----
    fx, fy = VF
    d.cota((fx - X_ESTEIRA - 25, fy), (fx + X_ESTEIRA + 25, fy), fy - 90, 0)
    d.cota((fx - XO, fy + Z_TOPO), (fx + XO, fy + Z_TOPO), fy + Z_TOPO + 90, 0)
    d.cota((fx + X_ESTEIRA + 25, fy), (fx + X_ESTEIRA + 25, fy + Z_TOPO + 30), fx + X_ESTEIRA + 110, 90)
    d.cota((fx - X_ESTEIRA - 25, fy), (fx - X_ESTEIRA - 25, fy + Z_ESTEIRA), fx - X_ESTEIRA - 90, 90)
    d.cota((fx - XO - 60, fy), (fx - XO - 60, fy + H_PE), fx - XO - 150, 90)
    # ---- cotas vista superior ----
    sx, sy = VS
    d.cota((sx + XO, sy - Y_TRAS), (sx + XO, sy - Y_FRENTE), sx + X_ESTEIRA + 110, 90)
    d.cota((sx - X_ESTEIRA, sy - W_BELT / 2), (sx - X_ESTEIRA, sy + W_BELT / 2), sx - X_ESTEIRA - 90, 90, "TELA 520 (UTIL 500)")
    # ---- cotas vista lateral ----
    lx, ly = VL
    d.cota((lx - Y_TRAS, ly), (lx - Y_FRENTE, ly), ly - 90, 0)
    d.cota((lx - Y_ABERT, ly + Z_ABERT_SUP), (lx + Y_ABERT, ly + Z_ABERT_SUP), ly + Z_TOPO + 90, 0, "ABERTURA 550")
    # ---- cotas corte A-A ----
    ax, ay = CA
    d.cota((ax - XI, ay + Z_PISO), (ax + XI, ay + Z_PISO), ay + Z_PISO - 80, 0, "CAMARA 700")
    passo = L_CAM / N_RES
    x1 = -XI + passo / 2
    d.cota((ax + x1, ay + Z_RES_SUP), (ax + x1 + passo, ay + Z_RES_SUP), ay + Z_TOPO + 70, 0)
    d.cota((ax + XO + 30, ay + Z_ESTEIRA), (ax + XO + 30, ay + Z_ABERT_SUP), ax + XO + 120, 90, "ABERT. 110")
    d.cota((ax - XO - 30, ay + Z_PISO), (ax - XO - 30, ay + Z_TETO), ax - XO - 120, 90, "CAMARA 269")
    d.cota((ax + XO + 30, ay + Z_RES_INF), (ax + XO + 30, ay + Z_ESTEIRA), ax + XO + 200, 90)
    d.cota((ax + XO + 30, ay + Z_ESTEIRA), (ax + XO + 30, ay + Z_RES_SUP), ax + XO + 280, 90)
    # ---- cotas corte B-B ----
    bx, by = CB
    d.cota((bx - YI, by + Z_PISO), (bx + YI, by + Z_PISO), by + Z_PISO - 80, 0, "CAMARA 560")
    d.cota((bx + YO, by + Z_TETO), (bx + YO, by + Z_TOPO), bx + YO - 0, 90, "ISOL. 50")

    # ---- legendas com chamada (corte A-A) ----
    def chamada(x0, y0, x1, y1, txt):
        d.linha((x0, y0), (x1, y1), "TEXTO")
        d.circ(x0, y0, 3, "TEXTO", "CHEIO")
        d.texto(x1 + (8 if x1 >= x0 else -8), y1 - 6, txt, 16, "TEXTO", "L" if x1 >= x0 else "R")

    chamada(ax - 43.75, ay + Z_RES_SUP, ax - 200, ay + 560, f"RESISTENCIAS TETO {N_RES} x {P_SUP} W")
    chamada(ax + 43.75, ay + Z_RES_INF, ax + 260, ay + 70, f"RESISTENCIAS FUNDO {N_RES} x {P_INF} W")
    chamada(ax + 500, ay + Z_ESTEIRA, ax + 560, ay + 560, "ESTEIRA TELA INOX 500 mm")
    chamada(ax - 200, ay + Z_TETO + 25, ax - 520, ay + 560, "ISOLAMENTO MANTA CERAMICA 50 mm")
    chamada(ax - 375, ay + 300, ax - 640, ay + 470, "CAMARA INOX 304 1 mm")
    chamada(ax + X_ESTEIRA, ay + 227, ax + 650, ay + 420, "EIXO D20 + ENGRENAGENS D46")
    chamada(ax + XO + 2, ay + 330, ax + 500, ay + 470, "PLACA DE ABERTURA REGULAVEL")
    chamada(ax + 600, ay + 178, ax + 560, ay + 110, "BANDEJA DE MIGALHAS")

    # ---- carimbo ----
    cx, cy = 1050, -1700
    d.ret(cx, cy, cx + 1000, cy + 330, "CARIMBO")
    for yy in (cy + 250, cy + 170, cy + 90):
        d.linha((cx, yy), (cx + 1000, yy), "CARIMBO")
    d.texto(cx + 20, cy + 275, "WAY-MIO - FORNO DE ESTEIRA ELETRICO v1 (PRELIMINAR)", 30, "TITULOS")
    d.texto(cx + 20, cy + 200, "Esteira 500 mm | Camara 500 x 700 mm | 7,5 kW 220 V 2F | 16 resistencias", 18)
    d.texto(cx + 20, cy + 120, "Material: inox AISI 304, chapa 1 mm | Isolamento: manta ceramica 50 mm", 18)
    d.texto(cx + 20, cy + 40, f"Unidades: mm | Modelo 1:1 (imprimir em 1:10) | 1o diedro | {datetime.date.today():%d/%m/%Y}", 18)
    return d


CAM2D = OrderedDict([
    # nome: (ACI, linetype, cor svg, espessura svg)
    ("CARCACA", (9, "CONTINUOUS", "#202020", 1.6)),
    ("CAMARA", (8, "CONTINUOUS", "#555555", 1.2)),
    ("ISOLAMENTO", (2, "CONTINUOUS", "#b08a00", 0.8)),
    ("RESISTENCIAS", (30, "CONTINUOUS", "#e05a10", 1.2)),
    ("ESTEIRA", (4, "CONTINUOUS", "#1a6fa0", 1.0)),
    ("EIXOS", (6, "CONTINUOUS", "#a03ca0", 1.0)),
    ("MOTOR", (5, "CONTINUOUS", "#203a8a", 1.0)),
    ("COMANDO", (7, "CONTINUOUS", "#202020", 1.0)),
    ("PROTECOES", (9, "CONTINUOUS", "#303030", 1.2)),
    ("BANDEJAS", (9, "CONTINUOUS", "#606060", 0.8)),
    ("PORTAS", (9, "CONTINUOUS", "#404040", 1.0)),
    ("PES", (250, "CONTINUOUS", "#000000", 1.0)),
    ("COTAS", (1, "CONTINUOUS", "#c00000", 0.6)),
    ("TEXTO", (7, "CONTINUOUS", "#000000", 0.6)),
    ("TITULOS", (7, "CONTINUOUS", "#000000", 0.6)),
    ("EIXOS_CORTE", (1, "DASHDOT", "#c00000", 0.8)),
    ("CARIMBO", (7, "CONTINUOUS", "#000000", 1.4)),
])


def salvar_dxf2d(d, caminho):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    for nome, (aci, lt, _, _) in CAM2D.items():
        doc.layers.add(nome, color=aci, linetype=lt)
    msp = doc.modelspace()
    for (x0, y0, x1, y1, cam, pre) in d.rets:
        if pre == "ISOL":
            h = msp.add_hatch(color=2, dxfattribs={"layer": cam})
            h.set_pattern_fill("ANSI37", scale=6)
            h.paths.add_polyline_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], is_closed=True)
        msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": cam})
    for (p1, p2, cam) in d.linhas:
        msp.add_line(p1, p2, dxfattribs={"layer": cam})
    for (cx, cy, r, cam, pre) in d.circs:
        msp.add_circle((cx, cy), r, dxfattribs={"layer": cam})
        if pre == "CHEIO":
            h = msp.add_hatch(color=CAM2D[cam][0], dxfattribs={"layer": cam})
            h.paths.add_edge_path().add_arc((cx, cy), r, 0, 360)
    for (x, y, t, hgt, cam, al) in d.textos:
        txt = msp.add_text(t, height=hgt, dxfattribs={"layer": cam, "style": "OpenSans"})
        txt.set_placement((x, y), align=TextEntityAlignment.BOTTOM_RIGHT if al == "R" else TextEntityAlignment.BOTTOM_LEFT)
    for (p1, p2, base, ang, t) in d.cotas:
        if ang == 0:
            b = (p1[0], base)
        else:
            b = (base, p1[1])
        dim = msp.add_linear_dim(base=b, p1=p1, p2=p2, angle=ang, text=t if t else "<>",
                                 dimstyle="EZDXF",
                                 override={"dimtxt": 18, "dimasz": 12, "dimexe": 6, "dimexo": 6,
                                           "dimdec": 1 if abs((p2[0] - p1[0]) if ang == 0 else (p2[1] - p1[1])) % 1 else 0,
                                           "dimclrd": 1, "dimclre": 1, "dimclrt": 1, "dimtad": 1, "dimgap": 4},
                                 dxfattribs={"layer": "COTAS"})
        dim.render()
    doc.set_modelspace_vport(height=3200, center=(700, -200))
    doc.saveas(caminho)


def extensao(d):
    xs, ys = [], []
    for r in d.rets:
        xs += [r[0], r[2]]; ys += [r[1], r[3]]
    for (p1, p2, _) in d.linhas:
        xs += [p1[0], p2[0]]; ys += [p1[1], p2[1]]
    for (p1, p2, b, a, _) in d.cotas:
        xs += [p1[0], p2[0]] + ([b] if a else []); ys += [p1[1], p2[1]] + ([] if a else [b])
    for t in d.textos:
        xs.append(t[0]); ys.append(t[1])
    return min(xs) - 120, min(ys) - 80, max(xs) + 420, max(ys) + 80


def cota_geom(p1, p2, base, ang):
    """Retorna linhas e posicao do texto para desenhar uma cota (SVG/PNG)."""
    L = []
    if ang == 0:
        y = base
        L += [((p1[0], p1[1]), (p1[0], y + (6 if y > p1[1] else -6))),
              ((p2[0], p2[1]), (p2[0], y + (6 if y > p2[1] else -6))),
              ((p1[0], y), (p2[0], y))]
        val = abs(p2[0] - p1[0]); tx, ty, rot = (p1[0] + p2[0]) / 2, y + 6, 0
        ends = [((p1[0], y), (1, 0)), ((p2[0], y), (-1, 0))] if p2[0] > p1[0] else [((p1[0], y), (-1, 0)), ((p2[0], y), (1, 0))]
    else:
        x = base
        L += [((p1[0], p1[1]), (x + (6 if x > p1[0] else -6), p1[1])),
              ((p2[0], p2[1]), (x + (6 if x > p2[0] else -6), p2[1])),
              ((x, p1[1]), (x, p2[1]))]
        val = abs(p2[1] - p1[1]); tx, ty, rot = x - 6, (p1[1] + p2[1]) / 2, 90
        ends = [((x, p1[1]), (0, 1)), ((x, p2[1]), (0, -1))] if p2[1] > p1[1] else [((x, p1[1]), (0, -1)), ((x, p2[1]), (0, 1))]
    for (pt, dr) in ends:  # setas
        a = 12; w = 3.5
        bx, by = pt[0] + dr[0] * a, pt[1] + dr[1] * a
        px, py = -dr[1] * w, dr[0] * w
        L += [(pt, (bx + px, by + py)), (pt, (bx - px, by - py))]
    return L, (tx, ty, rot), val


def fmt(v):
    return f"{v:.1f}".replace(".", ",") if abs(v - round(v)) > 0.05 else f"{round(v)}"


def salvar_svg(d, caminho):
    x0, y0, x1, y1 = extensao(d)
    W, Hh = x1 - x0, y1 - y0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {-y1:.1f} {W:.1f} {Hh:.1f}" '
           f'width="{W / 2.5:.0f}mm" height="{Hh / 2.5:.0f}mm" font-family="Arial, Helvetica, sans-serif">',
           '<defs><pattern id="isol" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<rect width="12" height="12" fill="#fff3c4"/><line x1="0" y1="0" x2="0" y2="12" stroke="#d6a800" stroke-width="1.5"/></pattern></defs>',
           f'<rect x="{x0}" y="{-y1}" width="{W}" height="{Hh}" fill="white"/>']
    for (a, b, c, e, cam, pre) in d.rets:
        _, _, col, sw = CAM2D[cam]
        fill = "url(#isol)" if pre == "ISOL" else "none"
        out.append(f'<rect x="{a:.1f}" y="{-e:.1f}" width="{c - a:.1f}" height="{e - b:.1f}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
    for (p1, p2, cam) in d.linhas:
        _, lt, col, sw = CAM2D[cam]
        dash = ' stroke-dasharray="30,8,4,8"' if lt == "DASHDOT" else ""
        out.append(f'<line x1="{p1[0]:.1f}" y1="{-p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{-p2[1]:.1f}" stroke="{col}" stroke-width="{sw}"{dash}/>')
    for (cx, cy, r, cam, pre) in d.circs:
        _, _, col, sw = CAM2D[cam]
        out.append(f'<circle cx="{cx:.1f}" cy="{-cy:.1f}" r="{r}" fill="{col if pre else "none"}" stroke="{col}" stroke-width="{sw}"/>')
    for (p1, p2, base, ang, t) in d.cotas:
        L, (tx, ty, rot), val = cota_geom(p1, p2, base, ang)
        for (a, b) in L:
            out.append(f'<line x1="{a[0]:.1f}" y1="{-a[1]:.1f}" x2="{b[0]:.1f}" y2="{-b[1]:.1f}" stroke="#c00000" stroke-width="0.7"/>')
        lab = t if t else fmt(val)
        out.append(f'<text x="{tx:.1f}" y="{-ty:.1f}" font-size="18" fill="#c00000" text-anchor="middle" '
                   f'transform="rotate({-rot} {tx:.1f} {-ty:.1f})">{lab}</text>')
    for (x, y, t, hgt, cam, al) in d.textos:
        anc = "end" if al == "R" else "start"
        bold = ' font-weight="bold"' if cam == "TITULOS" else ""
        out.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{hgt}" text-anchor="{anc}"{bold}>{t}</text>')
    out.append("</svg>")
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))


def salvar_png(d, caminho):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    x0, y0, x1, y1 = extensao(d)
    fig = plt.figure(figsize=((x1 - x0) / 160, (y1 - y0) / 160), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.axis("off")
    for (a, b, c, e, cam, pre) in d.rets:
        _, _, col, sw = CAM2D[cam]
        ax.add_patch(Rectangle((a, b), c - a, e - b, fill=pre == "ISOL", facecolor="#fff0b0" if pre else "none",
                               hatch="//" if pre else None, edgecolor=col, lw=sw * 0.5))
    for (p1, p2, cam) in d.linhas:
        _, lt, col, sw = CAM2D[cam]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, lw=sw * 0.5, ls="-." if lt == "DASHDOT" else "-")
    for (cx, cy, r, cam, pre) in d.circs:
        _, _, col, sw = CAM2D[cam]
        ax.add_patch(Circle((cx, cy), r, fill=bool(pre), color=col, lw=sw * 0.5))
    for (p1, p2, base, ang, t) in d.cotas:
        L, (tx, ty, rot), val = cota_geom(p1, p2, base, ang)
        for (a, b) in L:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#c00000", lw=0.4)
        ax.text(tx, ty, t if t else fmt(val), fontsize=5, color="#c00000", rotation=rot, ha="center", va="bottom")
    for (x, y, t, hgt, cam, al) in d.textos:
        ax.text(x, y, t, fontsize=hgt * 0.28, ha="right" if al == "R" else "left", va="bottom",
                fontweight="bold" if cam == "TITULOS" else "normal")
    fig.savefig(caminho, dpi=110, facecolor="white")
    plt.close(fig)


# =====================================================================
# VISTAS ISOMETRICAS (pintor) -> SVG + PNG
# =====================================================================
def isometrica(filtro, caminho_svg, caminho_png, titulo, vista=(1.0, -1.25, 0.85)):
    v = np.array(vista, float); v /= np.linalg.norm(v)
    up = np.array([0, 0, 1.0])
    fwd = -v
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    luz = np.array([0.4, -0.6, 0.9]); luz /= np.linalg.norm(luz)
    faces = []
    for p in PECAS:
        if p["vis"] == "2d" or not filtro(p):
            continue
        V, F = poliedro(p)
        rgb = np.array(p.get("_cor") or CAMADAS[p["camada"]][1])
        for fc in F:
            pts = V[fc]
            n = normal(pts)
            if np.dot(n, v) <= 1e-9:
                continue
            prof = float(np.dot(pts.mean(axis=0), v))
            sh = 0.55 + 0.45 * max(0.0, float(np.dot(n, luz)))
            col = np.clip(rgb * sh, 0, 1)
            p2 = [(float(np.dot(q, right)), float(np.dot(q, upv))) for q in pts]
            faces.append((prof, p2, col))
    faces.sort(key=lambda t: t[0])
    xs = [q[0] for f in faces for q in f[1]]; ys = [q[1] for f in faces for q in f[1]]
    x0, x1, y0, y1 = min(xs) - 60, max(xs) + 60, min(ys) - 60, max(ys) + 120
    W, Hh = x1 - x0, y1 - y0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {-y1:.1f} {W:.1f} {Hh:.1f}" width="{W:.0f}" height="{Hh:.0f}" font-family="Arial">',
           f'<rect x="{x0}" y="{-y1}" width="{W}" height="{Hh}" fill="white"/>',
           f'<text x="{x0 + 30:.1f}" y="{-y1 + 50:.1f}" font-size="32" font-weight="bold">{titulo}</text>']
    for (_, p2, col) in faces:
        c = "#%02x%02x%02x" % tuple(int(k * 255) for k in col)
        pts = " ".join(f"{a:.1f},{-b:.1f}" for a, b in p2)
        out.append(f'<polygon points="{pts}" fill="{c}" stroke="#333" stroke-width="0.4" stroke-linejoin="round"/>')
    out.append("</svg>")
    with open(caminho_svg, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    fig = plt.figure(figsize=(W / 140, Hh / 140), dpi=120)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.axis("off")
    for (_, p2, col) in faces:
        ax.add_patch(Polygon(p2, closed=True, facecolor=col, edgecolor="#333333", lw=0.25))
    ax.text(x0 + 30, y1 - 60, titulo, fontsize=13, fontweight="bold")
    fig.savefig(caminho_png, dpi=120, facecolor="white")
    plt.close(fig)


def render_zbuffer(filtro, caminho_png, titulo, vista=(1.0, -1.25, 0.85), largura=2000):
    """Render 3D correto (z-buffer por pixel) com contornos por mudanca de face."""
    from PIL import Image, ImageDraw
    v = np.array(vista, float); v /= np.linalg.norm(v)
    up = np.array([0, 0, 1.0]); fwd = -v
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    luz = np.array([0.35, -0.55, 0.95]); luz /= np.linalg.norm(luz)
    tris = []  # (3x2 tela, 3 prof, cor, id)
    fid = 0
    for p in PECAS:
        if p["vis"] == "2d" or not filtro(p):
            continue
        V, F = poliedro(p)
        rgb = np.array(p.get("_cor") or CAMADAS[p["camada"]][1])
        for fc in F:
            pts = V[fc]
            n = normal(pts)
            fid += 1
            if np.dot(n, v) <= 1e-9:
                continue
            sh = 0.50 + 0.50 * max(0.0, float(np.dot(n, luz)))
            col = np.clip(rgb * sh, 0, 1)
            P2 = np.array([[np.dot(q, right), np.dot(q, upv)] for q in pts])
            D = np.array([np.dot(q, v) for q in pts])
            for k in range(1, len(fc) - 1):
                idx = [0, k, k + 1]
                tris.append((P2[idx], D[idx], col, fid))
    allp = np.vstack([t[0] for t in tris])
    x0, y0 = allp.min(axis=0) - 40; x1, y1 = allp.max(axis=0) + 40
    esc = largura / (x1 - x0)
    W = int(largura); Hh = int((y1 - y0) * esc) + 90
    zb = np.full((Hh, W), -1e18); img = np.ones((Hh, W, 3)); ids = np.zeros((Hh, W), np.int64)
    for (P, D, col, f_) in tris:
        S = np.empty_like(P)
        S[:, 0] = (P[:, 0] - x0) * esc
        S[:, 1] = Hh - (P[:, 1] - y0) * esc
        bx0, by0 = np.floor(S.min(axis=0)).astype(int); bx1, by1 = np.ceil(S.max(axis=0)).astype(int)
        bx0, by0 = max(bx0, 0), max(by0, 0); bx1, by1 = min(bx1, W - 1), min(by1, Hh - 1)
        if bx1 < bx0 or by1 < by0:
            continue
        xs, ys = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
        (ax_, ay_), (bx_, by_), (cx_, cy_) = S
        den = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
        if abs(den) < 1e-12:
            continue
        w1 = ((by_ - cy_) * (xs - cx_) + (cx_ - bx_) * (ys - cy_)) / den
        w2 = ((cy_ - ay_) * (xs - cx_) + (ax_ - cx_) * (ys - cy_)) / den
        w3 = 1 - w1 - w2
        m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w3 >= -1e-6)
        if not m.any():
            continue
        z = w1 * D[0] + w2 * D[1] + w3 * D[2]
        sub = zb[by0:by1 + 1, bx0:bx1 + 1]
        m &= z > sub
        sub[m] = z[m]
        img[by0:by1 + 1, bx0:bx1 + 1][m] = col
        ids[by0:by1 + 1, bx0:bx1 + 1][m] = f_
    borda = np.zeros((Hh, W), bool)
    borda[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    borda[1:, :] |= ids[1:, :] != ids[:-1, :]
    img[borda] = img[borda] * 0.35
    im = Image.fromarray((img * 255).astype(np.uint8))
    ImageDraw.Draw(im).text((30, 25), titulo, fill=(0, 0, 0))
    big = im.resize((W, Hh))
    big.save(caminho_png)


# =====================================================================
# EXPORTA O MODELO PARA O VISUALIZADOR 3D (pagina web, three.js)
# =====================================================================
def exportar_visualizador(pasta):
    import json
    nomes, camadas = [], list(CAMADAS.keys())
    def ni(n):
        if n not in nomes:
            nomes.append(n)
        return nomes.index(n)
    R = lambda v: round(float(v), 1)
    out = []
    for p in PECAS:
        if p["vis"] == "2d" or p["nome"].startswith("Haste transversal") or p.get("fx") or p.get("fxsub"):
            continue
        e = dict(n=ni(p["nome"]), l=camadas.index(p["camada"]))
        if p["corte"]:
            e["c"] = 1
        if p["tipo"] == "poli":
            V = np.array(p["V"])
            if p["nome"].startswith("Fita longitudinal") and np.ptp(V[:, 0]) < 200:
                continue  # fitas das curvas: o visualizador gera
            e["t"] = "p"; e["v"] = [R(c) for v in p["V"] for c in v]
        elif p["tipo"] == "caixa":
            e["t"] = "b"; e["e"] = [R(c) for c in p["ext"]]
        else:
            e["t"] = "c"; e["a"] = p["eixo"]; e["k"] = [R(p["c"][0]), R(p["c"][1])]; e["r"] = R(p["r"])
            e["s"] = [R(p["a"][0]), R(p["a"][1])]; e["f"] = p["lados"]
        if p["nome"] in ("Dente da engrenagem", "Cubo da engrenagem"):
            V, _ = poliedro(p)
            e["g"] = 1 if V[:, 0].mean() > 0 else -1
        out.append(e)
    cam = [dict(id=k, rgb=v[1], d=v[2]) for k, v in CAMADAS.items()]
    fx = []
    for f in FIX_DET:
        fx.append([f["eixo"], R(f["c"][0]), R(f["c"][1]), R(f["face"]), f["s"], f["tam"], f["L"], R(f["g"]),
                   f["porca"], ni(f["spec"]), 1 if f["corte"] else 0])
    dados = dict(nomes=nomes, camadas=cam, pecas=out, fx=fx, tela={k: (round(v, 3) if isinstance(v, float) else v) for k, v in PARAM_TELA.items()},
                 medidas=dict(L=2 * (X_ESTEIRA + 25), W=Y_TRAS - Y_FRENTE, H=Z_TOPO + 30, xo=XO, zabs=Z_ABERT_SUP, zest=Z_ESTEIRA))
    js = json.dumps(dados, separators=(",", ":"))
    tpl = open(os.path.join(pasta, "template.html"), encoding="utf-8").read()
    open(os.path.join(pasta, "index.html"), "w", encoding="utf-8").write(tpl.replace("/*MODELO*/null", js))
    return len(js)


# =====================================================================
# LISTA DE PECAS
# =====================================================================
def lista_pecas(caminho):
    grupos = OrderedDict()
    for p in PECAS:
        if p["vis"] == "3d":
            continue
        if p["tipo"] == "caixa":
            e = p["ext"]
            dims = sorted([round(e[1] - e[0], 1), round(e[3] - e[2], 1), round(e[5] - e[4], 1)], reverse=True)
            chave = (p["camada"], p["nome"], tuple(dims))
        else:
            dims = [round(p["a"][1] - p["a"][0], 1), round(2 * p["r"], 1)]
            chave = (p["camada"], p["nome"], tuple(dims))
        grupos.setdefault(chave, [0, p])
        grupos[chave][0] += 1
    area = 0.0
    L = ["# Lista de peças: forno de esteira v1 (gerada automaticamente)", "",
         f"Gerada por `gerar_forno.py` em {datetime.date.today():%d/%m/%Y}. Unidades em mm.",
         "",
         "Chapas: inox AISI 304, 1 mm. As medidas são da peça **acabada**, sem dobras e abas de fixação. "
         "As dobras (abas de 15 a 20 mm) entram na planificação, que é o próximo passo.", ""]
    cam_atual = None
    for (cam, nome, dims), (qtd, p) in grupos.items():
        if cam != cam_atual:
            L += ["", f"## {cam}: {CAMADAS[cam][2]}", "", "| Qtd | Peça | Medidas (mm) | Observação |", "|---|---|---|---|"]
            cam_atual = cam
        if p["tipo"] == "caixa":
            if p["chapa"]:
                med = f"{dims[0]:g} × {dims[1]:g} (chapa {dims[2]:g})"
                area += qtd * dims[0] * dims[1] / 1e6
                obs = "chapa inox 304"
            else:
                med = f"{dims[0]:g} × {dims[1]:g} × {dims[2]:g}"
                obs = ""
        else:
            med = f"Ø {dims[1]:g} × {dims[0]:g}"
            obs = ""
        L.append(f"| {qtd} | {nome} | {med} | {obs} |")
    L += ["", f"**Área total de chapa inox 1 mm (peças acabadas): cerca de {area:.2f} m²**, ou seja cerca de "
          f"{math.ceil(area * 1.3 / 2.0)} chapas de 1000 × 2000 mm, contando 30% de perda e dobras.", ""]
    F = tabela_parafusos()
    L += F
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    with open(os.path.join(os.path.dirname(caminho), "LISTA_DE_PARAFUSOS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Lista de parafusos e fixadores: WAY-MIO v1", "",
                            f"Gerada por `gerar_forno.py` em {datetime.date.today():%d/%m/%Y}. "
                            "Todos em inox A2 (AISI 304). Regra: M5 para chapa com chapa, M6 onde há carga "
                            "(braços dos eixos, motor, tampa ventilada, pés). Só fogem da regra os furos que o "
                            "componente impõe (M10 no mancal UCFL204 e no esticador, M4 no SSR e no ventilador, "
                            "M3 na tela).", ""] + F[1:]))
    return area


def tabela_parafusos():
    L = ["", "## FIXAÇÃO: parafusos, porcas e porcas rebite (inox A2)", "",
         "Cada linha é um conjunto: o parafuso **e** o que vai com ele (porca rebite, arruela ou porca autotravante). "
         "**Porca rebite** = porca de rebite cego, rebite com rosca interna ou rivnut (marca conhecida: Tubtara®): "
         "o corpo tubular é cravado no furo e se esmaga atrás da chapa de 1 mm, dando uma rosca forte em chapa fina. "
         "As quantidades já contam todos os furos do modelo. Compre 10% a mais.", "",
         "| Qtd | Conjunto | Onde vai |", "|---|---|---|"]
    tot = 0
    for spec, f in FIXADORES.items():
        onde = "; ".join(f"{loc} ({n})" for loc, n in f["locais"].items())
        L.append(f"| {f['n']} | {spec} | {onde} |")
        tot += f["n"]
    # resumo para compra (soma por item basico)
    soma = OrderedDict()
    for spec, f in FIXADORES.items():
        for item in ("porca rebite M5", "porca rebite M6", "porca autotravante M5", "porca autotravante M6", "porca autotravante M10"):
            if item.lower() in spec.lower():
                soma[item] = soma.get(item, 0) + f["n"]
    L += ["", f"**Total: {tot} conjuntos.**", "", "Resumo das porcas para comprar:", ""]
    L += [f"- {k}: {v} un." for k, v in soma.items()]
    L += ["", "Ferramentas: rebitadeira de porca rebite (M5/M6), chave Allen 3 e 4 mm (ISO 7380), "
          "chaves 8, 10 e 16 mm, broca 7 mm (porca rebite M5) e 9 mm (porca rebite M6).", ""]
    return L


# =====================================================================
if __name__ == "__main__":
    montar_modelo()
    print(f"{len(PECAS)} pecas no modelo")
    gerar_step(os.path.join(SAIDA, "forno_v1.step"))
    n1 = gerar_stl(os.path.join(SAIDA, "forno_v1_completo.stl"), lambda p: True)
    n2 = gerar_stl(os.path.join(SAIDA, "forno_v1_interno.stl"), lambda p: not p["corte"])
    gerar_dxf3d(os.path.join(SAIDA, "forno_v1_3D.dxf"))
    d = montar_desenho()
    salvar_dxf2d(d, os.path.join(SAIDA, "forno_v1_vistas_2D.dxf"))
    salvar_svg(d, os.path.join(SAIDA, "forno_v1_vistas_2D.svg"))
    salvar_png(d, os.path.join(SAIDA, "forno_v1_vistas_2D.png"))
    render_zbuffer(lambda p: True, os.path.join(SAIDA, "forno_v1_3D_externo.png"),
                   "WAY-MIO v1 - VISTA EXTERNA (FRENTE / SAIDA)")
    render_zbuffer(lambda p: True, os.path.join(SAIDA, "forno_v1_3D_externo_traseira.png"),
                   "WAY-MIO v1 - VISTA EXTERNA (TRASEIRA / ENTRADA)", vista=(-1.0, 1.25, 0.85))
    render_zbuffer(lambda p: not p["corte"], os.path.join(SAIDA, "forno_v1_3D_interior.png"),
                   "WAY-MIO v1 - INTERIOR (SEM CARCACA, ISOLAMENTO E TETO)")
    def perto_tracao(p):
        if p["corte"] or p["camada"] not in ("ESTEIRA", "EIXOS", "MOTOR", "PROTECOES"):
            return False
        V, _ = poliedro(p)
        return V[:, 0].min() > X_ESTEIRA - 160
    render_zbuffer(perto_tracao, os.path.join(SAIDA, "forno_v1_3D_detalhe_tracao.png"),
                   "WAY-MIO v1 - DETALHE: TELA FLAT-FLEX NA ENGRENAGEM DE TRACAO + MOTOR",
                   vista=(1.0, -0.9, 0.55), largura=1600)

    def perto_esticador(p):
        if p["corte"] or p["camada"] not in ("ESTEIRA", "EIXOS"):
            return False
        V, _ = poliedro(p)
        return V[:, 0].max() < -X_ESTEIRA + 90
    render_zbuffer(perto_esticador, os.path.join(SAIDA, "forno_v1_3D_detalhe_esticador.png"),
                   "WAY-MIO v1 - DETALHE: EIXO LIVRE COM ESTICADOR (parafusos M10)",
                   vista=(-1.0, 0.9, 0.55), largura=1600)
    viz = os.path.join(os.path.dirname(AQUI), "visualizador")
    if os.path.exists(os.path.join(viz, "template.html")):
        print("visualizador:", exportar_visualizador(viz), "bytes de modelo")
    area = lista_pecas(os.path.join(SAIDA, "LISTA_DE_PECAS.md"))
    print(f"STL: {n1} / {n2} triangulos | chapa: {area:.2f} m2")
    print("OK ->", SAIDA)
