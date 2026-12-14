"""Rota de cada mundo. O número da onda continua compatível com os saves."""
import pygame

from pixel_art import COL_GOLD, COL_CREAM, COL_OUTLINE, crop_and_scale, draw_text_outlined


PHASES = (
    ("Café da Manhã Interrompido", "Defenda o Galinheiro", "A Marcha das Cenouras"),
    ("Esporos no Ar", "A Rima Perdida", "Corredor de Samambaias"),
    ("Forasteiro na Cidade", "Duelo ao Entardecer", "Lágrimas Ácidas"),
    ("Chão Quente", "Linha de Gelo", "A Fábrica de Pimenta"),
    ("Descida", "As Ruínas", "O Selo Rachado"),
    ("Sob a Lua Cheia", "A Guarda Real", "O Poste Vazio"),
    ("Memória Corrompida", "Raiz do Mundo", "Escuridão Absoluta"),
)
# Limites das três fases dentro das cinco ondas de cada mundo.
WAVES = ((1, 2), (3, 4), (5,))


def phase_number(wave):
    return next(n for n, waves in enumerate(WAVES, 1) if wave in waves)


def phase_label(stage, wave):
    phase = phase_number(wave)
    return f"{stage + 1}-{phase}  {PHASES[stage][phase - 1]}"


def route_progress(wave, fraction):
    phase = phase_number(wave)
    waves = WAVES[phase - 1]
    return (phase - 1 + (waves.index(wave) + fraction) / len(waves)) / len(WAVES)


class CampaignMap:
    def __init__(self):
        self.icons = {}

    def icon(self, sprite, height=32):
        key = (sprite, height)
        if key not in self.icons:
            self.icons[key] = crop_and_scale(sprite, height)
        return self.icons[key]

    def draw(self, surface, box, game):
        wave = game.campaign_wave
        stage = 6 if game.quest.route=="zero" else game.stage_index
        progress = route_progress(wave,game.wave_progress) if game.campaign_phase=="WAVES" else 1.
        title = phase_label(stage,wave)
        if game.stage_exit_open:
            title = "Caminho livre! Avance para a direita"
        left,right = box.left+8,box.right-56
        y = box.bottom-12
        x = round(left+(right-left)*progress)
        draw_text_outlined(surface,title,game.font_body,COL_CREAM,((left+right-134)//2,box.y+13),center=True,offset=1)
        detail = f"Onda {wave}/5   •   {int(progress*100)}%"
        draw_text_outlined(surface,detail,game.font_small,COL_GOLD,(right-62,box.y+13),center=True,offset=1)
        pygame.draw.line(surface,(93,78,98),(left,y),(right,y),6)
        pygame.draw.line(surface,(97,228,171),(left,y),(x,y),6)
        for i in range(4):
            pos = (round(left+i*(right-left)/3),y)
            pygame.draw.circle(surface,COL_OUTLINE,pos,7)
            pygame.draw.circle(surface,COL_GOLD if pos[0]<=x else (164,142,121),pos,5)
        boss = self.icon(game.current_boss()["frames"][0],38)
        surface.blit(boss,boss.get_rect(center=(right+34,box.centery)))
        hero = self.icon(game.player_img_right,26)
        surface.blit(hero,hero.get_rect(midbottom=(x,y+8)))
