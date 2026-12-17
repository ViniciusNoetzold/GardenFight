<div align="center">

<img src="AtaqueAHorta/recursos/gameIcon.png" alt="Ataque à Horta Logo" width="136" height="136" />

# 🥕 Ataque à Horta — Edição Roguelike

**Um action-roguelike 2D em pixel art com mira livre 360°, 11 personagens jogáveis únicos (+1 Easter Egg secreto), 6 chefes com Fúria e forma final, fusões de habilidades estilo *Vampire Survivors* e mundos vivos.**

[![Versão](https://img.shields.io/badge/versão-v4.5.2-f5b82e?style=for-the-badge)](https://github.com/ViniciusNoetzold/GardenFight/raw/refs/heads/main/AtaqueAHorta/AtaqueAHorta.exe)
[![Download Windows](https://img.shields.io/badge/Download-.EXE%20Windows-2ea44f?style=for-the-badge&logo=windows)](https://github.com/ViniciusNoetzold/GardenFight/raw/refs/heads/main/AtaqueAHorta/AtaqueAHorta.exe)
[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame--CE-2.5-1e824c?style=for-the-badge)](https://www.pygame.org/)

[⬇️ Baixar Executável (v4.5.2)](https://github.com/ViniciusNoetzold/GardenFight/raw/refs/heads/main/AtaqueAHorta/AtaqueAHorta.exe) • [📸 Prints do Jogo](#-galeria-de-prints) • [🎮 Controles](#-controles) • [📍 Onde paramos](STATUS.md) • [💡 Ideias](IDEIAS.md) • [📜 Changelog](CHANGELOG.md) • [🏛️ Versão 1.0 Original](#-versão-original--histórico)

</div>

---

## Campanha v4.7.0 — O Lado B

Abra **AtaqueAHorta/jogar.bat** para jogar a atualização em código-fonte. O executável anterior permanece na versão dele.

### Como entrar no poço

Na História, acerte um sino de barro em cada um dos seis mundos principais. Se faltar algum, use L e Tab no mapa para ver a pista da região. Entre na Vila com V e pressione P na Praça ou clique em O Lado B. No controle, use Y na Praça.

### Três galerias

1. **A cisterna dos assobios**. Siga a luz do K-7 e solte um eco perto dos lampiões, na altura deles. O pulso revela as pragas corrompidas para o disparo automático do Sete.
2. **A mina das vozes**. O eco solidifica as pontes de cristal por cinco segundos. O Pavio de Cobre amplia o alcance do pulso e desfaz projéteis próximos.
3. **O relógio de barro**. Atravesse o caminho dos pêndulos com o dash. A Chave de Dar Corda absorve o primeiro golpe. No duelo, rompa a proteção do Zelador com o eco e desvie das colunas e varreduras. Ele se transforma duas vezes.

Cada galeria concluída fica salva no perfil e pode ser rejogada. Sair durante uma galeria reinicia apenas aquela travessia. Se perder o duelo, escolha Tentar de novo para enfrentar o chefe direto. As três relíquias valem dentro do poço. A Colher da Zu acelera os disparos do K-7 ao rejogar. As gravações de Tonico e o epílogo retomam o mistério das duas batidas.

| Ação | Teclado | Controle |
| --- | --- | --- |
| Mover | A e D ou setas | Direcional |
| Pular | Espaço | A |
| Dash | Shift | X |
| Eco | F | Y |
| Confirmar | Enter | A |
| Pausar ou sair | Esc | B |

O polimento da superfície inclui o galinheiro com resistência visível, a carta com lacre, a lupa do Detetive e os pedestais dos encontros secretos.

## Campanha v4.6.0 em desenvolvimento — A Horta Viva

Abra **AtaqueAHorta/jogar.bat** e escolha História. Esta versão roda pelo código-fonte. O executável anterior continua intacto.

### Os seis sinos de barro

Na primeira arena, procure uma caneca de barro pendurada à esquerda. Acerte-a com um tiro. O disparo continua seu caminho e o jogo grava a lembrança no perfil, mesmo se você perder a partida. Cada mundo principal tem seu próprio sino, disponível durante as ondas, inclusive ao rejogar.

No mapa, escolha o mundo e abra a carta da Vó Zu com **L**. Use **Tab** ou o botão ao lado de Voltar para ler a fita de K-7 ou receber uma pista. Reúna as seis para descobrir a faixa oculta. As falas do Vô Tonico aparecem em texto com os sons sintéticos dos diálogos.

### A volta das flores

- As plantas balançam e o cenário se move em camadas com o Defensor e a câmera. Borboletas e um coelho aparecem entre as folhas.
- As flores voltam conforme você libera fases na campanha principal. Ao recuperar uma região, as tempestades perdem força.
- Chuva, raios e sombras atravessam Bom Broto, a Estufa e o reino noturno. Os outros mundos têm paletas próprias, com névoa, poeira, brasas e luzes. Os efeitos ficam atrás dos ataques. Desative partículas para reduzir o clima e animações para parar o vento.
- Durante as ondas, o bumbo e o chocalho acompanham a música de cada mundo. A percussão cresce conforme aumentam as pragas, os projéteis e as áreas de perigo. Os chefes mantêm suas composições e camadas de fúria.

## Campanha v4.5.4 em desenvolvimento — Combate refinado

Abra **AtaqueAHorta/jogar.bat**. A atualização está no código-fonte. O executável anterior continua intacto.

- **Movimento**. Solte a direção para frear mais rápido e inverta o sentido para virar com mais agilidade. O dash básico percorre 237,6 unidades em terreno livre. A oficina do K-7 usa a mesma aceleração e distância básica.
- **Comandos**. Shift ou X até 0,10 s antes da recarga ficam na fila. Aperte Espaço durante o dash para saltar na saída se houver um salto disponível. No combate, também vale apertar até 0,12 s antes de pousar ou até 0,11 s depois de sair andando da borda.
- **Esquiva perfeita**. Atravesse um ataque ativo nos primeiros 0,10 s do dash. Você recupera 0,30 s de recarga uma vez por dash. A barra dourada indica 1,4 s para disparar uma rajada com +35% de dano e uma perfuração extra. O tiro automático também consome o bônus. O teleporte do Stickman mantém sua regra própria.
- **Lágrimas Ácidas**. Cada alvo suspenso reduz a proteção dos besouros. Na quinta onda do Mundo 3, com a skin clássica, sem relíquia, sem críticos e com a mesma semente 454, um besouro de 59 PV exigia 15, 15 e 10 tiros básicos com zero, um e dois alvos derrubados. Agora exige 15, 10 e 8. Com Pedra de Amolar no nível 2, a sequência passou de 12, 12 e 8 para 12, 9 e 6.
- **Habilidades**. A Foice, o Chicote e os Esporos recarregam mais cedo nos níveis 1 a 4. O nível 5 mantém os intervalos anteriores. O Chicote prioriza destruir disparos antes de ganhar alcance bilateral no nível 3. Esporos procuram grupos se puderem acertar mais inimigos.
- **Toupeira Furtiva**. Cruzar a mesma toupeira com o dash rende pontos uma única vez por aparição.

## Campanha v4.5.3 em desenvolvimento — As fitas de K-7

Abra **AtaqueAHorta/jogar.bat** e entre em História. O executável continua na versão anterior.

- **Treino de esquiva [K]** no mapa ou após uma derrota. Na Vila, vá à oficina e use K ou X no controle. Escolha o perigo com as setas, inicie com Enter, mova com A/D, pule com Espaço e use Shift para o dash. No controle, A inicia ou pula, X dá dash e B volta.
- **Sete exercícios** em séries de três tentativas. O treino recupera o tipo do último golpe fatal a partir desta versão. As áreas preservam o aviso e as dimensões. Disparos usam uma aproximação da trajetória final. Contatos usam uma investida de treino. O exercício não gasta vidas nem Espólios, não reproduz os outros inimigos e não altera os checkpoints.
- **Cartas da Vó Zu [L]** nos seis mundos principais. Desbloqueie cada região para abrir seu envelope. Na trilha selecionada, siga as setas e passe o mouse nas paradas para conhecer os encontros.
- **Bestiário [F]** alterna entre todas as fichas e as criaturas ainda sem registro. As fichas mostram onde procurar.
- **Preparação** compara vida, dano por disparo e intervalo entre tiros ao passar o mouse nas relíquias. A conta considera a skin, as melhorias e as pragas, antes das cartas aleatórias e dos efeitos temporários.

## Campanha v4.5.2 — Retomada da História

**Continuar [C]** abre a partida principal. **Rejogar** abre uma partida separada que reaparece no mapa em **Retomar replay [T]**. Na pausa, **Rejogar trecho** reinicia a onda, a travessia ou o combate atual a partir da entrada disponível.

## Campanha v4.5.1 — Avisos de combate

As áreas de perigo têm formas, sons e barras de tempo próprios. Na História, o rodapé mostra os inimigos em campo, os reforços por chegar e o objetivo obrigatório da onda.

## Campanha v4.5.0 — Desafios por mundo

Os sete mundos da História têm objetivos e perigos próprios nas ondas e nas travessias. Os mundos 1, 3 e 6 receberam ajustes no ritmo de combate e nos avisos de perigo. Abra `AtaqueAHorta/jogar.bat` para jogar a partir do código ou baixe o executável acima.

## Campanha v4.4.0 — A Vila dos Sobreviventes

Abra **História**, clique em **Vila** ou aperte **V** no mapa. Caminhe com as setas, A/D ou clique no destino. Use Enter ou F ao chegar e Esc para voltar. No controle, use Start no mapa, direcional, A e B.

- **Casa de Tonico** — Guarde a primeira fita. Volte depois de restaurar o sino para ler a segunda memória e descobrir de onde veio a terceira nota do assobio.
- **Oficina K-7** — Reformar o dínamo custa 25 Espólios e rende +10 de carga inicial da Ultimate.
- **Praça do Sino** — Registre três espécies diferentes da Revolta no bestiário. A Rendeira, o Caruncho, o Pirilampo, a Joaninha, a Madre e o Sineiro contam. Dona Cida entrega 30 Espólios, restaura o sino e libera +1 água inicial.
- **Feira da Lua** — À noite, Nilo vende a Bolsa de Luar por 35 Espólios. Ela concede +1 semente inicial. Dia e noite alternam a cada 40 segundos. Fale com Nilo de dia para adiantar o relógio.

As melhorias ficam no perfil e valem para novas partidas da História. Retomar um jogo preserva seus recursos. A Vila também tem duas conquistas, **A terceira nota** e **Luzes na janela**.

Com a primeira fita e o sino, equipe o **Eco do Poço** na casa ou na preparação de partida. A relíquia ocupa o espaço do amuleto anterior. Uma reação elemental dá 4 de carga base da Ultimate, com intervalo de 2 segundos.

Para atualizar no Windows, feche o jogo e substitua apenas o executável na pasta em que já joga. Mantenha os arquivos de progresso.

![A Feira da Lua e o sino reconstruído](docs/screenshots/vila-4.4.0.png)

## Campanha v4.3.0 — A Revolta das Pragas

Abra **AtaqueAHorta/jogar.bat** e escolha **História**. As novas pragas entram a partir da segunda onda da campanha principal. Também aparecem no Infinito e no Diário. O Pomar conserva suas espécies próprias.

### Caderno do Vô Tonico

Na Enciclopédia, abra **Bestiário**. Use as setas ou clique nas fichas. PgUp e PgDn alternam entre A Horta e A Revolta. Os dois botões do rodapé também trocam a página. As pistas ficam disponíveis desde o início. Cada uma das 12 novas fichas paga 6, 15 ou 30 Espólios na primeira vitória.

- A Rendeira Ácida marca o chão, o Caruncho de Brasa dispara ricochetes e o Pirilampo Polar cruza dois cristais. A rara Joaninha de Ouro rende 12 Espólios extras a cada derrota.
- O Elite Eco dispara um par de projéteis ondulantes. O Sísmico ergue raízes onde você estava.
- Na campanha principal, use **F** ou a ação de plantio do controle perto do selo enquanto a onda ainda estiver ativa. Na terceira onda, procure a Madre das Traças à esquerda. Na quinta, o Sineiro Oco à direita. Cada um muda o ataque na metade da vida e deixa um baú. Salvar durante o encontro preserva a vida restante.

### Formas finais e elementos

Os seis chefes principais ganham outra forma a 25% de vida. Repare nas marcas no solo e na dica que acompanha a transformação. A fase de fúria continua existindo.

O dash dá 1,2 segundo de disparos de gelo. Explosivos marcam com fogo e raios aplicam eletricidade. Alterne dois elementos no mesmo alvo em até 2,5 segundos para ganhar 50% de dano na segunda pancada e consumir a marca. Experimente Choque Térmico, Sobrecarga e Geada Elétrica. Os eventos Geada Azul e Fuligem Rubra mudam temporariamente os tiros e o ritmo das hordas.

No Windows, feche o jogo e substitua somente o [executável](https://github.com/ViniciusNoetzold/GardenFight/raw/refs/heads/main/AtaqueAHorta/AtaqueAHorta.exe) na pasta em que você já joga. Preserve os arquivos de progresso.

## Campanha v4.2.0 — O Pomar Esquecido

Abra **AtaqueAHorta/jogar.bat**, entre em **História** e clique em **Pomar [9]** no mapa. O capítulo opcional está disponível desde o início. O progresso do Pomar fica separado da campanha principal.

- Escolha a primeira fase com **1** ou use **C** para retomar o capítulo. As fases seguintes ficam disponíveis ao avançar. Escolher uma fase reinicia o trecho a partir da entrada salva.
- Em **O Varal de Luzes**, acenda os lampiões. Em **Água ao Contrário**, abra as comportas. Em **A Estufa das Seis**, solte as travas da Sentinela. Toque nos mecanismos indicados pela seta e derrote as pragas. Cada circuito dá um escudo e um baú ao fim da onda.
- Há duas passagens secretas. Siga o fio dourado antes de derrotar a última praga. Recuperar as duas fitas libera um epílogo especial.
- A Maçã Saltadora mergulha, a Mariposa do Canal lança sementes ondulantes e o Vigia de Corda usa ricochetes. O Pêndulo das Seis muda de sequência conforme a Sentinela perde vida.
- Há oito cenas novas e quatro temas musicais. A música da Sentinela ganha uma segunda camada durante a fúria.
- Ao vencer, equipe a **Chave de Latão** com **E** no mapa do Pomar ou na preparação da partida. Cada baú concede escudo e 25 de carga base da Ultimate. O equipamento vale para novas partidas de História e Infinito.
- No controle, use o botão de índice 6 (Back/Share) no mapa da História. No Pomar, navegue com o direcional, confirme com A, continue com Y e equipe a chave com X.

A versão local usa Python. Não há executável novo. Mantenha seus arquivos de progresso na pasta do jogo.

## Campanha v4.1.0 — Relíquias da Horta

**Abra AtaqueAHorta/jogar.bat** nesta pasta. Para manter o progresso, use a mesma pasta da versão 4.0.9. Esta atualização usa Python e não inclui um executável novo.

- Aperte **I** no combate, na pausa ou ao escolher uma carta. O Caderno de Tonico guarda sua mochila, a relíquia equipada, as histórias e as pistas de fusão. O combate fica pausado durante a leitura.
- Use **Tab** para alternar entre mochila e coleção, as setas ou a roda do mouse para navegar e **Esc** para voltar. No controle, abra a pausa e use Y. Na escolha de cartas, LB ou RB abre o caderno.
- Os cards comparam os atributos base antes e depois da escolha. O cenário, o brilho e a moldura indicam a raridade. Selecione com 1, 2 ou 3, com as setas e Enter ou com um clique. R troca a oferta quando houver trocas disponíveis.
- O Lampião de Vaga-lumes carrega a Ultimate a cada dash. O Carretel da Zu protege o Defensor ao usar a Ultimate. O Sino do Pomar e o Orvalho Lunar dão novos efeitos aos cristais de XP.
- Duas receitas secretas completam as dez fusões. Cada uma exige duas passivas no nível máximo e um baú. A fusão mantém os efeitos dos ingredientes e libera uma vaga. Consulte a coleção depois de descobrir a receita para ler o desfecho.
- As escolhas pendentes da campanha preservam as cartas de bônus e a quantidade de trocas ao retomar a partida.

## Campanha v4.0.9

Execute **AtaqueAHorta/jogar.bat** para jogar esta versão. Veja os ajustes de XP, Espólios e ondas e a correção da Ultimate no [histórico](CHANGELOG.md).

## Campanha v4.0.8

A corrida acompanha os passos do Defensor. Ele agora reage à aterrissagem, à coleta de itens e à vitória sobre os chefes. Cada skin tem um emblema próprio na esquiva e no especial.

![Estudo de poses do Defensor com Chapéu de Palha](docs/screenshots/poses-408.png)

Os inimigos reagem ao dano e mudam de ritmo em cada bioma. Observe os vínculos azuis do Guardião, o anel de cura do Florido e o alvo marcado antes de um mergulho.

![Novas elites e aviso de mergulho em uma cena de teste](docs/screenshots/elites-407.png)

A numeração da campanha segue a série 4.0.x. Esta edição inclui os recursos da edição Roguelike v5.2.0. Escolha **História → Mapa de fases** para iniciar ou retomar a aventura. O jogo salva o progresso na pasta do executável.

![Os sete mundos da campanha e duas etapas do Canteiro Zero](docs/screenshots/mundos-406.png)

## 📸 Galeria de Prints

### 🏡 Menu principal na edição Roguelike v5.2.0
<p align="center">
  <img src="docs/screenshots/menu.png" alt="Menu Principal — Ataque à Horta" width="880" />
</p>

### 🎯 Combate 360° & Mundos Vivos (Qualidade Gráfica ULTRA)
<p align="center">
  <img src="docs/screenshots/gameplay.png" alt="Combate 360° na Horta Ensolarada" width="880" />
</p>

### 🔥 Batalhas de Chefe com 2ª Fase (Fúria em 50% HP)
<p align="center">
  <img src="docs/screenshots/boss.png" alt="Batalha contra o Chefe General Pimentão em Fúria" width="880" />
</p>

### 🎩 Guarda-Roupa: 11 Personagens Únicos, 5 Miras & Easter Egg Secreto
<p align="center">
  <img src="docs/screenshots/skins.png" alt="Guarda-Roupa e Projéteis Exclusivos" width="880" />
</p>

### ⚙️ Configurações Completas (Qualidade Gráfica, Zoom com Lupa & Texto Clean)
<p align="center">
  <img src="docs/screenshots/settings.png" alt="Tela de Configurações" width="880" />
</p>

---

## ✨ Principais Recursos (v4.5.2)

### 🕹️ 4 Modos de Jogo
| Modo | Descrição |
| :--- | :--- |
| **Campanha** | **7 mundos, 21 fases e 63 estrelas**, com rotas alternativas, missões, mini-chefes, desafios opcionais e salvamento automático. |
| **Infinito** | Hordas acumulativas sem fim com chefes nas ondas `10, 20, 30` e a cada `15` ondas depois. Permite **escolher qualquer um dos 6 mapas** ou usar o modo **`ROTATIVO (5 ONDAS)`**! |
| **Desafio Diário** | Seed fixa por data (mesma skin, relíquia, praga e ondas para todos) + bônus diário de Espólios. |
| **Arcade** | *Boss Rush* direto contra os 6 chefes, no estilo clássico sem cartas. |

### 🎯 Combate 360° & 11 Personagens Exclusivos (+1 Secreto)
- **Mira Livre 360° (estilo *Cuphead*)** com **Linha de Mira opcional (`[L]`)** e **5 estilos animados de mira** (*Hotline Neon*, *Tática Dourada*, *Anel Arcano*, *Losango Real* e *Cruz Clássica*).
- **Cada personagem tem arma visível girando 360°, ataque único, Ultimate `[E]` exclusivo e sinergia passiva própria**:
  - **Clássico**, **Chapéu de Palha**, **Explorador**, **Casaco de Inverno**, **Detetive**, **Xerife da Horta** *(Duas Pistolas!)*, **Mago Botânico**, **Lorde da Horta**, **Espantalho Lendário**, **Cavaleiro Abóbora** e **Jardineiro Cyber**.
  - **Easter Egg Secreto (`[0x00] ???`)**: personagem oculto desbloqueado apenas ao completar **100% das skins padrão + 100% dos 21 troféus**.

### 🧬 Profundidade Roguelike
- **Sistema de Build com Limite Tático**: até **5 Ataques + 5 Passivas**, evoluindo para **Fusões de Nível Máximo** exclusivamente em **Baús de Tesouro** (roleta de recompensas).
- **Relíquias & Pragas**: personalize risco e recompensa antes de cada run.
- **Espantalho Mercador (Santuário)**: aparece a cada 5 ondas alternadas oferecendo pactos táticos.
- **Canteiros Vivos**: plante e colha Girassóis, Pimentas e Cactos automaticamente ao passar pelos canteiros.
- **Inimigos Aéreos & Terrestres Próprios**: Lesma Ácida, Gafanhoto Saltador, Formiga Explosiva e Tatu-Bola, além de 6 Chefes com mecânicas de arena na **2ª Fase (Fúria)**.

### 🎨 Gráficos, Câmera & Acessibilidade
- **4 Níveis de Qualidade Gráfica (`BAIXO`, `MÉDIO`, `ALTO`, `ULTRA`)**: ativa feixes de luz atmosférica (*god rays*), partículas ambientes em paralaxe, vinheta radial suave e *bloom* luminoso.
- **Zoom da Câmera (`85%` a `140%`)** com ícone de lupa (`-` / `+`) e mira 360° recalibrada automaticamente.
- **Textos de Combate (`COMPLETO` / `CLEAN`)**, **Modo Daltônico**, **Opacidade de Efeitos**, **Barra de DPS**, **Suporte a Controle (Gamepad)** e **Tela Cheia nativa 1080p (`F11`)**.

---

## 🎮 Controles

| Ação | Teclado / Mouse | Controle (Gamepad) |
| :--- | :--- | :--- |
| **Mover** | `A` / `D` ou `←` / `→` | Analógico Esq. / D-Pad |
| **Pular / Pulo Aéreo** | `ESPAÇO` / `W` / `↑` | `A` |
| **Descer da Plataforma** | `S` / `↓` | `↓` |
| **Mirar 360° & Atirar** | `Mouse` + `Clique Esq.` (ou `Z`) | Analógico Dir. + `RT` / `X` |
| **Dash** | `SHIFT` | `B` / `LB` |
| **Ultimate Exclusivo** | `E` | `Y` / `RB` |
| **Trocar Semente / Plantar** | `Scroll` / `Q` / `Clique Dir.` / `F` | `LT` |
| **Linha de Mira On/Off** | `L` | — |
| **Tela Cheia / Mudo / Pausa** | `F11` / `M` / `ESC` | `Start` |

---

## 🚀 Como Jogar

### ⬇️ Opção 1 — Jogar direto no Windows (sem instalar nada)
1. Baixe o executável **`AtaqueAHorta.exe`** pelo **[link direto](https://github.com/ViniciusNoetzold/GardenFight/raw/refs/heads/main/AtaqueAHorta/AtaqueAHorta.exe)**.
2. Dê um duplo clique em `AtaqueAHorta.exe` e bom jogo!

### 💻 Opção 2 — Rodar pelo Código-Fonte (Python)
```bash
git clone https://github.com/ViniciusNoetzold/GardenFight.git
cd GardenFight/AtaqueAHorta

python -m venv .venv
.venv\Scripts\activate          # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python main.py
```

---

## 📁 Estrutura Principal (`AtaqueAHorta/`)

```text
AtaqueAHorta/
├── main.py              # Loop principal, combate 360°, câmera/zoom, chefes e telas
├── bosses.py            # 6 chefes (com 2ª Fase Fúria), 6 biomas 16-bit e plataformas
├── ground_enemies.py    # 4 inimigos terrestres/melee exclusivos
├── ambient_life.py      # Fundos vivos animados por bioma (vaca, pássaros, moinho, vulcão...)
├── player_sprites.py    # 11 personagens + Easter Egg secreto, armas 360° e projéteis
├── upgrades.py          # Habilidades, passivas e Fusões de Nível Máximo
├── attacks.py           # Ataques orbitais, foices, chicotes e nuvens de esporos
├── chest_ui.py          # Baús de arena e roleta de recompensas/fusões
├── shrine_ui.py         # Espantalho Mercador (eventos de escolha entre ondas)
├── garden_beds.py       # Sistema de canteiros vivos (Girassol, Pimenta, Cacto)
├── meta_progression.py  # Espólios, Oficina de Melhorias Fixas, Skins e Conquistas
├── replay_systems.py    # Relíquias, Pragas, Conquistas e Desafio Diário
├── menu_scene.py        # Menu principal animado + seletor de mapa do Modo Infinito
├── settings_ui.py       # Configurações (Qualidade Gráfica, Zoom, Texto Clean, Áudio)
├── skins_ui.py          # Guarda-Roupa de Skins, Projéteis e 5 estilos de Mira
├── encyclopedia_ui.py   # Enciclopédia de Fusões, Bestiário e Troféus
├── gamepad_support.py   # Suporte a controles (Xbox / DualSense / genéricos)
├── build_release.ps1    # Script automatizado de build .exe + ZIP + GitHub Release
└── recursos/            # Ícone oficial, sprites base e trilha sonora
```

---

## 💡 Créditos & Licença

Desenvolvido por **Vinícius de Almeida Noetzold** (RA: 1138554) • Testador original: **Luís Eduardo Köche** (RA: 1138427).

*Originalmente criado como trabalho avaliativo para a disciplina de Algoritmos e Programação do curso de Ciência da Computação na Atitus Educação — Campus Santa Teresinha, e evoluído para uma edição roguelike completa.*

---

## 🏛️ Versão Original & Histórico

Quer ver como o projeto começou ou jogar a primeira versão acadêmica original? Acesse pelos botões abaixo:

<div align="center">

[![README Original](https://img.shields.io/badge/📄%20VER%20README%20ORIGINAL-4a3b5c?style=for-the-badge)](README_ORIGINAL.md)
[![Versão 1.0 Original (Download)](https://img.shields.io/badge/🎮%20VERSÃO%201.0%20ORIGINAL%20(RELEASE)-d97706?style=for-the-badge)](https://github.com/ViniciusNoetzold/GardenFight/releases/tag/v1.0.0)
[![Código-Fonte v1.0.0 no Git](https://img.shields.io/badge/🗂️%20CÓDIGO%20DA%20VERSÃO%201.0%20NO%20GIT-2563eb?style=for-the-badge)](https://github.com/ViniciusNoetzold/GardenFight/tree/v1.0.0)

</div>
