# Balanço Mini Jesus — v5 PLA

Versão para **PLA**, com o cabide trocado por uma **argola** e os **pinos das laterais reforçados**.
As mudanças em relação às versões anteriores estão no [CHANGELOG](../CHANGELOG.md).

## O que mudou da v4 para a v5
| | v4 | v5 PLA |
|---|---|---|
| **Cabide (06)** | gancho em C para a haste do retrovisor (Ø 11,4) | **argola** para cordão ou fita, em 2 versões: furo de frente para trás ou furo no sentido da barra. Serve em qualquer carro. |
| **Pinos das laterais (03/04)** | Ø 2,0, colar Ø 2,0–2,6 | **Ø 3,2** (cerca de 4× mais rígido), colar Ø 4,4 com base alargada e **placa maciça** na lateral em volta de cada pino |
| Altura do pino na lateral | 1,2 mm do topo | 3,2 mm do topo (para caber a placa) |
| Distância entre os pinos | 14,0 | 10,8 (a base mais larga precisa ficar dentro da lateral) |
| **Alças (05)** | fita 2,0 × 1,4 · anel Ø 5,2 · furo Ø 2,4 | fita **2,6 × 1,6** · anel **Ø 6,8** · furo **Ø 3,5** · boca 2,7 |
| Pinos do cabide | Ø 2,0 · cabide 3,4 de espessura | Ø 3,2 · cabide **5,0** de espessura |
| Assento, encosto e berço do Mini Jesus | — | iguais |

Comprimento das alças: continua **62 mm** (padrão) ou **82 mm** no total, ponta a ponta.

## Dois cabides com argola (escolha um)
| Arquivo | Furo | O cordão passa | Altura da peça na mesa |
|---|---|---|---|
| `06_cabide_argola_frente.stl` (= `06_cabide.stl`) | oblongo 10 × 5 mm, atravessa de frente para trás | da frente para trás | 5,0 mm |
| `06_cabide_argola_lateral.stl` | oblongo 9 × 5 mm, no **mesmo sentido da barra** (túnel de 6 mm) | da esquerda para a direita | 9,8 mm |

As duas ficam no centro da barra, então o balanço pendura reto. Elas imprimem deitadas e sem suporte; o furo da lateral tem só uma ponte de 4 mm no teto.
Compare as duas em `preview/14_cabides_argola.png`.

## Imprimir: `balanco_mesa_unica_v5_PLA.3mf`
Uma mesa para a **Bambu Lab A1** com 14 peças: banco completo, **os 2 cabides** (argola de frente e argola lateral), 4 alças de 62 mm e 4 de 82 mm. São ≈ 13 g de PLA. Imagem: `preview/13_mesa_unica.png`.
Se a cliente já tiver escolhido a alça ou o cabide, apague as peças que não vai usar antes de fatiar.

### Ajustes de PLA (Bambu Studio)
- Bico 0,4 · camada **0,12 mm** (os pinos ficam mais lisos e fortes) · **4 paredes** · preenchimento 100%.
- Sem suporte, sem brim. Mesa texturizada ou lisa com cola bastão.
- Temperatura do PLA de 215 a 220 °C (camadas mais coladas), ventilador normal.
- **Pinos:** eles saem em pé, com a cabeça para cima. É a parte mais delicada, por isso ficaram mais grossos e com placa de reforço. Na hora de encaixar a alça, apoie a lateral na mesa e empurre o anel pelo lado, sem alavancar o pino.

### Cuidado com o calor
PLA amolece a partir de ~55 °C. Dentro de um carro fechado ao sol passa disso, e o balanço e o Mini Jesus podem entortar. Use para-sol ou tire do carro em dias de sol forte.

## Montagem
1. **Encosto** nos 2 rasgos de trás do assento, até estalar.
2. **Laterais** nos rasgos dos lados, pinos para fora e **pino de colar curto na frente**. Pressione até estalar.
3. **Alças**: o anel de baixo no canal do pino da lateral, o de cima no pino do cabide. A da frente vai no canal mais perto da barra; a de trás, no canal da ponta.
4. **Mini Jesus**: de cima, no berço, com as canelas para fora da borda da frente.
5. **Retrovisor**: passe um cordão (até Ø 4 mm), fio encerado, fita de cetim ou elástico pela argola e amarre na haste do retrovisor. A fita pode ter até 10 mm de largura na argola de frente e até 9 mm na lateral.
   - Com o cordão curto (2 a 4 cm), o balanço fica mais firme. Com cordão mais longo, balança mais devagar e mais para os lados.
   - Deixe espaço para ele não bater no para-brisa ao frear.

## Testes virtuais (`RELATORIO_TESTES.md`): **aprovado com as duas alças**
- As 9 peças não colidem entre si nem com o Mini Jesus. Todas as malhas são estanques.
- Os encaixes em seta travam e o Mini Jesus entra de cima e fica preso (folga de 0,23 a 0,35 mm).
- A alça gira solta no pino de Ø 3,2 (folga 0,15 mm) e não sai de lado.
- O balanço gira até 180° nos pinos do cabide sem bater, e fica nivelado (0,2°).
- Nas duas argolas passa um cordão de Ø 4 mm. Sem dobrar, passa fita de 9,6 mm na de frente e de 8,6 mm na lateral. A montagem completa foi testada com os dois cabides: 0 colisões.
- Imagens: `preview/11_teste_encaixe.png`, `12_teste_balanco_alca62.png`, `12_teste_balanco_alca82.png`.

## Arquivos desta pasta
- `balanco_mesa_unica_v5_PLA.3mf` (na raiz do repositório): a mesa pronta para imprimir.
- `stl/`, `step/`: as peças soltas. `05_alca_62mm` e `05_alca_82mm` são as alças; `05_alca` é uma cópia da de 62.
- `docs/prancha_medidas.pdf` (A3, 2 folhas) e `preview/`: medidas e imagens.
- `balanco_cad.py`: modelo com os parâmetros no topo. Medidas da argola de frente: `EYE_W`, `EYE_H`, `EYE_WALL`; da lateral: `EYE2_L`, `EYE2_S`, `EYE2_LEN`; do pino: `PIN_R`, `PIN_STAND_R`.
- `testes_encaixe_e_balanco.py` (rode com `BALANCO_ALCA=82` para a alça longa), `mesa_unica.py`, `render_previews.py`, `prancha_medidas.py`, `corte_lateral.py`, `com_check.py`, `check_assembly.py`.
- O boneco usado nos testes é lido de `stl/Base do banco com o Mini Jesus.3mf`. Esse arquivo **não vem no repositório** (o modelo é de outro autor); veja o README.
