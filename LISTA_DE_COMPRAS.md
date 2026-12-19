# WAY-MIO v1: lista de compras completa

> Forno de esteira de 500 mm, câmara de 500 × 700 mm, **7,5 kW em 220 V bifásico**, inox 304 de 1 mm, montagem **parafusada**.
> Lista feita em 19/12/2026.
> - Os links do AliExpress são **buscas prontas**: abra, escolha o vendedor com boa avaliação e confira as medidas antes de comprar.
> - Preços em US$ são **estimativas** baseadas em anúncios vistos na pesquisa. Confirme na hora da compra.
> - Onde o AliExpress não é a melhor opção (peso alto, segurança elétrica), está indicado comprar no Brasil.

## 1. Esteira e transmissão (o "coração" mecânico)

| # | Item | Especificação | Qtd | Onde comprar | US$ (est.) |
|---|---|---|---|---|---|
| 1.1 | **Esteira de tela inox flat-flex** | inox 304, **520 mm de largura × 3.000 mm em loop** (2 × 1.430 + π × 44,4), passo de 12,7 mm (1/2"), hastes de Ø 1,6 mm (236 hastes), arame de 1,0 a 1,2 mm. **Comprar junto com as engrenagens do mesmo fabricante (o passo precisa casar).** | 1 | [busca AliExpress](https://www.aliexpress.com/w/wholesale-flat-flex-conveyor-belt-stainless.html), ou fabricante pelo Alibaba/Made-in-China ([exemplo](https://jaclmery.en.made-in-china.com/product/bCGxaTWdJRVY/China-304-316-Stainless-Steel-Flat-Flex-Wire-Mesh-Belt.html)) | 30 a 80 |
| 1.2 | **Engrenagens (pinhões) para flat-flex** | Ø de cerca de 46 mm, furo de 20 mm, compatíveis com a tela | 6 (3 por eixo) | mesmo fornecedor da tela | 5 a 10 cada |
| 1.3 | Eixo inox 304 retificado | Ø 20 × 700 mm | 2 | Brasil (torneiro), ou [busca](https://www.aliexpress.com/w/wholesale-20mm-stainless-steel-shaft.html) | 15 |
| 1.4 | Mancal flangeado | **UCFL204** (furo de 20 mm), graxa de alta temperatura | 4 | [busca](https://www.aliexpress.com/w/wholesale-UCFL204.html) | 4 cada |
| 1.5 | Barras de apoio da tela | inox Ø 6 × 1.360 mm | 5 | Brasil | 10 |
| 1.6 | Anel trava / colar de eixo | 20 mm, inox | 8 | [busca](https://www.aliexpress.com/w/wholesale-shaft-collar-20mm-stainless.html) | 1 cada |
| 1.7 | **Esticador da esteira** (eixo livre) | 2 parafusos M10 × 80 inox, porca e contraporca, placa com rasgo de 40 mm (feita da chapa). **Tensão: a tela deve levantar cerca de 25 mm no meio. Não apertar demais.** | 2 jogos | Brasil | 5 |

## 2. Motor e redução

| # | Item | Especificação | Qtd | Onde comprar | US$ (est.) |
|---|---|---|---|---|---|
| 2.1 | **Motor de passo NEMA 17 com redutor planetário 10:1 integrado** (menor e mais barato que o NEMA 23) | **StepperOnline 17HS19-1684S-HG10**: motor de 42 × 42 × 48 mm, 1,68 A, redutor de 41 mm, até 3,5 N·m na saída (a esteira pede cerca de 0,4 N·m; com folga de 3 vezes, 1,1 N·m) | 1 | [StepperOnline](https://www.omc-stepperonline.com/nema-17-stepper-motor-l-48mm-gear-ratio-10-1-high-precision-planetary-gearbox-17hs19-1684s-hg10) ou [busca AliExpress](https://www.aliexpress.com/w/wholesale-nema17-planetary-gearbox-10-1.html) | 35 a 55 |
| 2.2 | ~~Redutor separado~~ | **não precisa**: já vem no motor do item 2.1 | 0 | n/d | 0 |
| 2.3 | **Driver de passo DM320T** (ou TMC2209, mais silencioso) | 18 a 30 VDC, até 2 A. O DM542 também serve, regulado em 1,7 A. | 1 | [busca](https://www.aliexpress.com/w/wholesale-DM320T-stepper-driver.html) | 10 a 15 |
| 2.4 | Polia HTD 5M de 20 dentes, largura 15 mm | **furo de 8 mm** (saída do redutor do NEMA 17) | 1 | [busca](https://www.aliexpress.com/w/wholesale-HTD5M-pulley-20T-8mm-bore.html) | 5 |
| 2.5 | Polia HTD 5M de 20 dentes, largura 15 mm | furo de 20 mm (no eixo da esteira) | 1 | idem | 5 |
| 2.6 | **Correia sincronizada HTD 280-5M-15** | 56 dentes, 15 mm (relação 1:1) | 2 (1 de reserva) | [busca](https://www.aliexpress.com/w/wholesale-HTD-280-5M-15.html) | 3 cada |

**Faixa de velocidade calculada:**
- Engrenagem de Ø 46 mm, câmara de 700 mm.
- Com 1 minuto de forno, a esteira anda a 11,7 mm/s e o eixo gira a 4,85 rpm. Com 15 minutos, anda a 0,78 mm/s e o eixo gira a 0,32 rpm.
- Com o redutor de 10:1 que já vem no NEMA 17, o motor trabalha entre **3,3 e 50 rpm**, que é uma faixa suave para motor de passo.
- **Torque:** a esteira precisa de cerca de 0,4 N·m (tela de 4 kg, 3 pizzas, atrito de 0,3, engrenagem de Ø 46). O NEMA 17 com redutor 10:1 entrega até 3,5 N·m, ou seja, sobra força com folga. O forno original (EDGAT) também usa um motor de passo pequeno.

## 3. Aquecimento

| # | Item | Especificação | Qtd | Onde comprar | US$ (est.) |
|---|---|---|---|---|---|
| 3.1 | **Resistência tubular reta, inox, teto** | **500 W em 220 V**, Ø 8 mm, parte aquecida de cerca de 560 mm, comprimento total de cerca de 690 mm, rosca ou terminal nas duas pontas | 8 + 1 reserva | **Recomendo fabricar sob medida no Brasil** (há muitos fabricantes de resistência). No AliExpress tem "custom tubular heater": [busca](https://www.aliexpress.com/w/wholesale-custom-tubular-heater-straight-stainless.html) | 8 a 15 cada |
| 3.2 | **Resistência tubular reta, inox, fundo** | **440 W em 220 V**, mesmas medidas | 8 + 1 reserva | idem | 8 a 15 cada |
| 3.3 | Porca e arruela de fixação da resistência | inox, compatível com a rosca da resistência | 32 | junto com as resistências | n/d |

## 4. Controle: tela inteligente (escolhida) e plano B

**Escolha (opção A): tela touch inteligente.** Uma única tela mostra e controla:
- a temperatura do teto e do fundo, cada uma com PID
- o tempo de passagem da esteira, em minutos e segundos
- programas salvos (por exemplo "Pizza 35 cm", "Calzone")
- alarmes e o registro de horas de uso

| # | Item | Especificação | Qtd | Onde comprar | US$ (est.) |
|---|---|---|---|---|---|
| 4.1A | **Tela ESP32-S3 touch de 7"** (a do modelo 3D) | Waveshare ESP32-S3-Touch-LCD-7 (800 × 480, touch capacitivo) ou equivalente. A de 4,3" (ESP32-S3-Touch-LCD-4.3B) também serve, mas a moldura do painel foi desenhada para a de 7". | 1 | [busca AliExpress](https://www.aliexpress.com/w/wholesale-ESP32-S3-7-inch-touch-800x480.html) | 50 |
| 4.2A | Módulo de termopar **MAX31855** (tipo K) | 3,3 V, saída SPI | 2 + 1 reserva | [busca](https://www.aliexpress.com/w/wholesale-MAX31855-module.html) | 3 cada |
| 4.3A | Termopar tipo K com bainha de inox | 0 a 600 °C, haste de Ø 6 × 100 mm, rosca M8 ou M10, cabo com malha de fibra de vidro de 1,5 m | 2 + 1 reserva | [busca](https://www.aliexpress.com/w/wholesale-K-type-thermocouple-M8-600C.html) | 4 cada |
| 4.4A | Fonte 220 V para 5 V, 3 A (para a tela) | HLK-5M05 ou similar | 1 | [busca](https://www.aliexpress.com/w/wholesale-HLK-5M05.html) | 3 |
| 4.5A | Firmware | **eu escrevo** (PID teto e fundo, esteira, programas, alarmes) | n/d | n/d | 0 |
| | **Plano B (sem programação)** | | | | |
| 4.1B | Kit REX-C100: controlador, termopar K e SSR de 40 A | 0 a 400 °C. **Confira se o termopar aguenta 400 °C ou mais.** | 2 | [busca](https://www.aliexpress.com/w/wholesale-REX-C100-SSR-40DA-kit.html) (US$ 13 a 40) | 20 cada |
| 4.2B | Gerador de pulsos para motor de passo, com display | ajusta a velocidade e o sentido | 1 | [busca](https://www.aliexpress.com/w/wholesale-stepper-motor-pulse-generator-speed-controller.html) | 10 |

## 5. Potência e proteção elétrica (dentro do forno)

| # | Item | Especificação | Qtd | Onde comprar | US$ (est.) |
|---|---|---|---|---|---|
| 5.1 | **Relé de estado sólido SSR-40DA** | entrada de 3 a 32 VDC, saída de 24 a 380 VAC, 40 A | 2 | [busca](https://www.aliexpress.com/w/wholesale-SSR-40DA.html) (prefira Fotek original, ou compre no Brasil) | 5 cada |
| 5.2 | Dissipador para SSR | de 40 A ou mais | 2 | [busca](https://www.aliexpress.com/w/wholesale-SSR-heatsink-40A.html) | 4 cada |
| 5.3 | **Contator geral bipolar de 40 A (AC1), bobina 220 V** | o botão de emergência e o termostato de segurança desligam a bobina | 1 | **Brasil** (WEG, Schneider, Siemens) | 20 |
| 5.4 | **Termostato de segurança com rearme manual** | capilar, até 400 °C, ajustado em cerca de 380 °C, com padrão de segurança (EN 14597) | 1 | **Brasil** ou um de marca (Jumo, EGO). Evite os genéricos sem certificação. | 25 a 60 |
| 5.5 | Botão de emergência com trava | 22 mm, contato NF | 1 | Brasil ou [busca](https://www.aliexpress.com/w/wholesale-emergency-stop-button-22mm.html) | 3 |
| 5.6 | Chave geral rotativa | 2 polos, 40 A | 1 | [busca](https://www.aliexpress.com/w/wholesale-rotary-cam-switch-40A-2-pole.html) | 8 |
| 5.6b | Sinaleiros LED 22 mm, 220 V | verde (ligado) e laranja (aquecendo) | 2 | [busca](https://www.aliexpress.com/w/wholesale-22mm-indicator-light-220V.html) | 1 cada |
| 5.7 | Chave de inversão do sentido da esteira (**opcional**: o sentido agora é escolhido na tela) | 22 mm, 2 posições | 0 ou 1 | [busca](https://www.aliexpress.com/w/wholesale-22mm-selector-switch-2-position.html) | 2 |
| 5.8 | Fonte 24 V, 3 A (para o motor) | chaveada, para trilho DIN | 1 | [busca](https://www.aliexpress.com/w/wholesale-24V-5A-DIN-rail-power-supply.html) | 12 |
| 5.9 | Porta-fusível com fusível | 2 A (comando) e 6 A (fonte) | 3 | Brasil | 5 |
| 5.10 | Bornes cerâmicos | para as resistências, 4 a 6 mm² | 8 | [busca](https://www.aliexpress.com/w/wholesale-ceramic-terminal-block-high-temperature.html) | 1 cada |
| 5.11 | Bornes de trilho DIN e trilho | 6 mm² (força) e 2,5 mm² (comando) | 1 kit | Brasil | 10 |
| 5.12 | **Ventilador axial de 120 mm, 220 VAC** | 120 × 120 × 38 mm, com grade | 1 | [busca](https://www.aliexpress.com/w/wholesale-120mm-fan-220V-AC.html) | 6 |
| 5.13 | Grade e filtro do ventilador | 120 mm | 1 | idem | 2 |

## 6. Fios, cabo e tomada

| # | Item | Especificação | Qtd | Onde comprar |
|---|---|---|---|---|
| 6.1 | **Cabo de força PP 3 × 6 mm²** (2 fases e terra) | 750 V, 3 m | 1 | Brasil |
| 6.2 | Prensa-cabo PG21 de nylon | para o cabo de 6 mm² | 1 | Brasil |
| 6.3 | **Ligação: direta no quadro, sem plugue** | 34 A passa do limite das tomadas comuns (NBR 14136 vai até 20 A). Use **disjuntor bipolar de 40 A curva C + DR de 40 A / 30 mA** em circuito exclusivo, como num chuveiro. Para ter tomada, use uma industrial (IEC 60309) **2P+T de 63 A** (azul, 220 V). | 1 | Brasil |
| 6.4 | Fio de silicone 200 °C, 4 mm² | alimentação dos bancos de resistências | 10 m | [busca](https://www.aliexpress.com/w/wholesale-silicone-wire-4mm2-200C.html) |
| 6.5 | Fio com malha de fibra de vidro, 350 °C, 1,5 mm² | jumpers entre as resistências, na zona quente | 15 m | [busca](https://www.aliexpress.com/w/wholesale-fiberglass-high-temperature-wire-1.5mm.html) |
| 6.6 | Fio flexível de 1 mm² | comando, em cores | 20 m | Brasil |
| 6.7 | Cabo blindado de 4 vias, 0,5 mm² | motor de passo | 2 m | Brasil |
| 6.8 | Terminais tubulares, olhal, forquilha (de alta temperatura na zona quente) | kit | 1 | [busca](https://www.aliexpress.com/w/wholesale-crimp-terminal-kit.html) |
| 6.9 | Espaguete de fibra de vidro | Ø 4 a 6 mm, para proteger os fios na zona quente | 5 m | [busca](https://www.aliexpress.com/w/wholesale-fiberglass-sleeve.html) |

## 7. Isolamento térmico

| # | Item | Especificação | Qtd | Onde comprar |
|---|---|---|---|---|
| 7.1 | **Manta cerâmica de 1260 °C** | 128 kg/m³, 25 mm de espessura (2 camadas formam 50 mm) | 1 rolo de 7,2 m × 610 mm (cerca de 4,4 m²) | **Brasil** (é volumosa, o frete da China não compensa) |
| 7.2 | Fita de fibra de vidro | vedação das juntas da câmara | 5 m | Brasil |
| 7.3 | Silicone de alta temperatura | 300 °C | 2 tubos | Brasil |

## 8. Chapas e montagem parafusada

| # | Item | Especificação | Qtd | Onde comprar |
|---|---|---|---|---|
| 8.1 | **Chapa inox 304, 1 mm** | 1000 × 2000 mm. Melhor ainda: mande **cortar a laser e dobrar** a partir dos nossos DXF de planificação, que é o próximo passo. | 4 a 5 chapas | Brasil (serviço de corte a laser) |
| 8.2 | **Porca rebite M5 inox** (rivnut, porca de rebite cego, tipo Tubtara®), **cabeça plana** | D 6,9 × L 13 mm, cabeça 10 × 1 mm, chapa de 0,5 a 2 mm, **broca de 7 mm**. Kit de referência com as medidas: [Temu, kit M4 a M12](https://www.temu.com/ch/-40-stuck--m4-m5-m6-m8-m10-m12-flachkopf-nuss-einschlagnut-einschlagnuss-g-601099807348428.html), mas tem só 40 peças misturadas e pode não ser inox: **compre M5 inox 304 em pacote de 100** | **320** (294 + reserva) | [busca](https://www.aliexpress.com/w/wholesale-M5-rivet-nut-stainless.html) |
| 8.2b | **Porca rebite M6 inox** (tipo Tubtara®), cabeça plana | D 8,9 × L 15 mm, cabeça 12,5 × 1,3 mm, chapa de 0,8 a 3 mm, broca de 9 mm (braços, caixa do motor, tampa ventilada, manípulos) | **25** (22 + reserva) | [busca](https://www.aliexpress.com/w/wholesale-M6-rivet-nut-stainless.html) |
| 8.3 | Rebitadeira de porca rebite | manual, M3 a M8 | 1 | [busca](https://www.aliexpress.com/w/wholesale-rivet-nut-tool.html) |
| 8.4 | **Parafuso Allen abaulado M5 × 12 inox A2** | ISO 7380 (carcaça, painéis, comando, caixa do motor, proteções dos mancais) | **285** (258 + reserva) | [busca](https://www.aliexpress.com/w/wholesale-ISO7380-M5-stainless.html) |
| 8.4b | Parafuso escareado M5 × 12 inox A2 | ISO 10642 (onde a cabeça não pode aparecer) | 32 | [busca](https://www.aliexpress.com/w/wholesale-ISO10642-M5-stainless.html) |
| 8.4c | Parafuso sextavado M5 × 16 inox A2 + arruela larga + porca autotravante | furos oblongos da câmara flutuante | 40 | Brasil |
| 8.4d | Parafuso Allen cilíndrico M5 × 12 inox (DIN 912) + arruela de pressão | redutor na placa do motor | 4 | Brasil |
| 8.4e | Parafuso recartilhado M5 × 12 inox | tampas da caixa do motor e das 4 proteções dos mancais (abrem sem ferramenta) | 22 | [busca](https://www.aliexpress.com/w/wholesale-knurled-thumb-screw-M5-stainless.html) |
| 8.5 | **Parafuso M6 inox A2** | 8 × M6×16 ISO 7380; 38 × M6×16 sextavado (DIN 933) com 2 arruelas e porca autotravante; 6 × M6×30 sextavado; 4 × M6×40 ISO 7380; mais 10 porcas autotravantes M6 para as barras de apoio | 56 + reserva | Brasil |
| 8.5b | Bucha espaçadora inox Ø 10 × 20 mm, furo de 6,5 mm | flange da caixa do motor no comando | 6 | Brasil (torneiro) |
| 8.5c | Parafuso sextavado M10 × 35 inox + 2 arruelas + porca autotravante | mancais UCFL204 (o furo do mancal é de 12 mm, por isso M10) | 8 | Brasil |
| 8.5d | Parafusos sem cabeça inox | 6 × M6×8 (engrenagens) e 4 × M5×8 (polias), DIN 916 | 10 | Brasil |
| 8.5e | **Braços de suporte dos eixos** | inox 2 mm, em L, 4 peças (seguram os mancais fora da câmara) | 4 | corte a laser e dobra, junto com as chapas |
| 8.5f | **Proteções dos mancais** (4 caixas) | inox 1 mm: fundo, paredes, ponta com veneziana e tampa removível; cobrem braços, mancais e esticador (NR-12) | 4 | corte a laser e dobra, junto com as chapas |

A lista completa, com a quantidade e o lugar de cada parafuso, é gerada junto com o modelo: [cad/saida/LISTA_DE_PARAFUSOS.md](cad/saida/LISTA_DE_PARAFUSOS.md).

| 8.6 | Rebite pop inox de 4 mm | dobras internas que não precisam abrir | 200 | Brasil |
| 8.7 | Pés reguláveis em inox | rosca M10, 100 mm, sapata de borracha | 4 | [busca](https://www.aliexpress.com/w/wholesale-adjustable-feet-stainless-M10.html) |
| 8.8 | Manípulos (placas de abertura) | rosca M6, inox | 4 | [busca](https://www.aliexpress.com/w/wholesale-knurled-knob-M6-stainless.html) |

### Regras de montagem que vou seguir nos desenhos de planificação
- **Câmara interna "flutuante":** o inox dilata cerca de 0,006 mm por mm a 350 °C, o que dá **cerca de 4 mm em 700 mm**. A câmara é presa na carcaça com **furos oblongos** (rasgos) e parafusos que deixam ela deslizar, nunca de forma rígida. Isso evita empenar. É o que os fabricantes de fornos industriais fazem (patentes [US5259758](https://patents.google.com/patent/US5259758) e [US4311460](https://patents.google.com/patent/US4311460)).
- **Abas dobradas de 15 a 20 mm** em todas as bordas dos painéis, para dar rigidez à chapa de 1 mm e servir de apoio para os parafusos.
- **Porcas rebite** onde precisa desmontar (carcaça, tampas, caixa de comando). Rebite pop onde não precisa.
- **Trilhos da esteira:** chapa de 1 mm dobrada em "U" com 3 dobras e reforço a cada 300 mm. Se ficar fraco no teste, trocar por 1,5 mm.

## 9. Ferramentas e consumíveis
Furadeira, brocas para inox (cobalto), rebitadeira de porca rebite, chaves Allen, multímetro e alicate amperímetro, termômetro infravermelho, alicate de crimpar e graxa de alta temperatura para os mancais.

---
**Total estimado das peças do AliExpress:** cerca de US$ 450 a 750, sem frete e impostos. A maior variação está na esteira e nas resistências.
**No Brasil:** inox com corte e dobra, manta cerâmica, contator, termostato de segurança, cabo e disjuntor. Esses itens precisam de cotação local.
