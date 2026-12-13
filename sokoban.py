# Sokoban - Python Programlama final projesi
# Kursun Part 14'teki Sokoban oyunu temel alınmıştır.
# Eklenen özellik: oyun 3 seviyeden oluşur (seviye sistemi).

import copy
import pygame

# Harita kodları (kurstaki ile aynı):
# 0 = zemin, 1 = duvar, 2 = hedef, 3 = kutu, 4 = robot,
# 5 = hedefteki kutu, 6 = hedefteki robot


class Level:
    """Bir seviyenin adını ve başlangıç haritasını saklar."""

    def __init__(self, name, start_map):
        self.name = name
        self.start_map = start_map

    def get_map(self):
        # Başlangıç haritası bozulmasın diye kopyası verilir
        return copy.deepcopy(self.start_map)


class Sokoban:
    def __init__(self):
        pygame.init()

        self.load_images()
        self.create_levels()
        self.level_number = 0          # şu anki seviye (0 = ilk seviye)
        self.new_game()

        self.height = len(self.map)
        self.width = len(self.map[0])
        self.scale = self.images[0].get_width()

        window_height = self.scale * self.height
        window_width = self.scale * self.width
        self.window = pygame.display.set_mode((window_width, window_height + self.scale))

        self.game_font = pygame.font.SysFont("Arial", 24)

        pygame.display.set_caption("Sokoban")

        self.main_loop()

    def load_images(self):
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

    def new_game(self):
        # Şu anki seviyenin haritası baştan yüklenir
        self.map = self.levels[self.level_number].get_map()
        self.moves = 0

    def next_level(self):
        # Son seviyede değilsek bir sonraki seviyeye geçilir
        if self.level_number < len(self.levels) - 1:
            self.level_number += 1
            self.new_game()

    def last_level(self):
        return self.level_number == len(self.levels) - 1

    def main_loop(self):
        while True:
            self.check_events()
            self.draw_window()

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.move(0, -1)
                if event.key == pygame.K_RIGHT:
                    self.move(0, 1)
                if event.key == pygame.K_UP:
                    self.move(-1, 0)
                if event.key == pygame.K_DOWN:
                    self.move(1, 0)

                if event.key == pygame.K_F2:
                    self.new_game()
                if event.key == pygame.K_RETURN and self.game_solved():
                    self.next_level()
                if event.key == pygame.K_ESCAPE:
                    exit()

            if event.type == pygame.QUIT:
                exit()

    def move(self, move_y, move_x):
        if self.game_solved():
            return

        robot_old_y, robot_old_x = self.find_robot()
        robot_new_y = robot_old_y + move_y
        robot_new_x = robot_old_x + move_x

        if self.map[robot_new_y][robot_new_x] == 1:
            return

        if self.map[robot_new_y][robot_new_x] in [3, 5]:
            box_new_y = robot_new_y + move_y
            box_new_x = robot_new_x + move_x

            if self.map[box_new_y][box_new_x] in [1, 3, 5]:
                return

            self.map[robot_new_y][robot_new_x] -= 3
            self.map[box_new_y][box_new_x] += 3

        self.map[robot_old_y][robot_old_x] -= 4
        self.map[robot_new_y][robot_new_x] += 4

        self.moves += 1

    def find_robot(self):
        for y in range(self.height):
            for x in range(self.width):
                if self.map[y][x] in [4, 6]:
                    return (y, x)

    def draw_window(self):
        self.window.fill((0, 0, 0))

        for y in range(self.height):
            for x in range(self.width):
                square = self.map[y][x]
                self.window.blit(self.images[square], (x * self.scale, y * self.scale))

        level_name = self.levels[self.level_number].name
        text_y = self.height * self.scale + 10

        text = self.game_font.render(f"Seviye {self.level_number + 1}/{len(self.levels)}: {level_name}", True, (255, 0, 0))
        self.window.blit(text, (25, text_y))

        text = self.game_font.render("Hamle: " + str(self.moves), True, (255, 0, 0))
        self.window.blit(text, (330, text_y))

        text = self.game_font.render("F2 = yeniden   Esc = çıkış", True, (255, 0, 0))
        self.window.blit(text, (520, text_y))

        if self.game_solved():
            if self.last_level():
                message = "Tebrikler, tüm seviyeleri bitirdin!"
            else:
                message = "Seviye tamamlandı! Enter = sonraki seviye"
            text = self.game_font.render(message, True, (255, 0, 0))
            text_x = self.scale * self.width / 2 - text.get_width() / 2
            text_y = self.scale * self.height / 2 - text.get_height() / 2
            pygame.draw.rect(self.window, (0, 0, 0), (text_x, text_y, text.get_width(), text.get_height()))
            self.window.blit(text, (text_x, text_y))

        pygame.display.flip()

    def game_solved(self):
        for y in range(self.height):
            for x in range(self.width):
                if self.map[y][x] in [2, 6]:
                    return False
        return True


if __name__ == "__main__":
    Sokoban()
