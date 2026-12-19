# WAY-MIO: forno de esteira elétrico (nossa máquina)

**v1 preliminar**, de 19/12/2026. Esteira de 500 mm, câmara de 500 × 700 mm, **7,5 kW em 220 V bifásico**, inox 304 de 1 mm, montagem parafusada.

| Arquivo | O que é |
|---|---|
| [PREMISSAS_v1.md](PREMISSAS_v1.md) | decisões do projeto e cálculos (potência, produção, elétrica) |
| [LISTA_DE_COMPRAS.md](LISTA_DE_COMPRAS.md) | **tudo o que precisa comprar**, com links de busca no AliExpress e o que comprar no Brasil |
| `cad/gerar_forno.py` | modelo paramétrico: mude as medidas no topo e rode `python gerar_forno.py` |
| `cad/saida/forno_v1_vistas_2D.dxf` | **AutoCAD 2D**: vista frontal, superior, lateral e cortes A-A e B-B, com cotas e carimbo |
| `cad/saida/forno_v1_3D.dxf` | **AutoCAD 3D**: uma camada por grupo (CARCACA, CAMARA, ISOLAMENTO, RESISTENCIAS...). Use `3DORBIT` e o estilo visual "Realistic", e desligue camadas para ver por dentro. |
| `cad/saida/forno_v1.step` | **STEP**: 2463 sólidos (tela haste por haste, abas dobradas de 15 mm e todos os parafusos com corpo roscado, porca rebite ou arruela + autotravante) com cor (abre em SolidWorks, Fusion 360, FreeCAD, Inventor, AutoCAD) |
| `cad/saida/WAY-MIO_v1_montagem_e_materiais.pdf` | **PDF de montagem e materiais**: 9 passos com imagem (peças novas em laranja) e os parafusos de cada passo, desenho 2D, vistas 3D, lista de peças, parafusos e compras. Gerado por `cad/gerar_pdf.py` |
| `cad/saida/LISTA_DE_PARAFUSOS.md` | Todos os parafusos, porcas e porcas rebite (482 conjuntos, inox A2), com o lugar de cada um |
| `visualizador/index.html` | **Modelo 3D interativo** (abre no navegador): esteira andando, tela touch funcionando, vista explodida, ver por dentro |
| `cad/saida/forno_v1_completo.stl` | 3D para abrir com dois cliques no **Visualizador 3D do Windows** |
| `cad/saida/forno_v1_interno.stl` | 3D sem a carcaça, mostrando as resistências, a esteira e a câmara |
| `cad/saida/forno_v1_vistas_2D.svg` / `.png` | as vistas 2D para ver no navegador ou imprimir |
| `cad/saida/forno_v1_3D_*.png` | imagens 3D: frente, traseira, interior e closes da tração e do esticador |
| `cad/saida/LISTA_DE_PECAS.md` | lista de peças com medidas, gerada pelo modelo |

## O que o projeto já tem
- Carcaça e câmara interna com isolamento de 50 mm entre elas.
- Túnel nas duas bocas, com **placa de abertura regulável** e **coifa defletora**, que segura o ar quente e desvia para cima.
- Tampa superior ventilada, que funciona como escudo térmico.
- 16 resistências tubulares: 8 × 500 W no teto e 8 × 440 W no fundo.
- **Esteira flat-flex modelada de verdade** (236 hastes de Ø 1,6 mm, passo de 12,7 mm, 20 fitas), abraçando 6 **engrenagens dentadas** (11 dentes) em 2 eixos de Ø 20 mm, com 4 mancais UCFL204 e **esticador de 2 parafusos M10** no eixo livre.
- Motor de passo NEMA 23 com **redutor de 10:1** e correia HTD 5M, com **proteção do motor e da correia** (NR-12).
- Caixa de comando frontal com **tela touch inteligente** (temperatura do teto e do fundo e tempo da esteira), botão de emergência, chave geral, inversão de sentido, **ventilador de 120 mm** e saída de ar.
- Bandejas de migalhas, pés reguláveis e cabo de força saindo pela traseira.

## Próximos passos
1. **Planificação das chapas** (DXF para corte a laser e dobra), com abas, furos para porca rebite e furos oblongos de dilatação.
2. **Esquema elétrico completo**, com a tabela de fios.
3. **Firmware da tela** (ESP32): PID do teto e do fundo, esteira, programas e alarmes.
