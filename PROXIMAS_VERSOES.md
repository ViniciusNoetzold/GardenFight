# GardenFight · Próximas versões

A versão 4.8.6 inclui o [executável](AtaqueAHorta/AtaqueAHorta.exe) e o [código](AtaqueAHorta/jogar.bat). Veja as [pendências atuais](melhorias.md).

## Onde retomar

1. Testar História → Extras [9] com um perfil novo e outro antigo. A [ordem dos oito capítulos](README.md) é obrigatória. Coleções são opcionais. A Vila e o treino continuam livres.
2. Jogar a Mina das Vozes e o Zelador com controle físico. Comparar o alvo suspenso na fase 3-3, onda 5, com teclado e controle. Verificar a leitura dos avisos sem partículas.
3. Conferir o custo das obras com jogadores iniciantes. Cronometrar os três percursos sem conhecer os destinos. Comparar o dano sofrido na Feira e na Porta. Medir também a duração dos duelos com builds de início e fim de jogo. Conferir as dicas, o contraste em escala de cinza e a mixagem no equipamento real.
4. Antes de publicar, revisar o perfil legado e repetir a regressão. Não incluir arquivos da partida no Git.

### Validação da 4.8.5

Os testes isolados da galeria usam vitórias programadas e perfis temporários. Conferem os seis efeitos climáticos, retomada de estatísticas, recordes, replays, prêmio único, rastros e estandartes. Os tempos dos perfis de teste não medem a dificuldade.

Próxima sessão manual — comparar a frequência de S nos seis mundos com builds de tiro rápido e lento. Verificar a leitura dos sinais de ataque com clima e fúria simultâneos. Medir a carga adicional na chuva de cinzas e testar G/LB e E/Y na galeria em controle físico.

### Medições da 4.8.4

O mesmo percurso programado a 60 FPS levou 54,1 s no Badalo, 60,9 s na Roda, 60,5 s na Dama e 55,7 s no Relojoeiro até o último golpe. As vidas restantes continuaram em 4, 2, 4 e 4. O percurso usa saltos e conhece a resposta musical. A esquiva perfeita é testada separadamente por colisões controladas.

Na próxima sessão manual, avaliar a janela de 90 ms da esquiva com controle físico, a clareza das pistas no fim da transformação e o equilíbrio entre notas e música. Conferir se o placar explica por que uma luta recebeu determinada letra.

### Medições da 4.8.3

Com respostas musicais programadas, seis rodadas por chefe e movimento simulado a 60 FPS, o Badalo levou 52,0 s, a Roda 58,6 s, a Dama 58,3 s e o Relojoeiro 53,6 s. Restaram respectivamente 4, 2, 4 e 4 vidas, já contando a cura nas transformações. O teste conhece as respostas e pula na aproximação do ataque. Não mede o tempo de aprendizado.

Na próxima sessão, testar a entrada da Roda pelos dois lados, o alcance da pá, o tempo da guarda aberta e a leitura das marcas com o controle físico. Conferir as transições entre a resposta musical e o primeiro movimento.

### Validação da 4.8.2

Os testes automatizados cobrem as chamadas e respostas dos quatro chefes, a retomada, as aberturas, as faixas no mixer e os oito bônus iniciais. Na próxima sessão manual, comparar a leitura dos reflexos e das notas invertidas com som desligado. Conferir o equilíbrio entre bipes, música e notas no equipamento real e medir erros por forma com controle físico.

### Medições automatizadas da 4.8.1

- [check_journeys.py](AtaqueAHorta/check_journeys.py), integrado à regressão, simula comandos a 60 FPS e conhece o destino. Poço seco levou 400,6 s com 3 vidas perdidas, Feira 456,7 s com 11 e Porta 511,2 s com 9. Houve cura entre selos e nenhuma derrota nesses trajetos. O percurso sai após o primeiro selo e retorna. A coleta dos 21 fragmentos e a derrota foram verificadas separadamente por posicionamento programado.
- Na onda 5, com semente 454, skin clássica, sem equipamento, invulnerabilidade e dano artificial de 30 por segundo em cada inimigo vivo, o tempo para eliminar o último inimigo passou de 16,1 para 19,8 s no Mundo 1, de 13,6 para 26,7 s no Mundo 3 e de 32,7 para 33,8 s no Mundo 6. A travessia entre ondas passou de 2/3/3 para 4/5/6 patrulhas, respectivamente.
- O ensaio de onda exclui o tempo restante de objetivos e não representa a mira do jogador. A meta inicial de 15 a 30 minutos por capítulo ainda depende de sessões humanas. Registrar também pausas para exploração e tentativas por trecho antes de aumentar a duração.

### Medições anteriores

- O percurso programado chegou à primeira e à segunda ponte na primeira tentativa com 2,82 s restantes e cinco vidas. O resultado se repetiu após os novos avisos. A ponte continua com 5 s e o eco com 1,7 s de recarga.
- Na fase 3-3, onda 5, o teste de deslocamento em terreno plano com skin clássica e semente 454 mediu 237,6 unidades a 30, 60 e 120 FPS antes e depois. O gatilho simulado e a tecla Shift coincidiram. Essa medida não avalia mira manual.
- Na vitória programada, as formas do Zelador duraram 4,78 s, 5,20 s e 5,20 s. Cada forma executou dois ataques. A terceira tirou duas vidas. O teste de avisos sem partículas forçou também a varredura das formas avançadas.
- No perfil local, cada entrada de boss_history guarda chefe, índice da forma, milissegundos ativos, vidas perdidas e ataques. A lista mantém as 60 entradas mais recentes. Não há envio de dados.
- A primeira conclusão de uma fase paga de 6 a 16 Espólios nos mundos principais, mais 10 pelo objetivo e 20 por terminar ileso, uma vez por estrela. Cada módulo custa 30, a varanda 35 e a bancada 55. Três objetivos com conclusão no primeiro mundo rendem 48. Três conclusões simples rendem 18. Falta medir a distribuição real de partidas.
- O ensaio usa a Mina das Vozes. A lente aumenta o alcance de 275 para 335 px. A bobina amplia a revelação de 4 para 6 s e a exposição do chefe de 2,45 para 3,2 s. A mola reduz o intervalo do disparo de 0,33 para 0,27 s.

## 4.7.1 — Ajustes no poço

- [ ] Medir quantas tentativas são necessárias para atravessar as pontes de cinco segundos. Observar se o jogador percebe quando o cristal vai desaparecer.
- [ ] Conferir a recarga do eco e se dá para distinguir a coluna da varredura nas três formas do Zelador. Repetir com partículas desligadas.
- [ ] Testar a fase 3-3, onda 5, com equipamento básico. Comparar teclado e controle, especialmente o alcance do dash e a leitura dos alvos.
- [x] Registrar os resultados antes de alterar os tempos. Repetir com a mesma fase, skin, equipamentos e entradas.

## 4.8.0 — O Retorno de Tonico

**Ideia de abertura.** A Zu põe mais um prato na mesa. O Sete ouve duas batidas na porta e começa a responder pelo cano. Uma mão segura a colher. “Hoje eu vim pela frente, menino.”

### A Vila depois da descida

- [x] Liberar o reencontro após concluir as três galerias. Separar a cena já vista do progresso do poço para atender também aos perfis que terminaram a 4.7.0.
- [x] Mostrar a volta de Tonico na casa, nas falas da Zu e na rotina do K-7. Permitir rever a cena sem duplicar recompensas.
- [x] Reformar a varanda e construir uma bancada na oficina. Cada obra deve mudar a aparência da Vila e abrir uma atividade.
- [x] Criar missões curtas dos moradores. Dona Cida pede ajuda para afinar o sino. Alecrim investiga a terra vermelha nas dobradiças. Zu procura a parte perdida da valsa.
- [x] Terminar a primeira missão com uma fita gravada pelos dois lados da mesa. Deixar uma pista sobre quem abriu a portinha atrás do relógio.

### Evolução do K-7 e equipamentos

- [x] Na oficina, oferecer uma escolha entre aumentar a área de luz, prolongar a revelação pelo eco ou acelerar o apoio do Sete.
- [x] Permitir trocar o módulo sem perder a peça anterior. Mostrar na carta o efeito atual, o novo valor e onde o bônus funciona.
- [x] Incluir um ensaio gratuito na oficina antes da compra. Comparar o custo em Espólios com a recompensa de uma fase comum.
- [x] Manter as três relíquias do poço restritas à expedição até testar o impacto delas na campanha.

### Acabamento

- [ ] Animar o reencontro, o trabalho na bancada e as reações do K-7. Dar a Tonico gestos próprios ao assobiar e ajustar o rádio.
- [ ] Revisar os cartões de missão, as pistas do diário e o foco dos botões no controle. Conferir sobreposições em janela pequena.
- [x] Suavizar as transições entre mapa, Vila, poço e combate. Preservar as opções de animação reduzida e a prioridade dos avisos sonoros.

**Critério de conclusão.** Um perfil novo continua a História normalmente. Quem já venceu o Zelador vê a chegada uma vez, conclui uma missão, equipa um módulo e mantém tudo ao reabrir o jogo. O checkpoint da campanha permanece intacto.

## Depois da 4.8.0

O ensaio da oficina e a primeira sala da Porta Vermelha já são jogáveis. As propostas abaixo tratam do aprofundamento dessas experiências.

| Versão sugerida | Objetivo | Primeiro teste |
| --- | --- | --- |
| 4.8.1 — Oficina em equilíbrio | Ajustar custos, efeitos, acessibilidade e navegação das cartas. | Comparar os três módulos na mesma galeria e verificar se todos têm uma vantagem útil. |
| 4.9.0 — A Porta Vermelha | Seguir a pista de Alecrim numa expedição com o rádio de Tonico e caminhos revelados pelo eco. | Criar uma sala com duas rotas e conferir se a pista sonora também funciona visualmente. |

## Arquivos para a próxima sessão

- [Vila](AtaqueAHorta/village.py), [mapa](AtaqueAHorta/story_menu.py) e [progresso](AtaqueAHorta/meta_progression.py) para o reencontro e as missões.
- [Expedição](AtaqueAHorta/side_b.py), [arte subterrânea](AtaqueAHorta/well_art.py) e [fitas](AtaqueAHorta/wind_records.py) para manter a continuidade.
- [Regressão](AtaqueAHorta/check_campaign.py) para testar em cópia isolada. Incluir perfis novos, antigos e com o poço concluído.
