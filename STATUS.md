# Onde paramos

**[v4.8.6 para Windows](https://github.com/ViniciusNoetzold/GardenFight/releases/tag/v4.8.6)** • [jogar.bat](AtaqueAHorta/jogar.bat)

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
