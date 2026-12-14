<div align="center">

<img src="AtaqueAHorta/recursos/gameIcon.png" alt="Ataque à Horta Logo" width="136" height="136" />

# 🥕 Ataque à Horta — Edição Roguelike

**Um action-roguelike 2D em pixel art com mira livre 360°, 11 personagens jogáveis únicos (+1 Easter Egg secreto), 6 chefes com 2ª fase de Fúria, fusões de habilidades estilo *Vampire Survivors* e mundos vivos.**

[![Versão](https://img.shields.io/badge/versão-v4.0.8-f5b82e?style=for-the-badge)](https://github.com/ViniciusNoetzold/GardenFight/releases/latest)
[![Download Windows](https://img.shields.io/badge/Download-.EXE%20Windows-2ea44f?style=for-the-badge&logo=windows)](https://github.com/ViniciusNoetzold/GardenFight/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6-1e824c?style=for-the-badge)](https://www.pygame.org/)

[⬇️ Baixar Executável (v4.0.8)](https://github.com/ViniciusNoetzold/GardenFight/releases/latest) • [📸 Prints do Jogo](#-galeria-de-prints) • [🎮 Controles](#-controles) • [📜 Changelog](CHANGELOG.md) • [🏛️ Versão 1.0 Original](#-versão-original--histórico)

</div>

---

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

## ✨ Principais Recursos (v4.0.8)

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
1. Baixe o executável **`AtaqueAHorta.exe`** (ou o `.zip`) na página de **[Releases](https://github.com/ViniciusNoetzold/GardenFight/releases/latest)**.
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
