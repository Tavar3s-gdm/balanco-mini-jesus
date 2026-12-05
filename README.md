# Balanço Mini Jesus — enfeite de retrovisor impresso em 3D

Um banquinho de balanço para pendurar no **retrovisor interno do carro**. Ele foi desenhado sob medida para um **Mini Jesus de 5 cm** já impresso, e o boneco encaixa num berço no assento. Com o carro andando, ele balança para frente e para trás ao acelerar e frear, e para os lados nas curvas.

Todas as peças imprimem deitadas, **sem suporte e sem cola**, em PLA, numa **Bambu Lab A1** (mesa de 256 × 256 mm). Encosto e laterais encaixam por pressão com setas que estalam, e as alças têm anéis em C que estalam nos pinos.

<p align="center">
  <img src="fotos/01_frente_de_cima.jpg" alt="Balanço impresso com o Mini Jesus" width="420">
  &nbsp;
  <img src="fotos/balanco_girando.gif" alt="Balanço girando na base" width="236">
</p>

<p align="center"><em>Impresso a partir da <a href="balanco_mesa_unica_v5_PLA.3mf"><code>balanco_mesa_unica_v5_PLA.3mf</code></a>, em PLA preto. <a href="fotos/balanco_girando.mp4">Vídeo completo (MP4)</a></em></p>

> O modelo do boneco **não** faz parte deste repositório (veja [Créditos](#créditos)).

---

## Destaques

- **Berço de encaixe** gerado da malha real do boneco: borda de 3 mm com o formato do quadril e folga de 0,25 mm. O boneco entra por cima e não escorrega para os lados.
- **Banco sob medida:** a borda da frente fica logo atrás das canelas e o encosto fica 1 mm atrás das costas. As pernas ficam penduradas, como num balanço de verdade.
- **Nivelado:** os pinos das alças ficam em cima do centro de massa do banco com o boneco. Parado, ele inclina só 0,2°.
- **Pinos reforçados para PLA:** Ø 3,2 mm, com colar, base alargada e placa maciça na lateral.
- **Duas opções de alça:** 62 mm ou 82 mm, trocáveis sem mexer em mais nada.
- **Dois cabides com argola** para amarrar com cordão ou fita, o que serve em qualquer carro.
- **Testado no computador:** colisões, encaixes, entrada do boneco e balanço até 180° (veja o [relatório](docs/RELATORIO_TESTES.md)).

## Fotos da peça impressa

| | | |
|---|---|---|
| ![Frente](fotos/02_frente.jpg) | ![Frente, argola](fotos/03_frente_argola.jpg) | ![Três quartos](fotos/04_tres_quartos_a.jpg) |
| ![Três quartos](fotos/05_tres_quartos_b.jpg) | ![Três quartos](fotos/06_tres_quartos_c.jpg) | ![Três quartos](fotos/07_tres_quartos_d.jpg) |

Impresso na Bambu Lab A1 em PLA, direto da mesa única [`balanco_mesa_unica_v5_PLA.3mf`](balanco_mesa_unica_v5_PLA.3mf), sem suporte e sem cola. O Mini Jesus fica firme no berço, com as pernas penduradas na frente, e o cabide de argola está em cima.

## Galeria do modelo 3D

![Balanço montado com o Mini Jesus (renderização)](preview/01_hero.png)

| | |
|---|---|
| ![Vista explodida](preview/02_explodida.png) | ![Mesa única](preview/13_mesa_unica.png) |
| **Vista explodida:** 6 tipos de peça | **Mesa única** para a Bambu A1: 14 peças, ~13 g de PLA |
| ![Berço de encaixe](preview/09_berco_encaixe.png) | ![Corte lateral](preview/10_corte_lateral_encosto.png) |
| **Berço de encaixe** no assento | **Corte lateral:** onde o boneco encosta |
| ![Cabides](preview/14_cabides_argola.png) | ![Sem boneco](preview/07_sem_boneco.png) |
| **Dois cabides:** argola de frente ou lateral | Banco montado, sem o boneco |
| ![Teste de balanço 62 mm](preview/12_teste_balanco_alca62.png) | ![Teste de encaixe](preview/11_teste_encaixe.png) |
| **Teste de balanço** (alça 62 mm), de −90° a +90° | **Teste de encaixe:** o boneco entra de cima |

Vistas técnicas: [frente](preview/06_frente.png) · [lado](preview/05_lateral.png) · [topo](preview/04_topo.png) · [layout de impressão](preview/03_layout_impressao.png) · [prancha de medidas (PDF A3)](docs/prancha_medidas.pdf)

---

## Peças

| Arquivo | Qtd | Medida (mm) | PLA (g) | Observação |
|---|---|---|---|---|
| `stl/01_assento.stl` | 1 | 40 × 19 × 6,3 | 1,96 | ripas + berço do Mini Jesus + 6 rasgos de encaixe |
| `stl/02_encosto.stl` | 1 | 34,2 × 41,3 × 2,0 | 2,28 | grade com 8 ripas e 2 setas de encaixe |
| `stl/03_lateral_dir.stl` | 1 | 19 × 21,5 × 9,2 | 0,90 | grade + 2 setas + 2 pinos reforçados |
| `stl/04_lateral_esq.stl` | 1 | idem, espelhada | 0,90 | |
| `stl/05_alca_62mm.stl` **ou** `stl/05_alca_82mm.stl` | 4 | 62 (ou 82) × 6,5 × 1,6 | 0,34 / 0,44 | anel em C nas duas pontas |
| `stl/06_cabide_argola_frente.stl` **ou** `stl/06_cabide_argola_lateral.stl` | 1 | 51,6 × 14,2 × 5,0 / 51,6 × 17,8 × 9,8 | 1,89 / 2,03 | barra + 2 pinos + argola |
| **Total (9 peças)** | | | **≈ 9,3 g** | 100% sólido |

`05_alca.stl` e `06_cabide.stl` são cópias da alça de 62 mm e do cabide de argola de frente, mantidas pelos nomes antigos. Os mesmos modelos estão em `step/` (STEP), para abrir em qualquer CAD.

### Alça de 62 ou 82 mm

| | 62 mm | 82 mm |
|---|---|---|
| Altura do balanço | ≈ 84 mm | ≈ 104 mm |
| Ritmo (frente/trás) | 2,0 balanços/s | 1,8 balanços/s |
| Inclinação parado | 0,2° | 0,2° |

### Cabide: argola de frente ou lateral

| | Argola de frente | Argola lateral |
|---|---|---|
| Furo | 10 × 5 mm, atravessa de frente para trás | 9 × 5 mm, no sentido da barra |
| Cordão passa | da frente para trás | da esquerda para a direita |
| Cordão / fita | Ø 4 mm / até 9,6 mm | Ø 4 mm / até 8,6 mm |

---

## Como imprimir

O jeito mais rápido é abrir **[`balanco_mesa_unica_v5_PLA.3mf`](balanco_mesa_unica_v5_PLA.3mf)** no Bambu Studio. São 14 peças já deitadas na mesa: o banco, os 2 cabides e as 4 alças de cada tamanho. Antes de fatiar, apague o cabide e as alças que não for usar.

Configuração usada para **PLA**:

- bico 0,4 · camada **0,12 mm** · **4 paredes** · preenchimento **100%**
- bico entre 215 e 220 °C · sem suporte · sem brim
- assento com o berço para cima; laterais com os pinos para cima

> ⚠️ **Calor:** o PLA amolece a partir de ~55 °C, e um carro fechado ao sol passa disso. Use para-sol ou tire o balanço do carro nos dias quentes. Para uso contínuo, imprima em **PETG** ou **ASA** (as medidas são as mesmas).

## Montagem (sem cola)

1. **Encosto:** empurre as 2 setas pelos 2 rasgos de trás do assento até estalar.
2. **Laterais:** encaixe nos rasgos dos lados, com os pinos para fora e o **pino de colar curto na frente**.
3. **Alças:** 2 de cada lado. O anel de baixo vai no canal do pino da lateral e o de cima no pino do cabide. A alça da frente usa o canal mais perto da barra; a de trás, o canal da ponta.
4. **Mini Jesus:** encaixe de cima no berço, com as canelas para fora da borda da frente.
5. **Retrovisor:** passe um cordão, fio encerado, fita ou elástico pela argola e amarre na haste do retrovisor. Deixe espaço para ele não bater no para-brisa ao frear.

O passo a passo completo está no [guia de impressão](docs/PRINT_GUIDE.md).

## Testes virtuais

O script [`testes_encaixe_e_balanco.py`](testes_encaixe_e_balanco.py) monta os STL finais na posição real e mede colisões por interseção de sólidos ([manifold3d](https://github.com/elalish/manifold)). Resultado: **aprovado com as duas alças e os dois cabides.**

| Teste | Resultado |
|---|---|
| Malhas estanques, sem arestas defeituosas | 8 de 8 STL |
| Colisões entre as 9 peças e o boneco | 0 |
| Setas de encaixe | travam por baixo do assento (sobem só 0,2 mm) |
| Boneco no berço | entra de cima sem bater; depois mexe só 0,23 a 0,35 mm |
| Alça no pino | gira solta (folga de 0,15 mm), estala para entrar, não sai de lado |
| Balanço frente/trás | 180° para os dois lados sem bater no cabide |
| Frenagem de emergência (0,9 g) | pico de ~84°, sem batida |
| Argolas | passa cordão de Ø 4 mm e fita de até 9,6 / 8,6 mm sem dobrar |

Os detalhes estão em [docs/RELATORIO_TESTES.md](docs/RELATORIO_TESTES.md). São testes de geometria: uma impressão de teste continua sendo a validação final.

---

## Regenerar o modelo (Python + CadQuery)

O modelo é paramétrico: todas as medidas estão no topo de [`balanco_cad.py`](balanco_cad.py).

```bash
pip install -r requirements.txt
python balanco_cad.py                    # gera stl/ e step/
python testes_encaixe_e_balanco.py       # testes (BALANCO_ALCA=82 para a alça longa)
python mesa_unica.py                     # gera a mesa 3MF
python render_previews.py                # imagens em preview/
python prancha_medidas.py                # prancha de medidas (PDF)
```

O berço do assento é calculado a partir da malha do boneco, então o `balanco_cad.py` precisa do modelo do Mini Jesus em **`stl/Base do banco com o Mini Jesus.3mf`**. Esse arquivo **não está no repositório**, porque o modelo é de outro autor (veja [Créditos](#créditos)). Coloque o seu ali, com o boneco em pé e 5 cm de altura. Se o seu boneco for outro, confira as medidas `FIG_SIT_Z`, `FIG_LEG_Y` e `FIG_COM_X` em `balanco_cad.py`.

Parâmetros úteis:

| Parâmetro | O que muda |
|---|---|
| `STRAP_OPTIONS` | comprimentos de alça gerados (62, 82) |
| `CRADLE_CLR` | folga do berço (0,25); suba para 0,35 se o boneco ficar apertado |
| `PIN_R`, `PIN_STAND_R` | grossura dos pinos |
| `EYE_W`, `EYE_H` / `EYE2_L`, `EYE2_S` | furo da argola de frente / lateral |
| `TAB_HD` | aperto das setas de encaixe |

## Estrutura

```
balanco_mesa_unica_v5_PLA.3mf   mesa pronta para a Bambu A1
stl/  step/                     peças soltas
fotos/                          fotos e vídeo da peça impressa
preview/                        renderizações do modelo
docs/                           guia de impressão, relatório de testes, prancha de medidas (PDF)
balanco_cad.py                  modelo paramétrico (CadQuery)
testes_encaixe_e_balanco.py     testes de encaixe e de balanço
mesa_unica.py                   monta a mesa 3MF
render_previews.py  corte_lateral.py  prancha_medidas.py   imagens e prancha
check_assembly.py  com_check.py  colisões e centro de massa
```

## Histórico de versões

Veja [CHANGELOG.md](CHANGELOG.md). Resumo: a **v3** foi o banco genérico; a **v4** foi feita sob medida para o Mini Jesus, com berço e alças de 62/82 mm; a **v5** é para PLA, com pinos reforçados e cabide de argola em duas versões.

## Créditos

- Projeto do balanço, modelo paramétrico, testes e documentação: **[Tavar3s-gdm](https://github.com/Tavar3s-gdm)**, com a ajuda do Claude (Anthropic).
- **Mini Jesus** (boneco de 5 cm): modelo de outro criador, *"MiniJesusOtimizado"* (micla 3d). Ele **não está incluído** aqui. Obtenha o modelo na fonte original e respeite a licença do autor.
- Inspiração: vídeo de um balancinho de retrovisor com um Mini Jesus.
