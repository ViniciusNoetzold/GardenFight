# 🌱 ROADMAP — Ataque à Horta (GardenFight)

> **Visão do Projeto:** Transformar **Ataque à Horta** em um roguelite 2D de ação arcade extremamente viciante ("só mais uma partida!"), combinando a adrenalina de *Seraph's Last Stand*, a profundidade de builds/fusões de *Vampire Survivors*, a rejogabilidade de *Hades* e um **diferencial único temático de jardinagem em combate**.

---

## 🎯 O Grande Diferencial ("Por que esse jogo gruda?")

A maioria dos roguelites de arena tem apenas *atirar + pegar carta*. O diferencial que torna **Ataque à Horta** memorável e viciante combina 3 pilares:

1. **Jardinagem de Combate (Canteiros Vivos):** plantar torres/plantas aliadas diretamente na terra da arena durante o caos das hordas, cuidando delas para crescerem e colhendo recompensas explosivas.
2. **Loop de Dopamina ("Juice" + Baús + Febre de Combo):** cada acerto, morte em cadeia, baú de chefe com roleta animada e evento surpresa gera pico de adrenalina e vontade imediata de jogar outra run.
3. **Meta-Progressão Profunda & Risco-Recompensa:** conquistas, relíquias, níveis de dificuldade com multiplicador de Espólios (*Calor da Praga*), bestiário de fusões e skins secretas.

---

## 🗺️ Plano de Evolução por Fases

### 🔥 Fase 1 — v3.1: "Fator Vício & Dopamina" (Maior Impacto Imediato)
*Objetivo: Deixar o combate irresistível, com picos de emoção no meio das ondas.*

- [x] **Baú do Tesouro com Roleta Animada (estilo Vampire Survivors)**
  - Ao derrotar Chefes e Inimigos Elites, cai um Baú brilhante na arena.
  - Ao abrir: roleta visual rápida com suspense sonoro, explosão de confete pixel-art e chance de **JACKPOT** (1, 2 ou 3 recompensas + chuva de Espólios + Fusão garantida!).
- [x] **Inimigos Elites (Aura Dourada / Roxa)**
  - A partir da Onda 4, surgem versões Elites maiores com modificadores (*Veloz*, *Blindado*, *Divisor* — que se divide em 2 ao morrer).
  - Soltam Baús e Espólios bônus imediatos.
- [x] **Modo "Febre da Horta" (Combo Fever)**
  - Manter o Combo x5 por alguns segundos ativa uma aura solar dourada: **+20% cadência, +15% velocidade de movimento e +25% pontos** até tomar dano.
- [x] **Game Feel ("Juice" de Combate)**
  - Micro *hitstop* (25–40ms) ao derrotar Elites, Chefes ou detonar Supernovas.
  - Folhas voando ao dar Dash, poeira ao pousar nas plataformas e números de dano dinâmicos (maiores em críticos e fusões).
- [x] **Enciclopédia de Fusões & Estatísticas (no Menu e na Pausa)**
  - Tela dedicada mostrando todas as receitas de Fusão (descobertas vs. silhuetas misteriosas `???` para incentivar experimentação!).

---

### 🌻 Fase 2 — v3.2: "O Diferencial Único — Canteiros Vivos"
*Objetivo: Criar a mecânica assinatura que nenhum outro clone tem.*

- [x] **3 Canteiros Férteis na Arena**
  - Inimigos derrubam **Sementes de Cultivo / Gotas de Água** durante as ondas.
  - Ao passar sobre um canteiro e pressionar `[F]` (ou botão dedicado), o jogador planta um aliado vivo que cresce em 3 estágios (*Broto → Jovem → Maduro*):
    - **🌻 Girassol Solar:** gera esferas de XP e recarrega o Super automaticamente.
    - **🌵 Cacto Sentinela:** dispara espinhos automáticos nos inimigos mais próximos.
    - **🪴 Planta Carnívora:** engole projéteis inimigos próximos e morde inimigos que mergulham.
    - **🍄 Cogumelo Trampolim:** permite super-pulo com onda de choque ao quicar nele.
  - **Colheita Explosiva:** colher uma planta Madura libera chuva de Espólios + cura + explosão em área!
- [x] **Novas Cartas & 2 Fusões de Jardinagem**
  - Cartas voltadas para os canteiros (*Adubo Turbinado*, *Rega Automática*).
  - Novas Fusões para habilidades que ainda não possuem receita (`Salto Rajada`, `Ímã da Horta`, `Colheita de Ouro`, `Coração Titânico`):
    - **Vórtice da Fortuna:** `Ímã da Horta (MÁX)` + `Colheita de Ouro` (atrai tudo na tela e converte excesso de XP em Espólios!).
    - **Meteoro Acrobático:** `Salto Rajada (MÁX)` + `Coração Titânico` (pulo duplo e queda esmagam projéteis e criam ondas de impacto no chão!).

---

### ⚡ Fase 3 — v3.3: "Eventos Dinâmicos & Novos Perigos"
*Objetivo: Quebrar a repetição entre ondas e fazer cada run contar uma história diferente.*

- [x] **Eventos Surpresa Durante o Modo Infinito**
  - **Chuva de Tomates Dourados (15s):** céu fica dourado e itens chovem enquanto uma horda veloz avança.
  - **Eclipse da Horta (20s):** arena escurece com aura roxa, inimigos mais agressivos, mas **2x XP e 2x Espólios**!
  - **Frenesi de Mergulhadores:** enxame sincronizado de inimigos rasantes com aviso visual claro.
- [x] **Novos Arquétipos de Inimigos**
  - **Toupeira Furtiva:** aparece na terra com aviso `!` e tenta surpreender quem fica parado no chão (incentiva usar as plataformas!).
  - **Abelha Curandeira:** emite pulso que cura inimigos próximos — alvo prioritário tático!
  - **Besouro Blindado:** bloqueia dano frontal baixo, recompensando uso de *Perfuração*, *Explosão*, *Ricochete* ou *Raios*.
- [x] **Áudio & Trilha Dinâmica**
  - Variação musical ou camada extra de percussão quando um **Chefe** aparece ou quando a **Febre da Horta** ativa.
  - Sons sutis distintos para cada tipo de projétil das Skins (*gelo tilintando*, *orbe arcano*, *estrela metálica*, *lâmina de folha*).

---

### 🏆 Fase 4 — v3.4: "Rejogabilidade Infinita (Meta-Loop de Longo Prazo)"
*Objetivo: Dar motivos para o jogador voltar por semanas buscando 100%.*

- [x] **Sistema de Conquistas & Troféus da Horta**
  - 20+ desafios com recompensas em **Espólios** e **Skins Secretas** (ex.: *Espantalho Lendário*, *Cavaleiro de Abóbora*, *Jardineiro Cibernético*):
    - *"Sobreviva até a Onda 30 no Modo Infinito"*
    - *"Ative 3 Fusões na mesma partida"*
    - *"Derrote um Chefe sem levar dano"*
    - *"Elimine 2.000 pragas no total"*
- [x] **Sistema de Relíquias (1 Amuleto Equipável antes da Run)**
  - Escolher 1 relíquia no menu que muda radicalmente o estilo da partida:
    - *Semente do Caos:* começa a run com 1 carta Épica aleatória, mas sem Rerolls.
    - *Espantalho Sombrio:* inimigos têm +25% HP, mas concedem **+45% Espólios**.
    - *Botas de Mola:* ganha **Pulo Triplo** e +15% velocidade no ar.
- [x] **Níveis de Praga / Calor (estilo *Hades*)**
  - Modificadores opcionais empilháveis antes de iniciar a partida (*Inimigos mais rápidos*, *Projéteis extras*, *Chefes enfurecidos desde 70% HP*) que aumentam o multiplicador de Espólios e Pontuação!
- [x] **Desafio Diário (Seed do Dia)**
  - Combinação fixa gerada pela data atual (skin + relíquia + mutador) com placar separado.

---

### 🎮 Fase 5 — v4.0: "Polimento AAA Indie & Distribuição"
*Objetivo: Experiência redonda para compartilhar com amigos ou publicar na itch.io / Steam.*

- [x] **Suporte Completo a Controle (Gamepad / Xbox / PlayStation)**
  - Navegação de menus, draft, loja e combate 100% jogáveis no controle.
- [x] **Bestiário Completo & Perfil do Jogador**
  - Estatísticas acumuladas: tempo jogado, pragas abatidas, chefes derrotados, fusões criadas, melhor onda por skin.
- [x] **Polimento de Interface & Acessibilidade**
  - Modo daltônico opcional para projéteis inimigos vs. aliados, ajuste de transparência de efeitos em hordas gigantes (Onda 40+) e barra de DPS opcional.
- [x] **Pipeline de Build & Release Automatizada**
  - Script único de build para gerar `AtaqueAHorta.exe` atualizado e publicar automaticamente nas Releases do GitHub.

---

## 💡 Ordem Recomendada para Começarmos Agora

Se o objetivo é deixar o jogo **máximo viciante já nas próximas sessões**, a melhor sequência é:
1. **Baú com Roleta + Inimigos Elites + Enciclopédia de Fusões** (v3.1) — pico imediato de dopamina e clareza para montar builds.
2. **Febre da Horta (Combo Fever) + Hitstop/Juice** (v3.1) — eleva muito a sensação tátil do combate.
3. **Canteiros Vivos (Plantar Torres na Horta)** (v3.2) — cria o diferencial exclusivo do jogo!
4. **Conquistas + Relíquias + Níveis de Praga** (v3.4) — garante fator replay infinito.
