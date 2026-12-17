# GardenFight · Próximas versões

A última entrega é a [4.7.0 — O Lado B](CHANGELOG.md), no commit [d9de5aa](https://github.com/ViniciusNoetzold/GardenFight/commit/d9de5aa). As versões abaixo são propostas. A ordem e os números podem mudar depois dos testes.

## Onde retomar

1. Abrir [jogar.bat](AtaqueAHorta/jogar.bat). O executável ainda é de uma versão anterior.
2. Com um perfil que tenha os seis sinos, abrir História → Vila (V) → Praça → Poço (P). Jogar a Mina das Vozes e o duelo com controle físico. A regressão automatizada passou, mas falta essa sessão manual.
3. Conferir o epílogo em [side_b.py](AtaqueAHorta/side_b.py). K-7 gravou um convite para Antônio voltar. A chegada ainda não aconteceu.
4. Começar a 4.8.0 com uma cena curta na Praça e uma mudança visível na casa de Tonico. Testar a volta à Vila antes de ampliar as missões.

## 4.7.1 — Ajustes no poço

- [ ] Medir quantas tentativas são necessárias para atravessar as pontes de cinco segundos. Observar se o jogador percebe quando o cristal vai desaparecer.
- [ ] Conferir a recarga do eco e se dá para distinguir a coluna da varredura nas três formas do Zelador. Repetir com partículas desligadas.
- [ ] Testar a fase 3-3, onda 5, com equipamento básico. Comparar teclado e controle, especialmente o alcance do dash e a leitura dos alvos.
- [ ] Registrar os resultados antes de alterar os tempos. Repetir com a mesma fase, skin, equipamentos e entradas.

## 4.8.0 — O Retorno de Tonico

**Ideia de abertura.** A Zu põe mais um prato na mesa. O Sete ouve duas batidas na porta e começa a responder pelo cano. Uma mão segura a colher. “Hoje eu vim pela frente, menino.”

### A Vila depois da descida

- [ ] Liberar o reencontro após concluir as três galerias. Separar a cena já vista do progresso do poço para atender também aos perfis que terminaram a 4.7.0.
- [ ] Mostrar a volta de Tonico na casa, nas falas da Zu e na rotina do K-7. Permitir rever a cena sem duplicar recompensas.
- [ ] Reformar a varanda e construir uma bancada na oficina. Cada obra deve mudar a aparência da Vila e abrir uma atividade.
- [ ] Criar missões curtas dos moradores. Dona Cida pede ajuda para afinar o sino. Alecrim investiga a terra vermelha nas dobradiças. Zu procura a parte perdida da valsa.
- [ ] Terminar a primeira missão com uma fita gravada pelos dois lados da mesa. Deixar uma pista sobre quem abriu a portinha atrás do relógio.

### Evolução do K-7 e equipamentos

- [ ] Na oficina, oferecer uma escolha entre aumentar a área de luz, prolongar a revelação pelo eco ou acelerar o apoio do Sete.
- [ ] Permitir trocar o módulo sem perder a peça anterior. Mostrar na carta o efeito atual, o novo valor e onde o bônus funciona.
- [ ] Incluir um ensaio gratuito na oficina antes da compra. Comparar o custo em Espólios com a recompensa de uma fase comum.
- [ ] Manter as três relíquias do poço restritas à expedição até testar o impacto delas na campanha.

### Acabamento

- [ ] Animar o reencontro, o trabalho na bancada e as reações do K-7. Dar a Tonico gestos próprios ao assobiar e ajustar o rádio.
- [ ] Revisar os cartões de missão, as pistas do diário e o foco dos botões no controle. Conferir sobreposições em janela pequena.
- [ ] Suavizar as transições entre mapa, Vila, poço e combate. Preservar as opções de animação reduzida e a prioridade dos avisos sonoros.

**Critério de conclusão.** Um perfil novo continua a História normalmente. Quem já venceu o Zelador vê a chegada uma vez, conclui uma missão, equipa um módulo e mantém tudo ao reabrir o jogo. O checkpoint da campanha permanece intacto.

## Depois da 4.8.0

| Versão sugerida | Objetivo | Primeiro teste |
| --- | --- | --- |
| 4.8.1 — Oficina em equilíbrio | Ajustar custos, efeitos, acessibilidade e navegação das cartas. | Comparar os três módulos na mesma galeria e verificar se todos têm uma vantagem útil. |
| 4.9.0 — A Porta Vermelha | Seguir a pista de Alecrim numa expedição com o rádio de Tonico e caminhos revelados pelo eco. | Criar uma sala com duas rotas e conferir se a pista sonora também funciona visualmente. |

## Arquivos para a próxima sessão

- [Vila](AtaqueAHorta/village.py), [mapa](AtaqueAHorta/story_menu.py) e [progresso](AtaqueAHorta/meta_progression.py) para o reencontro e as missões.
- [Expedição](AtaqueAHorta/side_b.py), [arte subterrânea](AtaqueAHorta/well_art.py) e [fitas](AtaqueAHorta/wind_records.py) para manter a continuidade.
- [Regressão](AtaqueAHorta/check_campaign.py) para testar em cópia isolada. Incluir perfis novos, antigos e com o poço concluído.
