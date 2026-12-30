# Dunyoli — kichik ochiq dunyo o'yini
# Python 3 + pygame. PyCharm da pygame o'rnatilgan bo'lsin:
#   pip install pygame

import random
import sys

import pygame

# --- Sozlamalar ---
W, H = 960, 640
WORLD_W, WORLD_H = 2600, 2000
FPS = 60
COIN_COUNT = 25

# Ranglar
GRASS = (86, 158, 66)
GRASS_DARK = (74, 140, 56)
SAND = (214, 196, 140)
WATER = (58, 132, 190)
WATER_LIGHT = (86, 160, 214)
TREE_DARK = (36, 92, 46)
TREE = (52, 128, 60)
TRUNK = (110, 76, 46)
ROCK = (130, 134, 142)
ROCK_DARK = (96, 100, 108)
HOUSE = (196, 154, 100)
HOUSE_DARK = (150, 112, 68)
ROOF = (168, 66, 58)
DOOR = (92, 62, 40)
GOLD = (250, 204, 50)
GOLD_DARK = (200, 150, 20)
SKIN = (250, 210, 170)
SHIRT = (60, 110, 220)
SHIRT_DARK = (40, 80, 170)


class World:
    """Dunyo: daraxtlar, toshlar, ko'l, uy va tangalar."""

    def __init__(self):
        random.seed(7)
        self.trees = []
        self.rocks = []
        self.grass = []

        # Uy va ko'l hududlari
        self.house = pygame.Rect(300, 250, 240, 170)
        self.lake = pygame.Rect(1700, 1250, 560, 400)
        self.spawn = (700, 700)

        # Daraxtlar va toshlar (uy, ko'l va boshlanish joyidan uzoqroqda)
        for _ in range(140):
            x = random.randint(60, WORLD_W - 60)
            y = random.randint(60, WORLD_H - 60)
            if self._near_house(x, y, 80) or self._near_lake(x, y, 60):
                continue
            if (x - self.spawn[0]) ** 2 + (y - self.spawn[1]) ** 2 < 150 ** 2:
                continue
            if random.random() < 0.75:
                self.trees.append((x, y, random.randint(26, 40)))
            else:
                self.rocks.append((x, y, random.randint(14, 24)))

        # Maysalar (ko'rinish uchun)
        for _ in range(900):
            x = random.randint(0, WORLD_W)
            y = random.randint(0, WORLD_H)
            if self._in_lake(x, y) or self.house.collidepoint(x, y):
                continue
            self.grass.append((x, y, random.choice([3, 4, 5])))

        # Tangalar
        self.coins = []
        while len(self.coins) < COIN_COUNT:
            x = random.randint(120, WORLD_W - 120)
            y = random.randint(120, WORLD_H - 120)
            if self._near_house(x, y, 40) or self._in_lake(x, y, 20):
                continue
            self.coins.append([x, y, True])

    def _near_house(self, x, y, pad):
        return (self.house.left - pad < x < self.house.right + pad and
                self.house.top - pad < y < self.house.bottom + pad)

    def _near_lake(self, x, y, pad):
        return (self.lake.left - pad < x < self.lake.right + pad and
                self.lake.top - pad < y < self.lake.bottom + pad)

    def _in_lake(self, x, y, pad=0):
        r = self.lake
        cx = r.centerx
        cy = r.centery
        rx = r.width / 2.0 + pad
        ry = r.height / 2.0 + pad
        if rx <= 0 or ry <= 0:
            return False
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        return dx * dx + dy * dy < 1.0

    def blocked(self, x, y, radius=16):
        # Ko'l va uy
        if self._in_lake(x, y, radius):
            return True
        if self.house.inflate(radius * 2, radius * 2).collidepoint(x, y):
            return True
        # Daraxtlar
        for tx, ty, size in self.trees:
            if (x - tx) ** 2 + (y - ty) ** 2 < (radius + 14) ** 2:
                return True
        # Toshla
        for rx_, ry_, size in self.rocks:
            if (x - rx_) ** 2 + (y - ry_) ** 2 < (radius + size - 4) ** 2:
                return True
        # Dunyo chegarasi
        if x < radius or x > WORLD_W - radius or y < radius or y > WORLD_H - radius:
            return True
        return False


def make_font(size, bold=False):
    try:
        return pygame.font.SysFont("Arial", size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size + 2)


def draw_world(surface, world, cam_x, cam_y):
    surface.fill(GRASS)
    sx = -cam_x
    sy = -cam_y

    # Maysa izlari
    for gx, gy, gs in world.grass:
        px = gx + sx
        py = gy + sy
        if -10 < px < W + 10 and -10 < py < H + 10:
            pygame.draw.line(surface, GRASS_DARK, (px, py), (px, py - gs), 1)

    # Ko'l
    lx = world.lake.left + sx
    ly = world.lake.top + sy
    pygame.draw.ellipse(surface, SAND, (lx - 14, ly - 14, world.lake.width + 28, world.lake.height + 28))
    pygame.draw.ellipse(surface, WATER, (lx, ly, world.lake.width, world.lake.height))
    pygame.draw.ellipse(surface, WATER_LIGHT,
                        (lx + 50, ly + 40, world.lake.width // 3, world.lake.height // 4))

    # Toshla
    for rx_, ry_, size in world.rocks:
        px = rx_ + sx
        py = ry_ + sy
        if -50 < px < W + 50 and -50 < py < H + 50:
            pygame.draw.ellipse(surface, (60, 110, 48), (px - size, py + size - 6, size * 2, 8))
            pygame.draw.circle(surface, ROCK, (px, py), size)
            pygame.draw.circle(surface, ROCK_DARK, (px - size // 3, py - size // 3), max(3, size // 3))

    # Uy
    hx = world.house.left + sx
    hy = world.house.top + sy
    pygame.draw.rect(surface, HOUSE, (hx, hy + 50, world.house.width, world.house.height - 50))
    pygame.draw.rect(surface, HOUSE_DARK, (hx, hy + 50, world.house.width, world.house.height - 50), 3)
    # Tom
    pygame.draw.polygon(surface, ROOF, [(hx - 16, hy + 50), (hx + world.house.width // 2, hy - 26),
                                        (hx + world.house.width + 16, hy + 50)])
    # Eshik va deraza
    door_w = 44
    door_h = 70
    dx = hx + world.house.width // 2 - door_w // 2
    dy = hy + world.house.height - door_h
    pygame.draw.rect(surface, DOOR, (dx, dy, door_w, door_h))
    pygame.draw.circle(surface, GOLD, (dx + door_w - 10, dy + door_h // 2), 3)
    pygame.draw.rect(surface, (150, 200, 230), (hx + 28, hy + 76, 46, 40))
    pygame.draw.rect(surface, HOUSE_DARK, (hx + 28, hy + 76, 46, 40), 3)
    pygame.draw.line(surface, HOUSE_DARK, (hx + 51, hy + 76), (hx + 51, hy + 116), 2)
    pygame.draw.line(surface, HOUSE_DARK, (hx + 28, hy + 96), (hx + 74, hy + 96), 2)

    # Tangalar
    for cx, cy, taken in world.coins:
        if not taken:
            px = cx + sx
            py = cy + sy
            if -30 < px < W + 30 and -30 < py < H + 30:
                pygame.draw.circle(surface, GOLD_DARK, (px, py + 2), 11)
                pygame.draw.circle(surface, GOLD, (px, py), 10)
                pygame.draw.circle(surface, (255, 240, 160), (px - 3, py - 3), 3)

    # Daraxtlar
    for tx, ty, size in world.trees:
        px = tx + sx
        py = ty + sy
        if -80 < px < W + 80 and -100 < py < H + 80:
            pygame.draw.ellipse(surface, (60, 110, 48), (px - size, py + size - 8, size * 2, 12))
            pygame.draw.rect(surface, TRUNK, (px - 6, py, 12, size))
            pygame.draw.circle(surface, TREE_DARK, (px, py - 10), size)
            pygame.draw.circle(surface, TREE, (px - 6, py - 16), size - 4)


def draw_player(surface, px, py, face, step):
    pygame.draw.ellipse(surface, (60, 110, 48), (px - 16, py + 10, 32, 10))
    # Oyoqlar
    off = 4 if step else -4
    pygame.draw.rect(surface, SHIRT_DARK, (px - 9, py + 8 + off // 2, 7, 12))
    pygame.draw.rect(surface, SHIRT_DARK, (px + 2, py + 8 - off // 2, 7, 12))
    # Tana
    pygame.draw.circle(surface, SHIRT, (px, py), 16)
    pygame.draw.circle(surface, SHIRT_DARK, (px, py), 16, 2)
    # Bosh
    pygame.draw.circle(surface, SKIN, (px, py - 18), 11)
    pygame.draw.circle(surface, (60, 40, 30), (px, py - 26), 11)
    # Ko'zlar
    ex = px + face * 3
    pygame.draw.circle(surface, (30, 30, 30), (ex - 4, py - 18), 2)
    pygame.draw.circle(surface, (30, 30, 30), (ex + 4, py - 18), 2)


def draw_minimap(surface, world, player_x, player_y):
    mw, mh = 170, 130
    mx = W - mw - 14
    my = 14
    scale_x = mw / float(WORLD_W)
    scale_y = mh / float(WORLD_H)

    pygame.draw.rect(surface, (20, 40, 28), (mx - 4, my - 4, mw + 8, mh + 8))
    map_surf = pygame.Surface((mw, mh))
    map_surf.fill(GRASS)
    # Ko'l
    pygame.draw.ellipse(map_surf, WATER, (world.lake.left * scale_x, world.lake.top * scale_y,
                                          world.lake.width * scale_x, world.lake.height * scale_y))
    # Uy
    pygame.draw.rect(map_surf, ROOF, (world.house.left * scale_x, world.house.top * scale_y,
                                      world.house.width * scale_x, world.house.height * scale_y))
    # Tangalar
    for cx, cy, taken in world.coins:
        if not taken:
            pygame.draw.circle(map_surf, GOLD, (int(cx * scale_x), int(cy * scale_y)), 2)
    surface.blit(map_surf, (mx, my))
    pygame.draw.rect(surface, (230, 230, 230), (mx - 4, my - 4, mw + 8, mh + 8), 2)
    # O'yinchi
    pygame.draw.circle(surface, (255, 255, 255), (int(mx + player_x * scale_x), int(my + player_y * scale_y)), 4)
    pygame.draw.circle(surface, (220, 40, 40), (int(mx + player_x * scale_x), int(my + player_y * scale_y)), 2)


def main():
    pygame.init()
    pygame.display.set_caption("Dunyoli — ochiq dunyo")
    screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()

    world = World()
    player_x, player_y = world.spawn
    player_r = 16
    speed = 210.0
    sprint = 330.0
    face = 1
    walk_timer = 0.0
    step = False
    collected = 0
    won = False

    font = make_font(20, True)
    small = make_font(16)
    big = make_font(44, True)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        if dt > 0.05:
            dt = 0.05

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and won:
                    world = World()
                    player_x, player_y = world.spawn
                    collected = 0
                    won = False

        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1

        moving = dx != 0 or dy != 0
        if moving:
            length = (dx * dx + dy * dy) ** 0.5
            dx /= length
            dy /= length
            if dx != 0:
                face = 1 if dx > 0 else -1
            spd = sprint if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) else speed
            nx = player_x + dx * spd * dt
            ny = player_y + dy * spd * dt

            if not world.blocked(nx, ny, player_r):
                player_x, player_y = nx, ny
            else:
                if not world.blocked(nx, player_y, player_r):
                    player_x = nx
                if not world.blocked(player_x, ny, player_r):
                    player_y = ny

            walk_timer += dt
            if walk_timer > 0.18:
                walk_timer = 0.0
                step = not step
        else:
            step = False
            walk_timer = 0.0

        # Tangalarni yig'ish
        for coin in world.coins:
            if coin[2]:
                if (coin[0] - player_x) ** 2 + (coin[1] - player_y) ** 2 < 30 ** 2:
                    coin[2] = False
                    collected += 1
                    if collected >= len(world.coins):
                        won = True

        # Kamera
        cam_x = player_x - W / 2.0
        cam_y = player_y - H / 2.0
        if cam_x < 0:
            cam_x = 0
        if cam_y < 0:
            cam_y = 0
        if cam_x > WORLD_W - W:
            cam_x = WORLD_W - W
        if cam_y > WORLD_H - H:
            cam_y = WORLD_H - H

        # Chizish
        draw_world(screen, world, cam_x, cam_y)
        draw_player(screen, int(player_x - cam_x), int(player_y - cam_y), face, step)
        draw_minimap(screen, world, player_x, player_y)

        # Yuqori chapdagi yozuv
        hud = "Tangalar: %d / %d" % (collected, len(world.coins))
        hud_surf = font.render(hud, True, (255, 255, 255))
        hud_bg = pygame.Surface((hud_surf.get_width() + 24, hud_surf.get_height() + 12))
        hud_bg.set_alpha(150)
        hud_bg.fill((20, 30, 20))
        screen.blit(hud_bg, (14, 14))
        screen.blit(hud_surf, (26, 20))

        # Pastdagi maslahat
        hint = "WASD yoki strelkalar: yurish  |  Shift: yugurish  |  ESC: chiqish"
        hint_surf = small.render(hint, True, (255, 255, 255))
        hint_bg = pygame.Surface((hint_surf.get_width() + 24, hint_surf.get_height() + 12))
        hint_bg.set_alpha(140)
        hint_bg.fill((20, 30, 20))
        by = H - hint_bg.get_height() - 14
        screen.blit(hint_bg, (14, by))
        screen.blit(hint_surf, (26, by + 6))

        # G'alaba
        if won:
            win_surf = big.render("G'olib!", True, GOLD)
            sub = font.render("Barcha tangalarni yig'dingiz. R: yangi o'yin", True, (255, 255, 255))
            screen.blit(win_surf, (W // 2 - win_surf.get_width() // 2, H // 2 - 50))
            screen.blit(sub, (W // 2 - sub.get_width() // 2, H // 2 + 10))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
