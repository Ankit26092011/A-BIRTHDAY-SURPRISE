import pygame
import sys
import random
import math

WIDTH, HEIGHT = 900, 650
BG_COLOR = (18, 18, 22)
STRAND_COLOR = (170, 175, 190)
TIP_COLOR = (245, 205, 110)
MOUSE_DOT_COLOR = (235, 235, 235)

GRAVITY = 0.4
FRICTION = 0.98
MOUSE_RADIUS = 130
CONSTRAINT_ITERATIONS = 4


class Vector:
    def init(self, x=0.0, y=0.0):
        self.x = x
        self.y = y

    @staticmethod
    def sub(a, b):
        return Vector(a.x - b.x, a.y - b.y)

    def add(self, v):
        self.x += v.x
        self.y += v.y
        return self

    def mult(self, s):
        self.x *= s
        self.y *= s
        return self

    def set_xy(self, x, y):
        self.x, self.y = x, y


class Point:
    def init(self, x, y, pinned=False):
        self.pos = Vector(x, y)
        self.old_pos = Vector(x, y)
        self.pinned = pinned

    def update(self, mouse_pos):
        if self.pinned:
            return

        vel = Vector.sub(self.pos, self.old_pos)
        self.old_pos.set_xy(self.pos.x, self.pos.y)

        vel.mult(FRICTION)
        vel.add(Vector(0, GRAVITY))

        dx = mouse_pos.x - self.pos.x
        dy = mouse_pos.y - self.pos.y
        dist = math.hypot(dx, dy) or 0.0001
        direction = Vector(dx / dist, dy / dist)
        force = max((MOUSE_RADIUS - dist) / MOUSE_RADIUS, 0)

        if force > 0.6:
            self.pos.set_xy(mouse_pos.x, mouse_pos.y)
        else:
            self.pos.add(vel)
            self.pos.add(direction.mult(force))


class Strand:
    def init(self, x, y, num_points, segment_len):
        self.segment_len = segment_len
        self.points = [Point(x, y + i * segment_len, pinned=(i == 0))
                        for i in range(num_points)]

    def constrain(self):
        for i in range(len(self.points) - 1):
            p1, p2 = self.points[i], self.points[i + 1]
            dx = p2.pos.x - p1.pos.x
            dy = p2.pos.y - p1.pos.y
            dist = math.hypot(dx, dy) or 0.0001
            diff = (dist - self.segment_len) / dist
            off_x, off_y = dx * 0.5 * diff, dy * 0.5 * diff
            if not p1.pinned:
                p1.pos.x += off_x
                p1.pos.y += off_y
            if not p2.pinned:
                p2.pos.x -= off_x
                p2.pos.y -= off_y

    def update(self, mouse_pos):
        for p in self.points:
            p.update(mouse_pos)
        for _ in range(CONSTRAINT_ITERATIONS):
            self.constrain()

    def draw(self, surface):
        pts = [(p.pos.x, p.pos.y) for p in self.points]
        if len(pts) > 1:
            pygame.draw.lines(surface, STRAND_COLOR, False, pts, 1)
        tip = pts[-1]
        pygame.draw.circle(surface, TIP_COLOR, (int(tip[0]), int(tip[1])), 3)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Hair / Grass Verlet Physics")
    clock = pygame.time.Clock()

    strands = []
    for _ in range(70):
        x = random.randint(40, WIDTH - 40)
        num_points = random.randint(14, 22)
        strands.append(Strand(x, 0, num_points, segment_len=14))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        mx, my = pygame.mouse.get_pos()
        mouse_pos = Vector(mx, my)

        screen.fill(BG_COLOR)
        for strand in strands:
            strand.update(mouse_pos)
            strand.draw(screen)

        pygame.draw.circle(screen, MOUSE_DOT_COLOR, (mx, my), 6)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if name == "main":
    main()
