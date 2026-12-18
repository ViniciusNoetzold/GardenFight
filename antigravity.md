# GardenFight · Prompts para o Google Antigravity

Base de partida — [4.9.0 · O Milharal Perdido](https://github.com/ViniciusNoetzold/GardenFight/releases/tag/v4.9.0), commit `1bed260`. Abra a raiz do repositório que contém `AGENTS.md` e `AtaqueAHorta/`.

**Para encontrar o Milharal Perdido na 4.9.0**, abra História → Mapa de Fases → Vila [V] → Praça. Na rua, use M ou LB e confirme com Enter ou A. Se estiver na Alameda, volte com Tab. A missão é opcional e dispensa concluir a campanha.

**Comece pelo bloco 00 e depois pelo 01.** Em uma conversa nova, cole novamente o 00 e o bloco desejado. Os números indicam ordem de trabalho. A versão de cada entrega será decidida depois dos testes. Cada bloco pede uma entrega verificável.

| Quero trabalhar em… | Blocos |
| --- | --- |
| Continuidade, controles e combate do Milharal | 00–03 |
| Direção visual, Vila, missões e economia | 04–07 |
| Campanha, acessibilidade, chefes e travessias | 08–11 |
| Pós-jogo, poço, oficina e história de Tonico | 12–15 |
| Novos protótipos por mundo, opcionais | 16–21 |
| Validação e distribuição | 22–23 |

Fontes de trabalho — [STATUS](STATUS.md), [melhorias](melhorias.md), [próximas versões](PROXIMAS_VERSOES.md), [ideias](IDEIAS.md), [histórico](CHANGELOG.md) e [roadmap antigo](ROADMAP.md). A atribuição da Porta Vermelha à 4.9.0 no plano antigo foi superada pela release. As sugestões de fases dos blocos 16–21 são propostas criativas, sujeitas à validação do Milharal. Não prometem versões futuras.

## 00 · Instruções para toda sessão

```text
Trabalhe como desenvolvedor de gameplay e responsável pelos testes de Ataque à Horta, um jogo brasileiro em Python e Pygame para Windows. Fale comigo em português do Brasil. Leia AGENTS.md, .agents/skills/gardenfight-studio/SKILL.md, STATUS.md e a parte relevante do CHANGELOG.md. Confira git status, branch, commit e alterações locais. Se o projeto já avançou, use a implementação atual e identifique o que ainda falta no bloco que eu enviar.

Antes de editar, descreva em três linhas a experiência do jogador, o caminho para alcançá-la e o critério de sucesso. Em seguida execute o bloco escolhido até os testes, sem parar no plano. Reaproveite o sistema real de eventos, atualização, desenho e salvamento. Confira story_data.py, continuations.py e a cena envolvida antes de escrever falas. Preserve o humor da roça, a cronologia do Vô Tonico e a identidade visual de cada mundo.

Trabalhe em AtaqueAHorta/. Para jogar use jogar.bat com perfil de teste. Para regressão use .\.venv\Scripts\python.exe -X utf8 check_campaign.py. No Windows use caminhos relativos. Se o ambiente virtual não existir, consulte jogar_dev.bat e as dependências do projeto. Use cópias temporárias para saves, configurações e placar. Preserve mudanças locais, inclusive log.dat. Nunca escreva sobre meu perfil. Mantenha perfis antigos, navegação por mouse, teclado e controle, efeitos reduzidos e texto legível a 960 × 540.

Para cada mudança de gameplay, acrescente uma verificação reproduzível e execute a regressão. Para telas, renderize a tela real e confira cortes e sobreposições. Para equilíbrio, compare antes e depois na mesma semente, equipamento e taxa de quadros. Separe simulação, partida jogada e dados de jogadores. Se faltar controle físico ou jogador, prepare o roteiro exato e deixe a validação em aberto. Não invente resultados.

Ao terminar, informe arquivos alterados, como testar, resultados, riscos e próxima etapa. Registre em STATUS.md apenas fatos confirmados, incluindo o bloco concluído e a pendência seguinte. Remova de melhorias.md somente o que foi validado. Preserve o histórico. Não gere executável nem publique nos blocos de desenvolvimento. Execute somente o bloco pedido. Se eu enviar apenas estas instruções, faça um diagnóstico curto e aguarde o número.
```

## 01 · Medir a experiência do Milharal

```text
Parta de História → Mapa → Vila [V] → Praça → Milharal [M ou LB]. Leia cornfield.py, corn_view.py, depth_walk.py, check_corn.py e a integração em village.py. Reproduza a coleta dos três sacos e a volta à porteira. A referência da 4.9.0 foi de 27,8 a 32,5 segundos nas seis ordens com mira automática. Não use esse intervalo como meta de tempo humano.

Crie uma medição opcional, desativada por padrão, sem dados pessoais. Registre ordem de coleta, tempo de deslocamento e combate por saco, dano por origem, tiros bloqueados, esquivas, tempo até entender a saída e FPS. Repita as seis ordens a 30, 60 e 120 FPS. Verifique especialmente a sequência esquerda inferior → esquerda superior → direita e a abelha na quina do milho.

Entregue uma tabela das 18 combinações e um roteiro para três primeiras partidas sem instrução externa, com mouse e controle. Corrija travamentos reproduzíveis. Deixe decisões de dificuldade para o bloco 03. O teste deve falhar se uma praga ficar inacessível, a coleta terminar antes de limpar o encontro ou a recompensa se repetir.
```

## 02 · Mira, câmera e controle

```text
Revise a relação entre projeção e disparo em corn_view.py, cornfield.py, main.py e gamepad_support.py. Coloque alvos próximos e distantes nas oito direções. Aponte para o centro visual de cada alvo e confirme o acerto usando o evento real de entrada. Teste proporções de janela diferentes, bordas pretas, cursor no HUD, analógico direito em repouso e troca de dispositivo durante a luta.

Corrija desvios entre mira, arma e trajetória. Preserve direções independentes de caminhada e tiro. Evite disparo ao confirmar Entrada ou Retomar. Teste dash e tiro no mesmo quadro, tecla mantida ao pausar, perda de foco e retorno. Garanta que um clique de tiro nunca abandone a fase. No controle, confira LB para entrar no Milharal pela Praça, X para esquiva e B para pausar o Milharal conforme o mapeamento atual.

Registre erro em pixels e latência de resposta antes e depois. Inclua um teste que passe pela atualização real com mouse e analógicos simulados. Mostre o enquadramento de um inimigo próximo e outro distante.
```

## 03 · Ritmo e perigo no Milharal

```text
Use os dados do bloco 01. Quero que o jogador leia o terreno, escolha cobertura e aprenda a esquivar. Compare as três defesas atuais, com 4, 6 e 8 pragas. Descubra se ficar parado atirando resolve todos os encontros e se é possível sair do combate deixando inimigos fora da tela.

Prototipe uma diferença tática por encontro. No primeiro, ensine a quebrar a linha de tiro. No segundo, anuncie um flanco pelas folhas. No terceiro, combine investida e tiro telegrafado com uma rota segura. Escolha o desafio pela ordem de descoberta e valide os três locais. Garanta que avisos usem forma e som, e que as paredes bloqueiem ambos os lados de forma consistente.

Compare completar correndo, usar cobertura e jogar com equipamento inicial. Ajuste um parâmetro por vez. Preserve as seis ordens, a cura entre encontros, a saída pela porteira e os 35 Espólios únicos. Evite esperas artificiais e aumento geral de vida. Se os dados forem insuficientes, deixe o protótipo separado da experiência padrão e explique o teste que falta.
```

## 04 · Profundidade visual inspirada em Rift Hunters

```text
Consulte como referência o meu projeto https://github.com/ViniciusNoetzold/Rift-Hunters, especialmente packages/client/src/game/World25D.ts. Se estiver indisponível, siga os objetivos abaixo. Preserve Pygame, os sprites originais de GardenFight e a distribuição Windows. Não incorpore o servidor, dependências web ou recursos gráficos externos.

Faça uma comparação visual do Milharal na porteira, no corredor estreito e durante a defesa final. Trabalhe céu em degradê, silhuetas rurais distantes, névoa por profundidade, sombras de contato, variação das espigas e movimento discreto pelo vento. Quebre a repetição de árvores idênticas. Faça a vegetação entre a câmera e um perigo perder opacidade sem esconder colisões. Mantenha alertas, tiros e personagem legíveis com partículas desligadas.

Use as mesmas posições para capturas antes e depois. Meça tempo por quadro mediano e percentil 95 em movimento e com oito pragas. Reutilize superfícies e limite a memória dos caches. Se alterar a projeção, repita o bloco 02. Leve para a Vila apenas os efeitos que preservarem leitura, desempenho e identidade.
```

## 05 · Interiores, personagens e rotina da Vila

```text
Percorra as oito casas da Praça e da Alameda. Inspecione village_green.py, village_rooms.py, indoor.py, room_art.py e depth_actor.py. Cada casa deve ser identificável mesmo escondendo o título. Crie detalhes funcionais, como vapor do forno da Zu, sinais do rádio de K-7, vibração dos sinos e condensação na câmara do Geada. Garanta circulação entre objetos, piso e porta.

Teste as skins existentes de frente, costas, perfil e diagonais. Preserve chapéus e acessórios reconhecíveis, evite pés deslizando e mantenha a altura consistente. Varie tarefas diurnas e noturnas. Confira a transição do morador na rua para o interior, a volta para atender o jogador e a saída da visita. Evite duplicação visual, atravessar móveis e bloqueio de portas.

Cubra casa abandonada, recém-aberta e restaurada. Teste dois ciclos de dia e noite, trocas rápidas, movimento manual interrompendo rotas e animações desligadas. Amplie check_depth.py e check_rooms.py. Mostre capturas dos oito interiores e a lista de pontos ainda difíceis de alcançar.
```

## 06 · Uma razão para voltar depois de perder

```text
Investigue a pergunta de IDEIAS.md. Após uma derrota, o jogador entende o que pode fazer na Vila para melhorar a próxima tentativa? Mapeie a oficina de treino, as cartas da Zu, os pedidos dos moradores e a reserva das travessias. Reproduza uma derrota e o retorno ao mesmo checkpoint.

Implemente uma indicação contextual discreta e dispensável para uma atividade já liberada, relacionada ao perigo que causou a derrota. Exemplo: K-7 oferece ensaiar a esquiva daquele ataque. Permita ignorar a indicação e continuar imediatamente. Não revele casas, personagens ou segredos ainda bloqueados. Evite repetir a mesma fala a cada derrota.

Como extensão opcional, proponha uma missão curta que comece com um morador, use um objetivo de travessia e termine com uma mudança visível em casa. Verifique antes se já há pedido equivalente. Teste interrupção, abandono, conclusão e repetição. Registre separadamente quantos participantes acharam a reserva sem guia e quantos decidiram voltar à Vila.
```

## 07 · Preços da Vila e módulos de K-7

```text
Levante os preços reais em village.py, homecoming.py e nas lojas. Separe restauração por missão, obras pagas, bônus permanentes e módulos da expedição. Reconstrua a renda de um iniciante com e sem objetivos extras e sem repetir prêmios únicos. Compare com o custo da primeira obra, da varanda e da bancada.

Monte um roteiro para observar quantas partidas iniciantes levam até a primeira reforma paga. Se a maioria dos participantes precisar de mais de três partidas, investigue se faltam renda, informação ou acesso. Só então proponha o ajuste mínimo. Não use o saldo de um perfil avançado como referência.

Compare luz, duração do eco e apoio do Sete na mesma galeria. Mostre valor atual, mudança, custo e local de efeito antes da compra. Teste ensaio gratuito, saldo insuficiente, troca sem perder peças, fechamento durante a compra e recarga do perfil. Preserve as restrições das relíquias do poço. Entregue a tabela de custos, a amostra observada e a justificativa de cada mudança.
```

## 08 · Acampamentos, travessias e fase 3-3

```text
Reproduza a tabela de acampamentos de STATUS.md em trail_explore.py e check_trail.py. Compare mundos 1, 3 e 6 com duas builds, sementes variadas e pares de percursos idênticos com e sem descanso. Registre tempo, dano antes e depois da fogueira, mortes antes da terceira patrulha, uso de dash e efeito da Ampulheta. Inclua Forja das Brasas e Galeria das Raízes como referência de variedade. Observe a terceira patrulha do mundo 6 com esquiva manual antes de mudar a cura.

Na fase 3-3, onda 5, use a skin clássica, semente 454 e equipamento básico. Compare a leitura do alvo suspenso, o alcance do dash e a frenagem em teclado e controle a 30, 60 e 120 FPS. O histórico de 237,6 unidades corresponde a terreno plano. Confira a fase real também.

Corrija picos injustos mantendo os objetivos próprios de cada mundo. Reproduza dash e Ultimate simultâneos com a toupeira nos três estados e colisões laterais nos fenos. Retome antes e depois de um evento e verifique que posição, missão e prêmio continuam coerentes.
```

## 09 · Legibilidade, áudio e controles

```text
Audite mapa, cartões de missão, diário, falas, inventário, trocas, galeria e HUD. Renderize 960 × 540 e 1280 × 720. Percorra botões com direcional, teclado e mouse. Procure foco invisível, texto cortado, dicas sobre o personagem e ações disparadas pelo botão que abriu o painel. Mantenha o tiro pressionado ao subir de nível e exija uma nova confirmação para escolher a carta. Teste avançar falas rapidamente e pular cena.

Em tempestade e fúria simultâneas, desligue partículas e examine em escala de cinza. Diferencie avisos por forma, posição e som. Dê prioridade aos perigos obrigatórios e esmaeça dicas secundárias. Compare narração, Defensor, bipes, notas de missão, sinos e música em fones e alto-falantes. Respeite pausas cômicas e volumes configurados. A música precisa voltar ao estado certo ao pular ou sair.

Entregue pares de capturas, a sequência de entradas para cada defeito e a lista de testes físicos pendentes. Confirme que o jogo sem áudio ainda comunica cada objetivo obrigatório.
```

## 10 · Chefes dos seis mundos e classificação S

```text
Identifique onde são calculados boss_history, classificação, clima, esquiva perfeita e recompensas. Compare cada forma dos seis chefes com builds iniciais e finais e cadências lenta e rápida. Use condições pareadas. Registre duração ativa, dano, ataques vistos, esquivas, nota final e motivo da perda de pontos. Exporte resultados de teste antes de atingir o limite local do histórico.

Procure transformações sem aviso, golpes inevitáveis ao sair de uma cena e formas puladas por dano em rajada. Meça o custo da chuva de cinzas e confira avisos durante clima e fúria. Teste G/LB e E/Y na galeria, o prêmio S, os rastros, o estandarte e a retomada sem duplicação.

Explique a nota no placar com fatores observáveis. Ajuste somente discrepâncias reproduzidas. Compare a frequência de S por build com o número de tentativas ao lado. Separe vitórias programadas de resultados humanos.
```

## 11 · Duelos musicais das continuações

```text
Avalie Badalo, Roda, Dama e Relojoeiro. Antes de alterar a janela de esquiva perfeita, confirme o valor atual e compare com os 90 ms históricos. Teste entradas logo antes, no limite e logo depois a 30, 60 e 120 FPS. Compare as duas entradas da Roda, alcance da pá, tempo de guarda aberta e a primeira ação após cada transformação.

Faça uma rodada silenciosa. Reflexos, marcas e notas invertidas devem ser compreensíveis por imagem. Depois confira o equilíbrio entre a chamada, a resposta, os bipes e a música. Registre erros por forma, dano entre a última nota e o primeiro ataque, duração e motivo da nota recebida. Compare com os percursos automatizados registrados em PROXIMAS_VERSOES.md sem tratá-los como aprendizado humano.

Ajuste as pistas ambíguas e preserve a identidade musical de cada duelo. Teste derrota, pausa, retomada, replay e troca de recompensa equipável sem acumular o efeito anterior.
```

## 12 · Pós-jogo e compatibilidade de saves

```text
Crie uma matriz de perfis temporários. Inclua perfil vazio, anterior à vitória, recém-vitorioso, perfil antigo com Pomar concluído, outro com Zelador vencido e um com todas as continuações. Leia continuations.py, after_atlas.py, story_menu.py e meta_progression.py. Teste História → Extras [9] antes e depois de cada marco.

Confira a sequência Canteiro Zero → O campeão da feira → O Pomar Esquecido → O Lado B → O retorno de Tonico → Poço seco → Feira das mariposas → A porta vermelha. Após a campanha, libere o primeiro capítulo elegível. Cada conclusão abre o seguinte. Preserve conquistas legítimas de saves antigos. Coleções opcionais não podem bloquear o avanço. Vila, treino e Milharal continuam disponíveis pelos caminhos atuais.

Verifique cliques, atalhos e acessos indiretos pela Vila. Em ondas, travessias, chefes, continuações e replay use Voltar ao mapa, Continuar e Rejogar. Feche e reabra o jogo. Confirme que a retomada do replay não substitui a campanha, que o Milharal continua independente e que os prêmios únicos não são pagos de novo. Entregue a matriz de estados esperados e obtidos.
```

## 13 · Mina das Vozes e Zelador

```text
Entre no poço pela Vila após o Pomar. Revise side_b.py, well_art.py e os testes de descida. Cronometre as pontes temporárias com teclado e controle, começando com e sem conhecimento da rota. Confira se o jogador percebe o cristal prestes a desaparecer e quando o eco volta. Cinco segundos de ponte e 1,7 s de recarga são referências a conferir no código.

Compare coluna e varredura nas três formas do Zelador com e sem partículas. Registre quedas, tentativas, tempo útil após o aviso e dano por padrão. Priorize melhorar o sinal quando a causa for leitura. Altere tempos somente se o teste ainda apontar falta de margem.

Interrompa no meio de cada galeria e durante a luta. Confira módulo, relíquias, retomada, derrota e abertura do reencontro. Preserve a campanha principal e o acesso de perfis antigos.
```

## 14 · A fita que falta e o reencontro

```text
Leia IDEIAS.md, homecoming.py, radio_room.py, dialogue_acting.py, dialogue_stage.py, dialogue_kitchen.py e as cenas reais. Faça uma tabela curta de pista, primeira aparição, pré-requisito e momento de revelação. Confira o sino antes do gesto do Sineiro, o assobio de Tonico, a segunda voz, o poço, a feira e a cantiga. Localize o que já existe antes de acrescentar qualquer fala.

Complete lacunas de encenação com gestos próprios de Tonico ao assobiar e ajustar o rádio, o trabalho na bancada e as reações do Sete e da Zu. Preserve a voz de cada personagem e o silêncio das piadas. Antes da volta do Vô, use as pistas permitidas pela história. Evite introduzir uma explicação definitiva para um mistério ainda aberto.

Verifique primeira chegada, releitura, salto, avanço rápido, animações reduzidas, reabertura e save antigo. O encontro automático ocorre uma vez. O jogador pode rever a cena sem receber outra recompensa e sem perder a missão. Informe as alterações por cena e mostre os enquadramentos.
```

## 15 · Poço seco, Feira e Porta Vermelha

```text
Jogue os três percursos na sequência correta. Consulte journey_data.py, journey_art.py, radio_room.py e check_journeys.py. Compare tempo até reconhecer o objetivo, erros de direção, dano, retomadas e clareza das pistas. Separe a primeira visita sem conhecimento dos destinos da rota programada. Compare especialmente o dano na Feira e na Porta.

Verifique se a pista de Alecrim, o rádio e o eco já sustentam uma sala com duas rotas. Caso falte uma escolha significativa, aprofunde uma sala existente. Uma rota deve premiar leitura de eco e a outra, observação do ambiente. Mantenha o mesmo conteúdo narrativo essencial nas duas. A pista sonora precisa de equivalente visual sem depender de cor.

Confira todos os trechos, a recuperação dos versos e o retorno à mesa. Interrompa antes e depois de escolher o caminho, reabra o save e valide o epílogo e os prêmios. Não crie uma segunda Porta Vermelha nem mude a ordem dos capítulos.
```

## Expansões opcionais em perspectiva

Antes dos blocos 16–21, avalie os resultados dos blocos 01–04. Faça uma fase de cada vez. Mantenha os IDs, estrelas e saves das fases existentes. Para cada proposta, cole o trecho comum abaixo junto do bloco escolhido.

```text
Crie uma missão experimental opcional vinculada ao mundo indicado. Confira no roteiro quando o personagem e o lugar ficam conhecidos. Exponha a entrada somente depois desse marco. A missão deve aparecer no mapa da História sem ocupar o lugar de uma fase existente. Preserve as oito continuações e os finais.

Reutilize Ground, colisões, projeção e comandos do Milharal onde fizer sentido. Extraia código comum apenas quando houver dois usos concretos. Separe regras da missão, desenho e testes. Forneça objetivo claro, sinal de perigo, condição de sucesso, derrota, nova tentativa e saída segura. Preserve o checkpoint principal. Se houver prêmio, registre-o uma vez. Teste as rotas em ordens diferentes, os dois dispositivos, efeitos reduzidos e save legado. Entregue uma fase jogável completa antes de propor a próxima.
```

## 16 · Mundo 2 · Raízes da Floresta

```text
Crie uma missão de resgate entre raízes móveis. Comece com uma clareira segura onde o jogador observa o primeiro ciclo. Depois ofereça dois caminhos até um morador já conhecido nessa altura da história. Um caminho depende da leitura das folhas e o outro da abertura de uma passagem. Na volta, o resgatado deve seguir o jogador sem prender em curvas.

Use sombra, movimento e um ruído curto antes de cada fechamento. Se um trecho fechar, recalcule a rota do acompanhante até um ponto seguro. Verifique que sempre existe saída, inclusive quando o jogador usa dash na mudança do ciclo. Teste as duas rotas sem áudio e a volta por caminho diferente.
```

## 17 · Mundo 3 · A Cidade Abandonada

```text
Crie uma investigação ao pôr do sol com o Detetive Alecrim. Distribua três vestígios coerentes com o caso dele, por exemplo uma marca de roda, uma etiqueta de feira e terra numa soleira. Confira os documentos do jogo antes de definir a conclusão. Dê a cada quarteirão um ponto visual de orientação.

Permita examinar os vestígios em qualquer ordem. Cada descoberta deve mudar a hipótese no diário. Para concluir, identifique a casa correta por dedução. Ao errar, Alecrim dá uma pista contextual e permite tentar de novo. Combate pode proteger um acesso, mas eliminar todas as pragas não resolve a investigação. Teste as seis ordens, a leitura em escala de cinza e a retomada com duas pistas.
```

## 18 · Mundo 4 · Minas de Pimenta

```text
Desenhe uma mina com passarelas, válvulas e canais de lava. Reaproveite a linguagem de risco da Forja das Brasas. Ensine uma válvula em segurança. Depois faça o jogador decidir qual ponte resfriar para chegar à saída. Trocar de rota deve continuar possível. Preserve a identidade do Geada sem antecipar o encontro dele.

Sinalize calor com rachaduras, vapor e um pulso de som. Evite dano no mesmo instante do aviso. Teste dash sobre a borda, entrada pelos dois lados e reabertura durante o ciclo. Se uma ponte sumir, devolva o jogador a um ponto seguro com uma penalidade clara. Nenhuma combinação de válvulas pode tornar a sala impossível.
```

## 19 · Mundo 5 · Os Túneis da Batata

```text
Crie um trecho subterrâneo com terra escavável, paredes estruturais e vibrações que denunciam uma perseguição. Ensine a diferença entre os materiais pelo desenho. A primeira escavação abre um atalho visível. A segunda permite optar por uma rota protegida ou uma câmara de suprimentos. Use elementos da Galeria das Raízes sem repetir a sequência dela.

Marque no minimapa só o que foi descoberto. As pragas subterrâneas precisam anunciar onde emergem. Teste destruir um bloco durante o dash, sair no meio da perseguição e retomar depois de escavar. Colisões, caminhos e visual do túnel devem concordar. Verifique que nenhum inimigo ou item obrigatório pode nascer dentro de uma parede.
```

## 20 · Mundo 6 · O Jardim do Rei

```text
Crie uma infiltração noturna da Guarda Real. Mostre a primeira patrulha do outro lado de uma sebe. Em seguida, ofereça um corredor de sombras e uma rota por distrações. Dê ao jogador uma forma de recuperar o controle quando for visto, com alerta gradual, busca e retorno à ronda.

Faça as sebes bloquearem visão e tiro conforme a geometria real. Mostre a direção do olhar com silhueta e marca no chão. Preserve leitura em tempestade e com efeitos reduzidos. Compare uma vitória furtiva e outra após disparar o alarme. Teste a terceira patrulha com equipamento básico e evite sobrepor perigo inevitável à saída de uma animação.
```

## 21 · Canteiro Zero · O chão que muda

```text
Implemente como variação opcional do Canteiro Zero após o desbloqueio existente. Preserve a ordem das continuações e as condições do final verdadeiro. Leia as cenas da Semente Zero e de ENTITY_0x00. Use a instabilidade do lugar para alternar duas versões do mesmo terreno, com alguns marcos que permanecem fixos.

Mostre uma prévia da próxima configuração antes da mudança. Em modo de movimento reduzido, substitua tremores e flashes por contornos estáveis. Valide por busca de caminho que cada configuração permite alcançar um marco seguro. Teste a troca no meio do dash, perto de uma praga e ao retomar um save. Proteja o jogador contra surgir dentro de blocos e preserve a conclusão original.
```

## 22 · Ensaio final antes da publicação

```text
Faça uma revisão independente do diff da próxima entrega. Rode a regressão completa em cópia isolada. Compare com a última release, confira importações novas, recursos empacotados, arquivos pessoais e compatibilidade dos saves. Procure falhas ao alternar rapidamente teclado, mouse e controle, segurar tiro, pausar, perder foco, voltar ao mapa e recarregar.

Execute um percurso com perfil vazio e outro com perfil legado. Inclua Vila, oito interiores, Milharal, ondas, travessias, chefes, continuações e replay. Teste 960 × 540, tela cheia, modo sem áudio e efeitos reduzidos. Registre comandos, erros, capturas, tempos e casos que exigem hardware. Reproduza e corrija bloqueadores, repita os testes afetados e finalize com a suíte inteira.

Atualize README.md, CHANGELOG.md, STATUS.md, melhorias.md e PROXIMAS_VERSOES.md conforme os fatos novos. Verifique se as teclas documentadas funcionam no jogo. Entregue uma lista de mudanças prontas, riscos pendentes e decisão justificada sobre a distribuição. Termine antes de criar tag ou publicar.
```

## 23 · Release para Windows e GitHub

Use este bloco somente quando quiser autorizar uma nova publicação. Substitua as ocorrências de `<VERSÃO>` pelo número sem o prefixo `v` antes de enviar.

```text
Autorizo preparar e publicar a versão <VERSÃO> de ViniciusNoetzold/GardenFight. Confirme a versão escolhida, o repositório remoto e o resultado do bloco 22. Se o campo estiver sem preencher, a tag já existir ou houver conflito remoto, informe o problema e não sobrescreva nada. Leia AtaqueAHorta.spec e build_release.ps1 para separar compilação de publicação e evitar publicar duas vezes.

Confira o número da versão nas telas e na documentação. Gere o executável com PyInstaller pelo .spec em diretório novo. Teste AtaqueAHorta.exe --check-village em pasta isolada e confira o código de saída. Teste também manualmente ou em automação específica a entrada no Milharal, pois o teste de inicialização sozinho não cobre essa fase. Verifique o conteúdo do pacote e que o ZIP contém o mesmo executável. Calcule SHA-256 dos dois. Informe se o binário não tiver assinatura digital.

Revise git status e o diff preparado. Adicione explicitamente apenas arquivos da entrega, incluindo o executável versionado na pasta do jogo conforme a convenção atual. Exclua saves, log.dat, tokens, configurações pessoais, ambientes e pastas de build. Não use push forçado. Publique o commit aprovado na main, a tag v correspondente e a release com AtaqueAHorta.exe e AtaqueAHorta-v<VERSÃO>-Windows.zip. Documente novidades, como acessar o conteúdo, limitações e preservação de saves.

Confira no GitHub se main e tag apontam ao mesmo commit, se a release está pública e se os dois hashes correspondem aos arquivos locais. Retorne os links diretos, o commit, o resultado dos testes e eventuais pendências. Se uma etapa falhar, diferencie o que já está remoto do que permanece local.
```

## Modelo para retomar em outra sessão

```text
Leia antigravity.md na raiz e aplique o bloco 00. Consulte STATUS.md, o histórico do Git e as mudanças locais. Identifique o primeiro bloco pendente que se aplica ao trabalho atual e mostre a evidência. Execute apenas esse bloco, com testes e registro da próxima etapa. Se restarem apenas expansões opcionais ou publicação, apresente as opções e aguarde minha escolha.
```
