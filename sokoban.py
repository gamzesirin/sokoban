# Sokoban - Python Programlama final projesi
# Kursun Part 14'teki Sokoban oyunu temel alınmıştır.
# Eklenen özellikler: 3 seviyeli seviye sistemi ve U tuşu ile hamle geri alma.

import copy      # haritanın bağımsız kopyasını almak için
import os        # görsel dosyalarının yolunu kurmak için
import pygame    # pencere, çizim ve klavye işlemleri için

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
        self.name = name                # seviyenin ekranda görünen adı
        self.start_map = start_map      # seviyenin ilk hali (hiç değiştirilmez)
        self.reset()                    # oynanacak haritayı hazırlar

    def reset(self):
        # Başlangıç haritası bozulmasın diye kopyası ile oynanır
        self.map = copy.deepcopy(self.start_map)
        self.moves = 0                 # yapılan hamle sayısı sıfırlanır
        self.history = []              # geri alma için önceki haritalar

    def find_robot(self):
        # Haritayı satır satır gezip robotun (y, x) konumunu bulur
        for y in range(len(self.map)):
            for x in range(len(self.map[y])):
                if self.map[y][x] in [ROBOT, ROBOT_ON_TARGET]:   # robot zeminde ya da hedefte olabilir
                    return (y, x)

    def move(self, move_y, move_x):
        # Robotu verilen yönde bir kare hareket ettirir (örn. sola: 0, -1)
        if self.is_solved():           # seviye bittiyse artık hareket edilmez
            return

        robot_old_y, robot_old_x = self.find_robot()   # robotun şu anki konumu
        robot_new_y = robot_old_y + move_y             # robotun gideceği satır
        robot_new_x = robot_old_x + move_x             # robotun gideceği sütun

        if self.map[robot_new_y][robot_new_x] == WALL:   # önünde duvar varsa hamle yapılmaz
            return

        if self.map[robot_new_y][robot_new_x] in [BOX, BOX_ON_TARGET]:   # önünde kutu varsa
            box_new_y = robot_new_y + move_y           # kutunun itileceği satır
            box_new_x = robot_new_x + move_x           # kutunun itileceği sütun

            # Kutunun arkası duvar ya da başka kutuysa itilemez
            if self.map[box_new_y][box_new_x] in [WALL, BOX, BOX_ON_TARGET]:
                return

        # Hamle geçerli: harita değişmeden önce kopyası saklanır
        self.history.append(copy.deepcopy(self.map))

        if self.map[robot_new_y][robot_new_x] in [BOX, BOX_ON_TARGET]:
            self.map[robot_new_y][robot_new_x] -= BOX   # kutu eski karesinden çıkarılır
            self.map[box_new_y][box_new_x] += BOX       # kutu yeni karesine eklenir

        self.map[robot_old_y][robot_old_x] -= ROBOT     # robot eski karesinden çıkarılır
        self.map[robot_new_y][robot_new_x] += ROBOT     # robot yeni karesine eklenir

        self.moves += 1                # hamle sayacı bir artar

    def undo(self):
        # Son hamleyi geri alır; geri alınacak hamle yoksa bir şey yapmaz
        if self.history:
            self.map = self.history.pop()   # en son saklanan harita geri yüklenir
            self.moves -= 1                 # hamle sayacı bir azalır

    def is_solved(self):
        # Boş hedef ya da üstünde robot duran hedef kalmadıysa seviye bitmiştir
        for row in self.map:
            if TARGET in row or ROBOT_ON_TARGET in row:
                return False           # hâlâ kutusuz hedef var
        return True                    # tüm hedeflerde kutu var


class Sokoban:
    """Oyunun penceresi: tuşları okur, ekranı çizer, seviyeler arasında geçiş yapar."""

    def __init__(self):
        pygame.init()                  # pygame modüllerini başlatır

        self.load_images()             # görselleri yükler
        self.create_levels()           # seviyeleri oluşturur
        self.level_number = 0          # şu anki seviye (0 = ilk seviye)

        self.height = len(self.level().map)          # haritadaki satır sayısı
        self.width = len(self.level().map[0])        # haritadaki sütun sayısı
        self.scale = self.images[0].get_width()      # bir karenin piksel boyutu

        window_height = self.scale * self.height     # harita alanının yüksekliği
        window_width = self.scale * self.width       # harita alanının genişliği
        # Altta bilgi yazıları için bir kare yüksekliğinde fazladan yer açılır
        self.window = pygame.display.set_mode((window_width, window_height + self.scale))

        self.game_font = pygame.font.SysFont("Arial", 24)   # yazılar için font
        self.clock = pygame.time.Clock()                    # oyun hızını ayarlayan saat

        pygame.display.set_caption("Sokoban")        # pencere başlığı

    def load_images(self):
        # Görseller harita kodlarıyla aynı sırada: images[0] zemin, images[1] duvar ...
        # Yol bu dosyanın konumundan kurulur, böylece oyun her klasörden başlatılabilir
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
        self.images = []
        for name in ["floor", "wall", "target", "box", "robot", "done", "target_robot"]:
            self.images.append(pygame.image.load(os.path.join(folder, name + ".png")))   # görseli yükleyip listeye ekler

    def create_levels(self):
        # Tüm seviyeler aynı boyutta (7 satır, 17 sütun), dış kısımlar duvar
        # Sayılar: 0 zemin, 1 duvar, 2 hedef, 3 kutu, 4 robot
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
        # Son seviyede miyiz? (numaralar 0'dan başladığı için uzunluk - 1)
        return self.level_number == len(self.levels) - 1

    def next_level(self):
        # Son seviyeden sonra oyun ilk seviyeden yeniden başlar
        if self.is_last_level():
            self.level_number = 0
        else:
            self.level_number += 1     # bir sonraki seviyeye geçilir
        self.level().reset()           # yeni seviye baştan başlatılır

    def main_loop(self):
        # Oyunun ana döngüsü: pencere kapanana kadar sürekli tekrar eder
        while True:
            self.check_events()        # tuşları ve pencere olaylarını okur
            self.draw_window()         # ekranı yeniden çizer
            self.clock.tick(60)        # döngüyü saniyede 60 kareye sınırlar

    def check_events(self):
        for event in pygame.event.get():           # bekleyen tüm olayları sırayla işler
            if event.type == pygame.KEYDOWN:       # bir tuşa basıldıysa
                # Ok tuşları robotu hareket ettirir: move(satır değişimi, sütun değişimi)
                if event.key == pygame.K_LEFT:
                    self.level().move(0, -1)       # sola
                if event.key == pygame.K_RIGHT:
                    self.level().move(0, 1)        # sağa
                if event.key == pygame.K_UP:
                    self.level().move(-1, 0)       # yukarı
                if event.key == pygame.K_DOWN:
                    self.level().move(1, 0)        # aşağı

                if event.key == pygame.K_u:
                    self.level().undo()            # U: son hamleyi geri al
                if event.key in (pygame.K_F2, pygame.K_r):
                    self.level().reset()           # F2 veya R: seviyeyi baştan başlat
                if event.key == pygame.K_RETURN and self.level().is_solved():
                    self.next_level()              # Enter: seviye bittiyse sonrakine geç
                if event.key == pygame.K_ESCAPE:
                    exit()                         # Esc: oyundan çık

            if event.type == pygame.QUIT:          # pencerenin çarpısına basıldıysa
                exit()

    def draw_window(self):
        level = self.level()
        self.window.fill((0, 0, 0))                # ekranı siyaha boyayarak temizler

        # Haritadaki her kareyi, içindeki sayıya karşılık gelen görselle çizer
        for y in range(self.height):
            for x in range(self.width):
                square = level.map[y][x]           # karedeki sayı (0-6)
                self.window.blit(self.images[square], (x * self.scale, y * self.scale))

        # Haritanın altındaki bilgi satırı
        text_y = self.height * self.scale + 10     # yazıların dikey konumu
        self.draw_text(f"Seviye {self.level_number + 1}/{len(self.levels)}: {level.name}", 25, text_y)
        self.draw_text(f"Hamle: {level.moves}", 330, text_y)
        self.draw_text("U = geri al   F2/R = yeniden   Esc = çıkış", 460, text_y)

        # Seviye çözüldüyse tebrik mesajı gösterilir
        if level.is_solved():
            if self.is_last_level():
                self.draw_message("Tebrikler, tüm seviyeleri bitirdin! Enter = baştan başla")
            else:
                self.draw_message("Seviye tamamlandı! Enter = sonraki seviye")

        pygame.display.flip()                      # çizilenleri ekrana yansıtır

    def draw_text(self, message, x, y):
        # Verilen yazıyı kırmızı renkle (x, y) konumuna çizer
        text = self.game_font.render(message, True, (255, 0, 0))
        self.window.blit(text, (x, y))

    def draw_message(self, message):
        # Mesajı en üstteki duvar satırına yazar, böylece kutuları ve robotu örtmez
        text = self.game_font.render(message, True, (255, 0, 0))
        text_x = self.scale * self.width / 2 - text.get_width() / 2    # yatayda ortalar
        text_y = self.scale / 2 - text.get_height() / 2                # ilk satırın içinde dikeyde ortalar
        # Yazı okunsun diye arkasına siyah dikdörtgen çizilir
        pygame.draw.rect(self.window, (0, 0, 0), (text_x, text_y, text.get_width(), text.get_height()))
        self.window.blit(text, (text_x, text_y))


# Dosya doğrudan çalıştırıldığında oyunu başlatır (import edilirse çalışmaz)
if __name__ == "__main__":
    game = Sokoban()      # oyun nesnesi oluşturulur
    game.main_loop()      # ana döngü başlatılır
