# Onde paramos

**[v4.9.0 para Windows](https://github.com/ViniciusNoetzold/GardenFight/releases/tag/v4.9.0)** • [jogar.bat](AtaqueAHorta/jogar.bat)

**4.9.0** • História → Vila → Praça → M. O Milharal usa [cornfield.py](AtaqueAHorta/cornfield.py) e [corn_view.py](AtaqueAHorta/corn_view.py). A regressão simulou as seis ordens de coleta com mira automática em 27,8 a 32,5 segundos. O teste do executável com --check-village passou. Próxima tarefa sugerida: avaliar mira, dificuldade e câmera com jogadores e controle físico antes de expandir a perspectiva para outras fases.

### Histórico local

**Vila 2,5D em teste local** • Abra [jogar.bat](AtaqueAHorta/jogar.bat) e use História → Mapa → V. No exterior, caminhe com WASD ou analógico, clique no chão ou no minimapa para traçar uma rota. As setas laterais procuram a casa vizinha e Tab traça o caminho até o outro bairro. O desafio dos três sinos recomeça a cada visita. O interior mantém os controles da 4.8.9.

[depth_walk.py](AtaqueAHorta/depth_walk.py) concentra projeção, câmera, colisões e rotas em células. [village_green.py](AtaqueAHorta/village_green.py) define as duas margens. A regressão isolada passou com [check_depth.py](AtaqueAHorta/check_depth.py). Falta testar o analógico físico e avaliar a velocidade em partida manual. Uma fase experimental de campanha pode reaproveitar o terreno com objetivos de exploração antes de introduzir combate em profundidade.

**4.8.9 local** • História → Mapa → Vila [V]. Use Tab para alternar entre Praça e Alameda. Ao chegar, use Visitar [E ou R3] para entrar. Enter mantém a interação de rua. Dentro da casa, use setas ou clique para caminhar, Enter para interagir, E para mudar de turno e Esc para sair. Durante uma melodia, Esc interrompe o ensaio.

[check_rooms.py](AtaqueAHorta/check_rooms.py) cobre os oito pedidos, retomada, troca de turno, melodias e pistas por progresso. A regressão da campanha passou em perfil isolado. Após ajustar as bancadas, o teste da Vila foi repetido. Falta conferir o ritmo das tarefas e o volume dos sinos em partida manual com controle físico.

**4.8.8 local** • Abra [jogar.bat](AtaqueAHorta/jogar.bat). As reações ficam em [dialogue_acting.py](AtaqueAHorta/dialogue_acting.py), a encenação em [dialogue_stage.py](AtaqueAHorta/dialogue_stage.py) e os dois horários da cozinha em [dialogue_kitchen.py](AtaqueAHorta/dialogue_kitchen.py). As 360 falas das 54 cenas foram renderizadas em teste isolado. A verificação check_acting inclui as 24 falas das ilhas. Falta avaliar o ritmo em uma partida manual, com áudio e troca rápida de falas.

**4.8.7 local** • A câmera das travessias compõe a paisagem em [main.py](AtaqueAHorta/main.py). As faixas de paralaxe ficam em [living_garden.py](AtaqueAHorta/living_garden.py). O teste check_scenery percorre oito cenários em três níveis de zoom. Próxima revisão presencial com controle, em especial o contraste dos avisos sob tempestade e durante a fúria.

**Em teste pelo jogar.bat** • [Caixa de diálogo](AtaqueAHorta/dialogue_card.py), revisão de falas, pistas nas travessias e custos das escolhas. O executável continua na versão 4.8.6.

### Comparação dos acampamentos

Simulação da primeira travessia de onda com mapa 487, 60 quadros por segundo, quatro vidas iniciais de cinco, mira programada, saltos e paradas ao enfrentar patrulhas. O relógio começa 100 unidades antes do trecho central. A cada chegada, as duas opções partem do mesmo checkpoint e seguem até a saída. Tempo em segundos de jogo, sem tempo de leitura.

| Mundo | Ampulheta Verde | Tempo total | Vidas sem descanso | Vidas com descanso |
| --- | --- | --- | --- | --- |
| 1 | Sem | 15,12 | 3 | 4 |
| 1 | Nível 5 | 12,72 | 4 | 5 |
| 3 | Sem | 19,72 | 2 | 3 |
| 3 | Nível 5 | 15,83 | 3 | 4 |
| 6 | Sem | 44,15 | 1 | 2 |
| 6 | Nível 5 | Derrota aos 25,38 | — | — |

O tempo foi igual com e sem descanso nas cinco chegadas. As tentativas independentes variaram mesmo com o mesmo terreno. Uma tentativa por combinação não mede a vantagem média da Ampulheta. Manter a cura e testar a terceira patrulha do mundo 6 com esquiva manual.

Os encontros das travessias longas estão em [trail_explore.py](AtaqueAHorta/trail_explore.py). O checkpoint guarda o evento e as ações em walkway.trail. [check_trail.py](AtaqueAHorta/check_trail.py) cobre os seis mundos. Próximo teste presencial em [melhorias.md](melhorias.md).

A galeria dos seis mundos fica em [world_trophies.py](AtaqueAHorta/world_trophies.py). O perfil guarda world_records e s_trail. Os eventos de [harvest_weather.py](AtaqueAHorta/harvest_weather.py) e as tentativas em andamento usam o checkpoint da campanha. A regressão inclui [check_world_trophies.py](AtaqueAHorta/check_world_trophies.py).

[island_show.py](AtaqueAHorta/island_show.py) controla as entradas, a ambientação e as vitórias com classificação. O perfil guarda a melhor letra por chefe em duel_ranks. As faixas ilha4 a ilha7 têm uma camada de fúria sincronizada.

Os quatro duelos alternam sequências de [island_duel.py](AtaqueAHorta/island_duel.py) e combate em [island_arena.py](AtaqueAHorta/island_arena.py). A regressão inclui [check_arena.py](AtaqueAHorta/check_arena.py) e os percursos de [check_journeys.py](AtaqueAHorta/check_journeys.py).

As oito aberturas e lembranças ficam em [island_stories.py](AtaqueAHorta/island_stories.py), os quatro novos duelos em [island_duel.py](AtaqueAHorta/island_duel.py). As partituras de [compose_islands.py](AtaqueAHorta/compose_islands.py) usam NumPy e FFmpeg só para gerar os OGG. O jogo lê os arquivos prontos em recursos.

O mapa de continuações fica em [continuations.py](AtaqueAHorta/continuations.py). A Vila, o reencontro e os recados ficam em [village.py](AtaqueAHorta/village.py) e [homecoming.py](AtaqueAHorta/homecoming.py). A arte do mapa fica em [after_atlas.py](AtaqueAHorta/after_atlas.py). Os 21 trechos da fita estão em [radio_room.py](AtaqueAHorta/radio_room.py), [journey_data.py](AtaqueAHorta/journey_data.py) e [journey_art.py](AtaqueAHorta/journey_art.py). Consulte as [medições e pendências](PROXIMAS_VERSOES.md) antes da próxima rodada de ajustes.

A regressão [check_campaign.py](AtaqueAHorta/check_campaign.py) inclui [check_homecoming.py](AtaqueAHorta/check_homecoming.py). Execute o primeiro com o Python da pasta .venv a partir de AtaqueAHorta. Os testes usam uma cópia temporária.

### Entregas anteriores

- **Passo 1 concluído.** As ondas e travessias dos mundos 1, 3 e 6 foram comparadas com duas builds. A onda 5 do Mundo 3 ainda merece uma sessão manual com uma build mais simples.
- **Passo 2 concluído.** Os perigos anunciados ganharam símbolos, sons e contagens. O HUD mostra as pragas restantes e o objetivo obrigatório.
- **Passo 3 concluído.** O mapa distingue a retomada da campanha e a retomada de um replay. Os testes cobrem ondas, travessias, expedições e chefes com checkpoints novos e legados.

- **Passo 4**. Oficina do K-7, filtro do bestiário, comparação inicial de relíquias e cartas da Vó Zu. A regressão em check_campaign.py reproduz uma derrota, três ensaios e a esquiva do mesmo perigo na campanha.

- **Passo 5**. Combate refinado. Na fase 3-3 com a skin clássica e semente 454, o dash seguido de repouso passou de 265,09 / 283,08 / 283,05 para 237,6 unidades a 30 / 60 / 120 FPS. A frenagem a 60 FPS passou de 12,52 para 5,89 unidades. O teste usa terreno plano e mede a partir da soltura da direção após 20 quadros de corrida.

- **Passo 6**. A Horta Viva. Seis sinos e fitas, vegetação por progresso, animais, clima, profundidade e percussão adaptativa. check_living testa os seis disparos, o perfil salvo, as cartas, os efeitos reduzidos e a percussão.

- **Passo 7**. O Lado B. Após os seis sinos, abra a Vila e pressione P. O teste check_descent cobre a entrada, o caminho pelas três galerias, a retomada, as transformações e o epílogo. O progresso fica em side_b no perfil.

## Próximo passo · Teste manual do pós-jogo

Veja [Próximas versões](PROXIMAS_VERSOES.md) para as medições do poço e da oficina. Verifique Extras [9] antes e depois da vitória, inclusive com um perfil antigo que já tenha o Pomar concluído.

Jogar a Mina das Vozes e a luta contra o Zelador com controle físico. Avaliar a duração das pontes, o contraste dos avisos e a recarga do eco antes de ajustar os tempos.
