# Changelog — Ataque à Horta

## Campanha v4.0.8 — O Defensor em movimento

- A corrida acompanha a distância percorrida, inclusive enquanto o Defensor atira.
- O salto tem uma pose no ponto mais alto. O Defensor dobra os joelhos ao pousar e freia depois da esquiva.
- Novas reações de descanso, recuperação após dano e coleta de itens. Durante o descanso e a subida de nível, os losangos mostram a evolução do personagem em grupos de três níveis, até cinco marcas.
- Cada skin tem um emblema em pixel art que acompanha a esquiva, a coleta e o especial. Desative as partículas para ocultar esses efeitos.
- O Defensor comemora a vitória antes do diálogo seguinte. As poses mantêm as áreas de dano e de coleta.

## Como jogar no Windows

Baixe **AtaqueAHorta.exe** ou extraia o ZIP em uma pasta com permissão de escrita. Para atualizar, feche o jogo e substitua somente o executável na pasta atual. Mantenha os arquivos de progresso no mesmo lugar. Confira os downloads pelo **SHA256SUMS.txt**.

## Campanha v4.0.7 — Pragas em movimento

- Os inimigos ganham animações de entrada, reações ao dano e uma breve queda quando são derrotados. Pulgões, mariposas, vespas e morcegos batem as asas.
- Os voadores mudam de ritmo conforme o bioma. Na Horta Ensolarada eles desaceleram para mirar. Na Horta Vulcânica aceleram depois do disparo.
- **Guardião** protege inimigos comuns próximos. Os vínculos azuis indicam quem recebe 25% menos dano. Ataques perfurantes e o especial ignoram a proteção.
- **Florido** começa a se curar ao chegar à metade da vida. Depois de 1,6 s em velocidade normal, recupera até 25% da vida máxima. Isso acontece uma única vez.
- O mergulho agora tem um alvo fixo. Saia do círculo marcado durante o aviso. A Formiga Explosiva mostra o raio da explosão antes de detonar.

## Como jogar no Windows

Baixe **AtaqueAHorta.exe** ou extraia o ZIP do Windows em uma pasta com permissão de escrita. Para atualizar, feche o jogo e substitua apenas o executável na pasta atual. Mantenha seus arquivos de progresso no mesmo lugar. O arquivo **SHA256SUMS.txt** permite verificar os dois downloads.

## Campanha v4.0.6 — Os sete mundos da horta

Esta edição segue a numeração da campanha e incorpora os recursos da edição Roguelike v5.2.0.

- Explore 21 fases em sete mundos, com rotas alternativas, progresso automático e 63 estrelas.
- Veja o sol baixar na fronteira, as gotas caírem na estufa e a iluminação mudar nas ruínas. O Canteiro Zero mistura memórias dos outros mundos.
- Enfrente seis mini-chefes, sete chefes da história e dois desafios opcionais.
- Acompanhe 46 cenas com reações do Defensor, chamadas do Rádio Cocoricó e 28 vozes sintetizadas.
- Ouça as trilhas de batalha ganharem uma segunda camada na fúria dos chefes. Nos diálogos, a música dá espaço às vozes e às pausas cômicas.

## Como jogar no Windows

Baixe **AtaqueAHorta.exe** ou extraia o ZIP do Windows para uma pasta com permissão de escrita. Abra o executável e escolha **História → Mapa de fases**. O pacote inclui as músicas e os gráficos.

Para atualizar, feche o jogo e faça uma cópia dos seus arquivos de progresso. Substitua somente o executável na pasta em que você já joga. O arquivo **SHA256SUMS.txt** permite conferir os downloads.

## v5.2.0 — Seletor de Mapa no Infinito, Zoom da Câmera, Texto Clean & Ctrl+V

### Novidades & Qualidade de Vida
- **Seletor de Mapa no Modo Infinito**: escolha qualquer um dos 6 mapas para jogar direto ou selecione **`ROTATIVO (5 ONDAS)`** para alternar automaticamente de bioma a cada 5 ondas.
- **Zoom da Câmera (`85%` a `140%`)** em **CONFIGURAÇÕES → GRÁFICOS & EFEITOS**: controle com ícone de **lupa** e botões `-` / `+` (clique no valor para resetar a `100%`), com câmera suave seguindo o herói e mira 360° 100% recalibrada para qualquer nível de zoom.
- **Modo de Textos de Combate (`COMPLETO` / `CLEAN`)** em **CONFIGURAÇÕES → ÁUDIO & ACESSIBILIDADE**: o modo **CLEAN** oculta spam de combos, esquivas e coletas, deixando apenas números de dano e alertas importantes de combate.
- **Suporte real a `Ctrl+V` (Windows 64-bit)**, `Ctrl+Backspace` e `Delete` nos campos de Nickname (no primeiro acesso e em Configurações).

---

## v5.1.0 — Easter Egg `ENTITY_0x00`, Menu Renovado & Qualidade Gráfica

### Novo Personagem Secreto (Easter Egg)
- **`ENTITY_0x00` (Stickman de Debug)**: personagem palito cercado por hitbox permanente, arma invisível (somente wireframe 360°), mira com hitbox e coordenadas `[x,y]` em tempo real, balas binárias (`0`/`1`), velocidade/dano/cadência elevados, **Glitch Teleport Dash (`TP::0xFF`)** com rastros RGB, erros flutuantes ao levar dano (`Err0`, `Bug`, `0101010`, `F4t4l`, `NULL_PTR`, `0xDEAD`, `SEGFAULT`) e Ultimate **`SYSTEM.KILL_ALL()`** que limpa a tela e elimina instantaneamente todos os inimigos e o Chefe ativo.
- Desbloqueado automaticamente ao obter **100% das 11 skins padrão + 100% dos 21 troféus** (não conta para o total de skins padrão).

### Interface, Gráficos & Polimento
- **Menu Principal redesenhado**: painel moderno com degradê escuro suave (sem listras), cantos arredondados, moldura dourada dupla e botões com brilho vítreo.
- **Qualidade Gráfica (`BAIXO` / `MÉDIO` / `ALTO` / `ULTRA`)** em Configurações: adiciona feixes de luz atmosférica (god rays), partículas ambientes em paralaxe, vinheta radial suave e bloom/glow luminoso no modo `ULTRA`.
- **Confirmação ao Voltar ao Menu na Pausa**: modal *"Tem certeza que deseja sair desta partida?"* (`SIM, VOLTAR` / `CANCELAR`) evitando saídas acidentais.
- **Novo Ícone Oficial** customizado em pixel art (medalhão dourado da Cenoura Furiosa) no executável, barra de tarefas e janela.
- **Correção da Vaquinha na Fase 1**: agora passeia apenas pelo pasto aberto entre as árvores, sem passar por cima da copa.

---

## v5.0.0 — Edição Definitiva Roguelike & Polimento AAA Indie

### Combate 360°, Game Feel & 11 Personagens Únicos
- **Mira Livre 360° (estilo Cuphead)** com **Linha de Mira opcional (`[L]`)** e **5 estilos animados de mira** selecionáveis no Guarda-Roupa (*Hotline Neon*, *Tática Dourada*, *Anel Arcano*, *Losango Real* e *Cruz Clássica*).
- **Armas visíveis apontando 360°** para todos os 11 personagens (incluindo **Duas Pistolas** simultâneas para o Xerife, Cajado Arcano, Ancinho Bumerangue, Facas de Arremesso, Lança de Gelo, Rifle de Plasma Neon, etc.) com recuo e *muzzle flash*.
- **11 Ataques Únicos, 11 Ultimates `[E]` Exclusivos** (como a *Bênção da Horta* com cura em área do Clássico, *Meio-Dia em Ponto* do Xerife e *Singularidade Arcana* do Mago) e **11 Sinergias Passivas de Personagem**.
- **Telegrafia clara** de ataque (anel de carga antes dos tiros aéreos e alerta `!` antes dos botes corpo-a-corpo) + micro-tremor em acertos críticos + números de dano diferenciados.

### Inimigos Terrestres Exclusivos, Chefes com 2ª Fase & Profundidade de Run
- **4 novos inimigos terrestres/melee exclusivos** que nunca atiram: **Lesma Ácida** (deixa poças ácidas), **Gafanhoto Saltador** (pula nos fardos atrás de você), **Formiga Explosiva** (corre e detona em área) e **Tatu-Bola** (rola rápido quicando na arena).
- **2ª Fase Real (50% HP — Fúria) para todos os 6 Chefes**: espinhos subterrâneos da Cenoura, esporos tóxicos do Brócolis, vendaval lateral do Barão Cebola, chão em chamas do General Pimentão, terremoto do Titã Batata e pilares arcanos + clone sombrio do Lorde Berinjela.
- **Espantalho Mercador (Santuário)** a cada 5 ondas alternadas com 6 pactos táticos de risco/recompensa.
- **Botas Aladas (`air_jump`)**: pulo duplo base removido e transformado em habilidade evoluível até **+3 pulos no ar**; `Salto Rajada` agora requer ter pulo aéreo.

### Mundos Vivos, Interface, Acessibilidade & Distribuição
- **Fundos vivos e animados nas 6 fases** (vaquinha pastando, pássaros voando e pousando, pás do moinho girando, borboletas e sapinho na estufa, fumaça/lava vulcânica, cogumelos bioluminescentes e estrelas cadentes/coruja no Jardim Noturno).
- **Arena expandida (`1920×1080`)**, movimentação mais cadenciada e **auto-plantio / auto-rega / auto-colheita** ao passar nos canteiros (+ Botão Direito / `Scroll` / `Q`).
- **HUD da partida e Header do Menu redesenhados**, **cursor pixel art próprio** que nunca some em Tela Cheia (`F11`), **DPI Awareness + renderização nativa 1080p** sem borrado em Tela Cheia, suporte completo a **Controle (Gamepad)**, **Bestiário**, **Modo Daltônico**, **Opacidade de Efeitos**, **Barra de DPS** e **Nickname salvo no 1º acesso** (editável em Configurações, sem assistente de voz).
- **Economia de Espólios rebalanceada** (curva sublinear sem explosão em pontuações milionárias), novos preços de skins e 21 Conquistas mais desafiadoras.
- **Áudio dinâmico**: SFX distintos por arma, harpa suave na cura, camada de chefe em Fúria a **184 BPM** e som ambiente leve para todos os 6 biomas.
