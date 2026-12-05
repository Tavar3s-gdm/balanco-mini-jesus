# Relatório de testes virtuais — Balanço Mini Jesus v5 (PLA)

Duas opções de alça testadas: **62 mm** (seções 1 a 6) e **82 mm** (seção 7). Dois cabides testados: **argola de frente** e **argola lateral** (seção 6). As outras peças são as mesmas.

Testes feitos no computador com os STL finais montados na posição real (interseção de sólidos com manifold3d). Folgas em mm. Não substituem uma impressão de teste: mostram que a geometria fecha.

**Resultado geral: APROVADO**  ·  0 colisões · boneco entra de cima · encaixes travam · balança até 180° sem bater

## 0. Malhas (STL) prontas para o fatiador

| Peça | Estanque | Arestas não-manifold | Volume (mm³) |
|---|---|---|---|
| 01_assento | sim | 0 | 1579,2 |
| 02_encosto | sim | 0 | 1841,8 |
| 03_lateral_dir | sim | 0 | 725,5 |
| 04_lateral_esq | sim | 0 | 725,5 |
| 05_alca_62mm | sim | 0 | 272,3 |
| 05_alca_82mm | sim | 0 | 355,5 |
| 06_cabide_argola_frente | sim | 0 | 1519,9 |
| 06_cabide_argola_lateral | sim | 0 | 1639,5 |

## 1. Montagem parada — alguma peça entra na outra?

- Pares de peças testados: 36. Colisões: **0**.
- Mini Jesus contra todas as peças: colisões **0**.

## 2. Encaixes em seta (encosto e laterais no assento)

Teste: com a peça montada, ela é puxada para cima de 0,1 em 0,1 mm. Se bater logo, a farpa está travando por baixo do assento (bom).

| Peça | Sobe livre até | Trava (bate) | Interferência máx. ao passar (mm³) | Sai livre depois de |
|---|---|---|---|---|
| encosto | 0,2 mm (folga) | sim | 0,25 (em 0,7 mm) | 2,5 mm |
| lateral_dir | 0,2 mm (folga) | sim | 0,25 (em 0,8 mm) | 3,7 mm |
| lateral_esq | 0,2 mm (folga) | sim | 0,25 (em 0,8 mm) | 3,7 mm |

- Farpa 4,0 mm em rasgo de 3,5 mm: aperto de 0,25 mm por lado (0,50 no total). A fenda de 0,8 mm deixa a seta fechar até 0,8 mm, ou seja, 1,6× o necessário. **Passa sem quebrar.**
- Corpo do encaixe 3,2 mm no rasgo de 3,5: folga 0,15 mm por lado; espessura 2,0 no rasgo de 2,2: folga 0,10 por lado.

## 3. Alças nos pinos (anel em C)

- Furo do anel Ø3,5 no pino Ø3,2: folga 0,15 mm em volta, então **gira livre** (é a dobradiça do balanço).
- Boca do anel 2,7 mm para pino de 3,2: precisa abrir 0,5 mm para entrar, então **estala** e não cai sozinha.
- Canal do pino 2,0 mm para fita de 1,6: folga 0,4 mm; cabeça Ø4,8 > furo Ø3,5, então a alça **não sai de lado**.

- Alça girando ±20° no pino de baixo: sem toque na lateral.

## 4. Mini Jesus no berço

- **Entrada de cima:** o boneco desce de 15 mm até sentar, de 0,25 em 0,25 mm. Não bate em nada no caminho → entra reto, sem forçar.
- **Quanto ele se mexe depois de sentado** (folga até encostar em alguma peça):

  - frente (−y): 0,35 mm
  - trás (+y): 0,23 mm
  - esquerda (−x): 0,23 mm
  - direita (+x): 0,24 mm
  - para baixo: 0,01 mm
  - torcer (girar no lugar): 1,5° para um lado, 2,0° para o outro
  - para cima: livre (o boneco sai puxando para cima; é assim que ele entra)

## 5. Teste de balanço

### Para frente e para trás (gira nos pinos do cabide)
- Alça de 62 mm: pino do cabide a 72,0 mm do fundo do assento; altura total ≈ 88,8 mm.
- Corpo que balança (banco + 4 alças + Mini Jesus): 13,1 g (PETG; boneco estimado com 65% da massa sólida).
- Centro de massa 54,3 mm abaixo do pino. Parado, inclina **+0,2°**, ou seja, fica nivelado.
- Ângulo livre: **gira 180° para os dois lados sem nada bater no cabide** (as alças passam por fora da barra).
- Período: 0,49 s, ou 2,0 balanços por segundo.

| Situação no carro | Inclinação parada | Pico ao dar o tranco (até 2×) | Bate no cabide? |
|---|---|---|---|
| Acelerar normal (0,2 g) | 11° | 23° | não |
| Frear normal (0,3 g) | 17° | 33° | não |
| Frear forte (0,6 g) | 31° | 62° | não |
| Frenagem de emergência (0,9 g) | 42° | 84° | não |

### Para os lados (gira na argola, pendurado no cordão/fita)
- Centro de massa 56,2 mm abaixo da argola (sem contar o cordão). Período 0,53 s ou mais, conforme o cordão.
- Nada do balanço fica entre a argola e o banco, então **não há batida interna**. O limite é o próprio carro: para-brisa e console. Com cordão comprido ele balança mais devagar.
- Curva normal (0,3 g): 17°; curva forte (0,6 g): 31°.

### O Mini Jesus cai do banco quando balança?
- Num pêndulo, a força que o boneco sente aponta sempre do pino para o assento (o 'para baixo' acompanha o balanço). Por isso ele fica apertado no berço mesmo inclinado. A força para fora do assento só aparece em solavanco vertical (lombada ou buraco) maior que 1 g. Aí o berço segura para os lados, mas não para cima: use um pingo de massa adesiva removível se o seu caminho tiver muita lombada.

## 6. Argola do cabide (para cordão ou fita)

- **06_cabide_argola_frente**: furo 10 × 5 mm de frente para trás (cordão passa da frente para trás). Cordão Ø4 passa: sim. Fita de 9,6 mm passa sem dobrar: sim.
- **06_cabide_argola_lateral**: furo 9 × 5 mm no sentido da barra (cordão passa da esquerda para a direita). Cordão Ø4 passa: sim. Fita de 8,6 mm passa sem dobrar: sim.
- As duas ficam no centro da barra, então o balanço pendura reto. O cordão ou a fita é amarrado no retrovisor.
- Não têm trava que precise dobrar: **nada flexiona, bom para PLA**.
- Montagem testada (colisões e balanço) com o cabide **frente**.

---

## 7. Mesma montagem com a alça de 82 mm

Colisões, encaixes, berço e argolas: **iguais à alça de 62 mm**. O que muda é o balanço:



#### Para frente e para trás (gira nos pinos do cabide)
- Alça de 82 mm: pino do cabide a 92,1 mm do fundo do assento; altura total ≈ 108,9 mm.
- Corpo que balança (banco + 4 alças + Mini Jesus): 13,5 g (PETG; boneco estimado com 65% da massa sólida).
- Centro de massa 72,2 mm abaixo do pino. Parado, inclina **+0,2°**, ou seja, fica nivelado.
- Ângulo livre: **gira 180° para os dois lados sem nada bater no cabide** (as alças passam por fora da barra).
- Período: 0,56 s, ou 1,8 balanços por segundo.

| Situação no carro | Inclinação parada | Pico ao dar o tranco (até 2×) | Bate no cabide? |
|---|---|---|---|
| Acelerar normal (0,2 g) | 11° | 23° | não |
| Frear normal (0,3 g) | 17° | 33° | não |
| Frear forte (0,6 g) | 31° | 62° | não |
| Frenagem de emergência (0,9 g) | 42° | 84° | não |

#### Para os lados (gira na argola, pendurado no cordão/fita)
- Centro de massa 72,0 mm abaixo da argola (sem contar o cordão). Período 0,59 s ou mais, conforme o cordão.
- Nada do balanço fica entre a argola e o banco, então **não há batida interna**. O limite é o próprio carro: para-brisa e console. Com cordão comprido ele balança mais devagar.
- Curva normal (0,3 g): 17°; curva forte (0,6 g): 31°.

#### O Mini Jesus cai do banco quando balança?
- Num pêndulo, a força que o boneco sente aponta sempre do pino para o assento (o 'para baixo' acompanha o balanço). Por isso ele fica apertado no berço mesmo inclinado. A força para fora do assento só aparece em solavanco vertical (lombada ou buraco) maior que 1 g. Aí o berço segura para os lados, mas não para cima: use um pingo de massa adesiva removível se o seu caminho tiver muita lombada.

