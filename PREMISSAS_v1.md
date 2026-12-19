# Nosso forno de esteira: premissas do projeto v1

> Documento vivo. Cada decisão tomada entra aqui com a data.

## Decisões tomadas
| Data | Decisão |
|---|---|
| 19/12/2026 | **Largura da esteira: 500 mm** |
| 19/12/2026 | **Câmara de cocção: 500 × 700 mm**, com potência estimada de 8 a 10 kW no sistema radiante |
| 19/12/2026 | **Alimentação: 220 V bifásico (2 fases), sem neutro para a potência. Potência total de cerca de 7,5 kW.** |

### Pré-dimensionamento elétrico (7,5 kW em 220 V bifásico)
| Zona | Resistências | Potência | Corrente |
|---|---|---|---|
| Teto | 8 tubulares de 500 W (220 V), parte aquecida de cerca de 520 mm | 4,0 kW | 18,2 A |
| Fundo | 8 tubulares de 440 W (220 V), parte aquecida de cerca de 520 mm | 3,5 kW | 15,9 A |
| Motor, ventilador e controle | | menos de 0,1 kW | menos de 0,5 A |
| **Total** | **16 resistências** | **cerca de 7,6 kW** | **cerca de 34 A** |

- Espaçamento entre as resistências: 700 / 8, cerca de 87 mm.
- Carga na superfície: cerca de 3,8 W/cm² em tubo de Ø 8 mm. É uma carga tranquila para trabalhar no ar.
- Instalação: **circuito exclusivo, disjuntor bipolar de 40 A, cabo de 6 mm²** (10 mm² se o percurso passar de cerca de 25 m), com **DR** e aterramento.
- Cada zona tem um SSR de 40 A com dissipador, um controlador PID e um termopar K, além de um contator geral e do termostato de segurança.
- Se um dia a rede passar a trifásica, dá para religar as resistências em 3 grupos e subir para cerca de 10 kW.

### Por que a câmara de 700 mm funciona (contas)
- Densidade de potência dos fornos de referência:
  - EDGAT47: 3,7 kW em 0,14 m², cerca de 26 kW/m²
  - EDGAT63: 6,6 kW em 0,33 m², cerca de 20 kW/m²
  - DPZ6030EN: 14,2 kW em 0,43 m², cerca de 33 kW/m² (convecção, 350 °C)
- Nossa câmara de 0,35 m², com 25 a 28 kW/m², dá **9 a 10 kW**.
- Produção com pizza de 30 cm (espaçamento de cerca de 330 mm), uma fila:
  - 4 min de forno: 175 mm/min, cerca de **32 pizzas por hora**
  - 5 min de forno: 140 mm/min, cerca de **25 pizzas por hora**
  - Com pizzas de 20 cm, duas lado a lado, cerca de 60 a 70 por hora.

## O que 500 mm permite
- Uma pizza de até **45 cm (18")**, ou **duas pizzas de 20 a 22 cm lado a lado**.
- Para pizzas de 30 a 35 cm sobra margem nas laterais, e a assadura fica mais uniforme nas bordas.

## O que 500 mm exige: potência e alimentação

| Referência | Esteira | Câmara | Potência | Aquecimento |
|---|---|---|---|---|
| GGM EDGAT47 | 254 mm | 550 mm | 3,7 kW, monofásico | radiante, tubular |
| GGM EDGAT63 | 415 mm | 785 mm | 6,6 kW, trifásico | radiante, tubular |
| GGM DPZ6030EN | 500 mm | 850 mm | 11,5 a 14,2 kW, trifásico | convecção forçada |

- Estimativa para a nossa esteira de 500 mm com câmara de cerca de 800 mm: **cerca de 9 a 10 kW** no sistema radiante, ou **12 a 14 kW** no sistema de convecção.
- **Isso exige rede trifásica** (380 V 3N, ou 220 V trifásica). Em 220 V monofásico seriam 45 a 60 A, o que não é viável.

## Duas formas de aquecer

| | **A) Radiante, tubular** (como o EDGAT) | **B) Convecção forçada** (como o DPZ) |
|---|---|---|
| Como funciona | resistências tubulares em cima e embaixo, irradiando direto na pizza | resistências aquecem o ar, e um ventilador o sopra por difusores perfurados |
| Dificuldade de fabricar | **baixa** | alta (turbina, dutos, difusores, vedação) |
| Custo | menor | maior |
| Temperatura | 300 a 350 °C, com bom isolamento | até 350 °C |
| Uniformidade e produção | boa | **excelente**, é o padrão das redes de pizzaria |
| Peso | cerca de 70 a 90 kg | cerca de 180 kg |

**Recomendação:** fazer a v1 com o **sistema radiante (A)** e uma esteira de 500 mm. É mais simples, permite validar a estrutura, a esteira e o controle, e funciona bem. A convecção fica para a v2.

## Esboço das medidas da v1 (a confirmar)
| Item | Proposta |
|---|---|
| Largura da esteira | 500 mm (tela com cerca de 520 mm) |
| Comprimento da câmara | 700 a 800 mm |
| Bandejas de entrada e saída | cerca de 300 mm cada |
| Comprimento total | cerca de 1400 a 1500 mm |
| Largura externa | cerca de 720 a 780 mm (inclui caixa de comando lateral) |
| Altura da abertura | 50 a 100 mm, regulável |
| Resistências | cerca de 16 a 20 tubulares, atravessando a esteira (metade em cima, metade embaixo), 2 ou 3 zonas |
| Controle | PID com termopar K por zona, ou PT1000 |
| Esteira | motor de passo com driver, tempo de 1 a 15 min, sentido reversível |
| Alimentação | 380 V 3N ou 220 V trifásica, resistências divididas entre as fases |

## Alimentação: a rede do usuário é de 220 V (19/12/2026)

Falta confirmar se ela é **monofásica/bifásica** ou **trifásica**. Para descobrir, conte os polos do disjuntor geral: 2 polos indica bifásico, 3 polos indica trifásico.

| Cenário | Potência máxima razoável | Corrente | Instalação |
|---|---|---|---|
| **220 V entre 2 fases (bifásico/monofásico)** | **cerca de 7 a 8 kW** | 32 a 36 A | circuito exclusivo, disjuntor de 40 A, cabo de 6 mm² (como um chuveiro de 7.500 W) |
| **220 V trifásico** | 9 a 10 kW, ou mais | cerca de 26 A por fase | disjuntor tripolar de 32 A, cabo de 4 a 6 mm² |

No cenário monofásico, com 7 a 8 kW na câmara de 500 × 700 mm (cerca de 21 kW/m², parecido com o EDGAT63), o forno funciona. O aquecimento é mais lento e a pizza de 30 cm leva uns 5 a 6 minutos, o que dá cerca de **20 a 25 pizzas por hora**.

## Decisões pendentes
- [x] A rede de 220 V tem 2 ou 3 fases? **Resposta: 2 fases.**
- [ ] Aquecimento: A (radiante) ou B (convecção)?
- [ ] Controle de temperatura: botões EGO ou PID com display?
- [ ] Temperatura máxima desejada (sugestão: 350 °C)
- [ ] Tamanho de pizza principal (35 cm? 40 cm?)
