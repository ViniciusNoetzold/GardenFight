# Onde paramos

**Versão v4.7.0 pelo jogar.bat · Polimento da campanha**

- **Passo 1 concluído.** As ondas e travessias dos mundos 1, 3 e 6 foram comparadas com duas builds. A onda 5 do Mundo 3 ainda merece uma sessão manual com uma build mais simples.
- **Passo 2 concluído.** Os perigos anunciados ganharam símbolos, sons e contagens. O HUD mostra as pragas restantes e o objetivo obrigatório.
- **Passo 3 concluído.** O mapa distingue a retomada da campanha e a retomada de um replay. Os testes cobrem ondas, travessias, expedições e chefes com checkpoints novos e legados.

- **Passo 4**. Oficina do K-7, filtro do bestiário, comparação inicial de relíquias e cartas da Vó Zu. A regressão em check_campaign.py reproduz uma derrota, três ensaios e a esquiva do mesmo perigo na campanha.

- **Passo 5**. Combate refinado. Na fase 3-3 com a skin clássica e semente 454, o dash seguido de repouso passou de 265,09 / 283,08 / 283,05 para 237,6 unidades a 30 / 60 / 120 FPS. A frenagem a 60 FPS passou de 12,52 para 5,89 unidades. O teste usa terreno plano e mede a partir da soltura da direção após 20 quadros de corrida.

- **Passo 6**. A Horta Viva. Seis sinos e fitas, vegetação por progresso, animais, clima, profundidade e percussão adaptativa. check_living testa os seis disparos, o perfil salvo, as cartas, os efeitos reduzidos e a percussão.

- **Passo 7**. O Lado B. Após os seis sinos, abra a Vila e pressione P. O teste check_descent cobre a entrada, o caminho pelas três galerias, a retomada, as transformações e o epílogo. O progresso fica em side_b no perfil.

## Próximo passo · Ajuste da descida

Veja [Próximas versões](PROXIMAS_VERSOES.md) para retomar os testes e planejar a 4.8.0 — O Retorno de Tonico.

Jogar a Mina das Vozes e a luta contra o Zelador com controle físico. Avaliar a duração das pontes, o contraste dos avisos e a recarga do eco antes de ajustar os tempos.
