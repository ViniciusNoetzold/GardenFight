---
name: gardenfight-studio
description: Planeja e valida mudanças de gameplay, campanha, balanceamento e versões do Ataque à Horta (GardenFight), um jogo Python/Pygame. Use também ao investigar bugs de combate, progresso ou controles.
---

# GardenFight Studio

Adaptação do fluxo de iteração, planejamento e revisão do [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) ao jogo existente em `AtaqueAHorta/`. Trabalhe com a versão atual do Pygame e a estrutura de arquivos do projeto.

## Defina o que vai mudar

- Para uma mecânica ou fase, descreva em poucas linhas o que o jogador poderá fazer, em qual modo e o que observará quando funcionar. Consulte `CHANGELOG.md` e, quando o trabalho envolver planejamento, `IDEIAS.md` e `ROADMAP.md`. Para história e progressão, consulte as cenas e rotas atuais nos módulos da campanha.
- Para um bug, registre versão, modo, fase, ação e estado relevante. Tente reproduzi-lo pelo caminho real de atualização ou de entrada. Se um teste existente já reproduz a sequência, reaproveite-o.
- Para balanceamento, compare o cenário antes e depois usando a mesma fase, skin, equipamentos, entradas e, quando aplicável, seed. Registre a medida afetada, como tempo de combate, gasto de Espólios ou oportunidades de esquiva. Use uma sessão jogada para avaliar sensação e dificuldade quando ela estiver disponível.

## Valide a entrega

- Use `AtaqueAHorta/jogar.bat` para executar o jogo a partir do código-fonte. No Windows, rode a regressão a partir de `AtaqueAHorta/` com `.\.venv\Scripts\python.exe -X utf8 check_campaign.py`. O script usa uma cópia temporária para isolar configurações, saves e placar. Confira o resultado específico que cobre a mudança.
- Quando mudar controles, confira as combinações relevantes no mesmo quadro. Para combate, inclua os estados que mudam colisão ou comportamento. Quando mexer em progressão, confira desbloqueio e retomada com perfil novo e, se houver risco de compatibilidade, com dados de uma versão anterior. Para interface ou animação, confira a mudança dentro da partida.
- Ao concluir, informe o que passou em testes automatizados e o que foi efetivamente jogado. Quando a avaliação manual fizer diferença e estiver pendente, identifique o trecho que falta jogar.

## Quando o pedido incluir uma versão

Use `AtaqueAHorta.spec` e o fluxo de distribuição já existente no repositório. Confira a inicialização em uma pasta de teste antes de distribuir. Para Git, separe o diff do trabalho dos arquivos da partida, como `log.dat`, saves e configurações. Gere, envie ou publique os artefatos conforme o escopo solicitado.
