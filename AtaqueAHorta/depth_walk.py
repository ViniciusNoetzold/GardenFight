"""Plano de chão em células. A câmera comprime só o eixo de profundidade."""
from collections import deque
from heapq import heappush, heappop
import pygame as pg

V = pg.Vector2


class Ground:
    def __init__(self, size, obstacles, start, tile=(24,18)):
        self.bounds = pg.Rect((0,0),size)
        self.obstacles = tuple(pg.Rect(r) for r in obstacles)
        self.tile = V(tile)
        self.pos = V(start)
        self.look = V(0,1)
        self.path = deque()
        self.left = self.moving = False

    def clear(self, point):
        cell = tuple(round(n) for n in point)
        return self.bounds.collidepoint(cell) and not any(r.collidepoint(cell) for r in self.obstacles)

    def go(self, target):
        """A* sem cortar as quinas. O clique em obstáculo escolhe a borda."""
        start = tuple(map(round,self.pos))
        goal = tuple(map(round,target))
        if not self.clear(goal):
            goal = min(((x,y) for x in range(self.bounds.width) for y in range(self.bounds.height)
                        if self.clear((x,y))), key=V(goal).distance_squared_to)
        queue = [(0,0,start)]
        costs = {start:0}
        prev = {}
        while queue:
            _,cost,cell = heappop(queue)
            if cell == goal:
                route = deque()
                while cell != start:
                    route.appendleft(V(cell))
                    cell = prev[cell]
                if self.pos != start:
                    route.appendleft(V(start))
                self.path = route
                return True
            if costs[cell] < cost:
                continue
            x,y = cell
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
                p = x+dx,y+dy
                new = cost+(14 if dx and dy else 10)
                if new >= costs.get(p,1e9) or not self.clear(p):
                    continue
                if dx and dy and not (self.clear((x+dx,y)) and self.clear((x,y+dy))):
                    continue
                prev[p],costs[p] = cell,new
                a,b = abs(goal[0]-p[0]),abs(goal[1]-p[1])
                heappush(queue,(new+10*max(a,b)+4*min(a,b),new,p))
        return False

    def step(self, direction, distance):
        old = self.pos.copy()
        if direction:
            self.path.clear()
            unit = direction.normalize()
            # Pequenos passos, com deslizamento contra paredes e margens.
            while distance > 0:
                d = unit*min(distance,.25)
                if self.clear(self.pos+(d.x,0)):
                    self.pos.x += d.x
                if self.clear(self.pos+(0,d.y)):
                    self.pos.y += d.y
                distance -= .25
        else:
            while self.path and distance > 0:
                delta = self.path[0]-self.pos
                length = delta.length()
                if length > distance:
                    self.pos += delta*(distance/length)
                    break
                self.pos = self.path.popleft()
                distance -= length
        self.moving = self.pos != old
        if self.moving:
            self.look = self.pos-old
        if old.x != self.pos.x:
            self.left = self.pos.x < old.x

    def project(self, point):
        return V(point).elementwise()*self.tile

    def camera(self, anchor):
        focus = self.project(self.pos)-anchor
        return V(round(focus.x),round(focus.y))

    def unproject(self, point, camera):
        return (V(point)+camera).elementwise()/self.tile
