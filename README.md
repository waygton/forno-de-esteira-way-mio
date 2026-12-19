# WAY-MIO: forno elétrico de esteira para pizza

Forno de esteira em inox 304 de 1 mm, montagem parafusada. Esteira flat-flex de 500 mm, câmara de 500 × 700 mm, 7,5 kW em 220 V bifásico, tela touch ESP32-S3 de 7" com controle PID do teto e do fundo.

**Modelo 3D interativo online: https://waygton.github.io/forno-de-esteira-way-mio/** (gire, veja por dentro, use a tela touch, ponha pizza para assar)

![Vista externa](cad/saida/forno_v1_3D_externo.png)

- **[PDF de montagem e materiais](cad/saida/WAY-MIO_v1_montagem_e_materiais.pdf)**: passo a passo com imagens, parafusos de cada passo e todas as listas
- [LEIA-ME.md](LEIA-ME.md): guia dos arquivos
- [PREMISSAS_v1.md](PREMISSAS_v1.md): decisões e cálculos
- [LISTA_DE_COMPRAS.md](LISTA_DE_COMPRAS.md): o que comprar, com links do AliExpress
- [cad/saida/LISTA_DE_PARAFUSOS.md](cad/saida/LISTA_DE_PARAFUSOS.md): todos os parafusos (inox A2, M5 e M6)
- [cad/saida/](cad/saida/): DXF 2D e 3D, STEP, STL, SVG e PNG
- [visualizador/index.html](visualizador/index.html): modelo 3D interativo (online no link acima)

Tudo em `cad/saida` e o `visualizador/index.html` são gerados por um único script:

```
cd cad
pip install ezdxf numpy matplotlib pillow
python gerar_forno.py
python gerar_pdf.py      # PDF de montagem (usa o Microsoft Edge; pip install markdown)
```

Projeto preliminar, medidas em mm.
