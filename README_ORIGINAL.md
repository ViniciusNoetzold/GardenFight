##Testador do jogo: Luís Eduardo Köche RA:1138427


# 🎮 Ataque à Horta

**Ataque à Horta** é um jogo interativo de desvio de projéteis desenvolvido em Python com a biblioteca Pygame. Controle um personagem que deve sobreviver a um ataque inimigo, acumulando a maior pontuação possível. O jogo se destaca por funcionalidades como reconhecimento de voz para entrada de nome e síntese de fala, tornando a experiência mais imersiva e acessível.

---

## ✨ Principais Funcionalidades (v3.0.0)

- **3 Modos de Jogo:** Campanha com história e 6 chefes, **Modo Infinito** com hordas crescentes acumulativas (chefes nas ondas 10, 20, 30 e a cada 15 ondas depois) e Arcade Puro.
- **Evoluções / Fusões de Build (estilo Vampire Survivors):** 18 habilidades rebalanceadas e **7 Fusões de Nível Máximo** (*Tempestade Solar*, *Lança Solar*, *Cometa Supernova*, *Prisma Teleguiado*, *Ira do Olimpo*, *Bastião Sagrado* e *Ceifa Vampírica*).
- **Espólios & Oficina de Melhorias Fixas:** ganhe Espólios ao fim de cada partida para comprar **8 upgrades permanentes** que fortalecem seu herói entre runs.
- **Guarda-Roupa com 8 Skins & Projéteis Exclusivos:** desbloqueie 7 novos conjuntos de casacos e chapéus, cada um liberando seu próprio projétil pixel-art com efeito único em combate.
- **Cenários 16-bit & Áudio Reformulado:** 6 biomas ricos com céus em camadas, plataformas detalhadas, proporções equilibradas, trilha sonora e efeitos sonoros orgânicos.
- **Reconhecimento de Voz, Síntese de Fala (TTS) e Histórico:** entrada de nickname por voz, narração opcional e ranking salvo em `log.dat`.

---

## 🛠️ Tecnologias Utilizadas

- **[Python](https://www.python.org/)**: Linguagem de programação principal.
- **[Pygame](https://www.pygame.org/)**: Biblioteca para desenvolvimento de jogos.
- **[pyttsx3](https://pypi.org/project/pyttsx3/)**: Conversão de texto em voz (Text-to-Speech).
- **[SpeechRecognition](https://pypi.org/project/SpeechRecognition/)**: Reconhecimento de fala.
- **[PyAudio](https://pypi.org/project/PyAudio/)**: Backend para captura de áudio do microfone.
- **[Tkinter](https://docs.python.org/3/library/tkinter.html)**: Para a janela de entrada de texto como alternativa à voz.

---

## 🚀 Instalação e Execução

### ⬇️ Jogar agora no Windows (Executável pronto)
Você pode jogar diretamente sem instalar Python ou dependências:
- Baixe o arquivo **`AtaqueAHorta.exe`** na página de **[Releases](https://github.com/ViniciusNoetzold/GardenFight/releases/latest)** (ou diretamente em [`AtaqueAHorta/AtaqueAHorta.exe`](AtaqueAHorta/AtaqueAHorta.exe)) e dê um duplo clique para jogar.

### 💻 Rodar pelo código-fonte
Siga os passos abaixo para configurar e rodar o projeto em sua máquina.

**1. Clone o repositório:**
```bash
git clone https://github.com/ViniciusNoetzold/GardenFight.git
cd ataque-a-horta
```

**2. Crie e ative um ambiente virtual (recomendado):**
```bash
# Criar o ambiente
python -m venv venv

# Ativar no Windows
venv\Scripts\activate

# Ativar no Linux/macOS
source venv/bin/activate
```

**3. Instale as dependências:**
```bash
pip install -r requirements.txt
```
> **ℹ️ Nota para usuários Linux:**
> Caso encontre problemas com as bibliotecas `tkinter` ou `pyaudio`, pode ser necessário instalar pacotes adicionais no seu sistema. Para distribuições baseadas em Debian (como Ubuntu), use o comando:
> ```bash
> sudo apt-get update
> sudo apt-get install python3-tk portaudio19-dev python3-pyaudio
> ```

**4. Execute o jogo:**
```bash
python main.py
```
---

## 📁 Estrutura do Projeto (`AtaqueAHorta/`)
```
AtaqueAHorta/
├── main.py              # Loop principal, combate, hordas e telas
├── bosses.py            # 6 chefes, mapas 16-bit, plataformas e inimigos temáticos
├── upgrades.py          # 18 habilidades balanceadas + 7 Evoluções/Fusões (Vampire Survivors)
├── meta_progression.py  # Espólios, melhorias fixas, desbloqueio de skins e curva de hordas
├── meta_shop_ui.py      # Interface da Oficina de Melhorias Fixas
├── player_sprites.py    # 8 skins (casacos/chapéus), animações e projéteis exclusivos
├── skins_ui.py          # Interface do Guarda-Roupa de Skins & Projéteis
├── menu_scene.py        # Cena animada do menu principal
├── pixel_art.py         # Sprites, componentes de UI e síntese de áudio orgânico (RetroSFX)
├── settings_ui.py       # Tela de configurações e persistência em config.json
├── save_system.py       # Salvamento/continuação de partida em andamento
├── comandos.py          # Funções auxiliares (voz e ranking)
├── jogar_dev.bat        # Atalho para rodar direto pelo ambiente Python/.venv
├── requirements.txt     # Lista de dependências do projeto
└── recursos/            # Assets originais (imagens, ícones e música)
```

---

## 🗺️ Roadmap & Próximos Passos

Confira o plano completo de evoluções futuras (Baús com Roleta, Elites, Febre da Horta, Canteiros Vivos, Conquistas, Relíquias e mais) em [`ROADMAP.md`](ROADMAP.md).

---

## 📜 Licença

Sinta-se à vontade para usar, modificar e distribuir para fins educacionais e pessoais.

---

## 💡 Créditos

Desenvolvido por **Vinícius de Almeida Noetzold** (RA: 1138554).

*Projeto criado como trabalho avaliativo para a disciplina de Algoritmos e Programação do curso de Ciência da Computação na Atitus Educação - Campus Santa Teresinha.*
