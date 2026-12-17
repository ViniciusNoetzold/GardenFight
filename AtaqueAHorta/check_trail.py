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
        t.event = world%3
        g.garden_water = g.garden_seeds = 2
        g.lives = g.max_lives-1
        assert p.interact(g, world//3) and not p.interact(g)
        g._place_walker(t.start+1770)
        assert p.interact(g) and "paid" in t.flags
        assert p.interact(g, 1) and not p.interact(g)
        g.draw_gameplay(g.screen)
        g.save_current_game()
        g.continue_saved_game(StoryMenu(g).data["last"])
        assert g.walkway.trail.flags == t.flags and not g.walkway.interact(g)
