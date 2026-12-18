def check_trail(g, pg):
    from story_menu import StoryMenu
    from campaign_path import CampaignPath
    g.selected_mode = "CAMPAIGN"
    g.start_new_game()
    for world in range(6):
        g._start_campaign_stage(world, show_story=False)
        g._enter_walkway("wave")
        p = g.walkway
        t = p.trail
        assert t and not t.support(0)
        legacy = p.dump(g)
        del legacy["trail"]
        assert not CampaignPath(g, "wave", legacy).trail.flags
        assert t.hit(g, t.crates[0]) and not t.hit(g, t.crates[0])
        g._place_walker(t.start+60)
        assert p.interact(g)
        assert t.hit(g, t.crates[1])
        g.save_current_game()
        g.continue_saved_game(StoryMenu(g).data["last"])
        p = g.walkway
        assert p.trail.flags == t.flags and p.trail.event == t.event
        t = p.trail
        assert t.hit(g, t.crates[2])
        g._place_walker(t.start+1410)
        g.player_y = t.bridge[-1].top-1
        g.player_vy = 130
        g.on_ground = False
        g.update_playing(1/60)
        assert g.on_ground and g.player_y == t.bridge[-1].top
        assert p.interact(g) and not p.interact(g)
        g._place_walker(t.start+1090)
        t.event = 1
        g.super_charge = g.super_max
        assert not p.interact(g, 1) and "choice" not in t.flags
        g.super_charge = 0
        g.garden_water = 0
        assert not p.interact(g, 1)
        t.event = world%3
        g.garden_water = g.garden_seeds = 2
        g.lives = g.max_lives-1
        assert p.interact(g, world//3) and not p.interact(g)
        g._place_walker(t.start+1770)
        assert p.interact(g) and "paid" in t.flags
        g.lives = g.max_lives
        g._garden_action()
        assert "camp" not in t.flags
        g.garden_water = 9
        assert not p.interact(g, 1)
        g.garden_water = 8
        assert p.interact(g, 1) and g.garden_water == 9 and not p.interact(g)
        g.draw_gameplay(g.screen)
        g.save_current_game()
        g.continue_saved_game(StoryMenu(g).data["last"])
        assert g.walkway.trail.flags == t.flags and not g.walkway.interact(g)


def check_scenery(g, pg):
    """A área visível deve ser pintada novamente em cada posição e zoom."""
    import living_garden
    import random

    settings = g.settings.copy()
    marker = (1, 254, 3)
    for world in range(8):
        g._init_run_state(show_story=False)
        if world >= 6:
            g.quest.set_route(g, ("zero","orchard")[world-6])
        g._start_campaign_stage(world%6,show_story=False)
        g._enter_walkway("world" if world<5 else "wave")
        path = g.walkway
        boxes = [p.rect.copy() for p in g.platforms]
        for zoom in (85,100,140):
            g.settings.update(camera_zoom=zoom,particles_enabled=zoom!=85,animations_enabled=zoom!=85)
            for offset in (0,1919,1921,2900,3840):
                path.camera_x = offset
                g._place_walker(offset+960)
                _, rect, _ = g._get_camera_transform()
                g.world_surface.fill(marker,rect)
                g.draw_gameplay(g.screen)
                for x in (rect.left,rect.centerx,rect.right-1):
                    assert g.world_surface.get_at((x,rect.centery))[:3]!=marker,(world,zoom,offset)
                assert g.arena_surface.get_alpha() is None
        assert boxes==[p.rect for p in g.platforms]
        state=random.getstate()
        samples=[]
        for origin in (0,210,path.arrival):
            layer=pg.Surface((1920,1080))
            living_garden.depth(layer,world,origin)
            samples.append(pg.image.tostring(layer.subsurface((0,748,1920,248)),"RGB"))
        assert state==random.getstate() and samples[0]==samples[2]!=samples[1]
    g.settings.update(settings)
    print("OK: seis mundos, Zero e Pomar, transições, paralaxe, zoom 85/100/140 e plataformas.")
