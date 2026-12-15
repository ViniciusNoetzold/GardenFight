"""Contatos do Defensor com os blocos sólidos da arena."""
HALF_WIDTH = 18
HEIGHT = 62


def inside(x, feet, blocks):
    return any(x + HALF_WIDTH > block.left and x - HALF_WIDTH < block.right
               and feet > block.top and feet - HEIGHT < block.bottom for block in blocks)


def clear_overlap(x, feet, blocks, left, right, ground):
    if not inside(x,feet,blocks):
        return x, feet
    candidates = []
    for block in blocks:
        if feet > block.top and feet - HEIGHT < block.bottom:
            for side in (block.left-HALF_WIDTH, block.right+HALF_WIDTH):
                if left<=side<=right and not inside(side,feet,blocks):
                    candidates.append((side,feet))
        if block.left-HALF_WIDTH < x < block.right+HALF_WIDTH:
            for height in (block.top,block.bottom+HEIGHT):
                if height<=ground and not inside(x,height,blocks):
                    candidates.append((x,height))
    return min(candidates,key=lambda pos: abs(pos[0]-x)+abs(pos[1]-feet)) if candidates else (x,feet)


def horizontal(x, target, feet, blocks):
    """Escolhe o primeiro contato no sentido do movimento, inclusive no dash."""
    walls = [block for block in blocks if feet>block.top and feet-HEIGHT<block.bottom]
    if target>x:
        return min((block.left-HALF_WIDTH for block in walls
                    if x<=block.left-HALF_WIDTH<target),default=target)
    return max((block.right+HALF_WIDTH for block in walls
                if target<block.right+HALF_WIDTH<=x),default=target)


def vertical(x, feet, target, blocks):
    spans = [block for block in blocks if block.left-HALF_WIDTH < x < block.right+HALF_WIDTH]
    if target>=feet:
        return min((block.top for block in spans if feet<=block.top<=target),default=None)
    return max((block.bottom+HEIGHT for block in spans
                if target<=block.bottom+HEIGHT<=feet),default=None)
