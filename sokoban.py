# Sokoban - Python Programlama final projesi
# Kursun Part 14'teki Sokoban oyunu temel alınmıştır.
# Eklenen özellik: oyun 3 seviyeden oluşur (seviye sistemi).

import copy
import pygame

# Haritadaki sayıların anlamları (kurstaki ile aynı)
FLOOR = 0             # zemin
WALL = 1              # duvar
TARGET = 2            # hedef
BOX = 3               # kutu
ROBOT = 4             # robot
BOX_ON_TARGET = 5     # hedefteki kutu  (2 + 3)
ROBOT_ON_TARGET = 6   # hedefteki robot (2 + 4)


class Level:
    """Bir seviye: haritası, hamle sayısı ve oyunun kuralları."""

    def __init__(self, name, start_map):
        self.name = name
        self.start_map = start_map
        self.reset()

    def reset(self):
        # Başlangıç haritası bozulmasın diye kopyası ile oynanır
        self.map = copy.deepcopy(self.start_map)
        self.moves = 0

    def find_robot(self):
        for y in range(len(self.map)):
            for x in range(len(self.map[y])):
                if self.map[y][x] in [ROBOT, ROBOT_ON_TARGET]:
                    return (y, x)

    def move(self, move_y, move_x):
        if self.is_solved():
            return

        robot_old_y, robot_old_x = self.find_robot()
        robot_new_y = robot_old_y + move_y
        robot_new_x = robot_old_x + move_x

        if self.map[robot_new_y][robot_new_x] == WALL:
            return

        if self.map[robot_new_y][robot_new_x] in [BOX, BOX_ON_TARGET]:
            box_new_y = robot_new_y + move_y
            box_new_x = robot_new_x + move_x

            if self.map[box_new_y][box_new_x] in [WALL, BOX, BOX_ON_TARGET]:
                return

            self.map[robot_new_y][robot_new_x] -= BOX
            self.map[box_new_y][box_new_x] += BOX

        self.map[robot_old_y][robot_old_x] -= ROBOT
        self.map[robot_new_y][robot_new_x] += ROBOT

        self.moves += 1

    def is_solved(self):
        # Boş hedef ya da üstünde robot duran hedef kalmadıysa seviye bitmiştir
        for row in self.map:
            if TARGET in row or ROBOT_ON_TARGET in row:
                return False
        return True


class Sokoban:
    """Oyunun penceresi: tuşları okur, ekranı çizer, seviyeler arasında geçiş yapar."""

    def __init__(self):
        pygame.init()

        self.load_images()
        self.create_levels()
        self.level_number = 0          # şu anki seviye (0 = ilk seviye)

        self.height = len(self.level().map)
        self.width = len(self.level().map[0])
        self.scale = self.images[0].get_width()

        window_height = self.scale * self.height
        window_width = self.scale * self.width
        self.window = pygame.display.set_mode((window_width, window_height + self.scale))

        self.game_font = pygame.font.SysFont("Arial", 24)
        self.clock = pygame.time.Clock()

        pygame.display.set_caption("Sokoban")

    def load_images(self):
        # Görseller harita kodlarıyla aynı sırada: images[0] zemin, images[1] duvar ...
        self.images = []
        for name in ["floor", "wall", "target", "box", "robot", "done", "target_robot"]:
            self.images.append(pygame.image.load("images/" + name + ".png"))

    def create_levels(self):
        # Tüm seviyeler aynı boyutta (7 satır, 17 sütun), dış kısımlar duvar
        self.levels = [
            Level("İkizler", [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 0, 2, 3, 3, 2, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 0, 0, 4, 0, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 0, 2, 3, 3, 2, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]),
            Level("Dört Köşe", [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 2, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 0, 0, 3, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 2, 3, 4, 3, 2, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 0, 0, 3, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 2, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]),
            Level("Kursun Haritası", [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
                [1, 2, 3, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 0, 0, 0, 1],
                [1, 0, 0, 1, 2, 3, 0, 2, 3, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 0, 4, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]),
        ]

    def level(self):
        # Şu an oynanan seviye nesnesi
        return self.levels[self.level_number]

    def is_last_level(self):
        return self.level_number == len(self.levels) - 1

    def next_level(self):
        if not self.is_last_level():
            self.level_number += 1
            self.level().reset()

    def main_loop(self):
        while True:
            self.check_events()
            self.draw_window()
            self.clock.tick(60)

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.level().move(0, -1)
                if event.key == pygame.K_RIGHT:
                    self.level().move(0, 1)
                if event.key == pygame.K_UP:
                    self.level().move(-1, 0)
                if event.key == pygame.K_DOWN:
                    self.level().move(1, 0)

                if event.key == pygame.K_F2:
                    self.level().reset()
                if event.key == pygame.K_RETURN and self.level().is_solved():
                    self.next_level()
                if event.key == pygame.K_ESCAPE:
                    exit()

            if event.type == pygame.QUIT:
                exit()

    def draw_window(self):
        level = self.level()
        self.window.fill((0, 0, 0))

        for y in range(self.height):
            for x in range(self.width):
                square = level.map[y][x]
                self.window.blit(self.images[square], (x * self.scale, y * self.scale))

        text_y = self.height * self.scale + 10
        self.draw_text(f"Seviye {self.level_number + 1}/{len(self.levels)}: {level.name}", 25, text_y)
        self.draw_text(f"Hamle: {level.moves}", 330, text_y)
        self.draw_text("F2 = yeniden   Esc = çıkış", 520, text_y)

        if level.is_solved():
            if self.is_last_level():
                self.draw_message("Tebrikler, tüm seviyeleri bitirdin!")
            else:
                self.draw_message("Seviye tamamlandı! Enter = sonraki seviye")

        pygame.display.flip()

    def draw_text(self, message, x, y):
        text = self.game_font.render(message, True, (255, 0, 0))
        self.window.blit(text, (x, y))

    def draw_message(self, message):
        # Mesajı oyun alanının ortasına, siyah bir kutunun üstüne yazar
        text = self.game_font.render(message, True, (255, 0, 0))
        text_x = self.scale * self.width / 2 - text.get_width() / 2
        text_y = self.scale * self.height / 2 - text.get_height() / 2
        pygame.draw.rect(self.window, (0, 0, 0), (text_x, text_y, text.get_width(), text.get_height()))
        self.window.blit(text, (text_x, text_y))


if __name__ == "__main__":
    game = Sokoban()
    game.main_loop()
