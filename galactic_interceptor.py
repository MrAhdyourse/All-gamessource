# --- Galactic Interceptor ---
# Sebuah game space shooter yang lebih realistis menggunakan Pygame
# Dibuat oleh Gemini dengan kreativitas tanpa batas

import pygame
import random
import os

# --- Inisialisasi Pygame ---
pygame.init()
# pygame.mixer.init() # Uncomment jika ingin menambahkan suara

# --- Konfigurasi Layar ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Galactic Interceptor")

# --- Konfigurasi Game ---
FPS = 60
clock = pygame.time.Clock()

# --- Definisi Warna (RGB) ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)

# --- Font ---
font_name = pygame.font.match_font('arial')

def draw_text(surface, text, size, x, y, color):
    """Fungsi untuk menampilkan teks (skor, dll) di layar."""
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surface.blit(text_surface, text_rect)

def draw_shield_bar(surface, x, y, percentage):
    """Fungsi untuk menggambar baris nyawa/shield pemain."""
    if percentage < 0:
        percentage = 0
    BAR_LENGTH = 150
    BAR_HEIGHT = 15
    fill = (percentage / 100) * BAR_LENGTH
    outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
    
    # Memberi warna berdasarkan sisa nyawa
    bar_color = RED
    if percentage > 60:
        bar_color = GREEN
    elif percentage > 30:
        bar_color = YELLOW
        
    pygame.draw.rect(surface, bar_color, fill_rect)
    pygame.draw.rect(surface, WHITE, outline_rect, 2)

def spawn_enemy():
    """Fungsi untuk memunculkan musuh baru."""
    enemy = Enemy()
    all_sprites.add(enemy)
    enemies.add(enemy)

# --- Kelas (Class) untuk Objek Game ---

class Player(pygame.sprite.Sprite):
    """Kelas yang merepresentasikan kapal pemain."""
    def __init__(self):
        super().__init__()
        # Membuat gambar kapal pemain
        self.image = pygame.Surface((50, 40))
        self.image.set_colorkey(BLACK) # Membuat background transparan
        # Menggambar poligon untuk bentuk kapal
        player_ship_points = [(0, 40), (25, 0), (50, 40), (25, 30)]
        pygame.draw.polygon(self.image, CYAN, player_ship_points)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH / 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed_x = 0
        self.shield = 100
        self.shoot_delay = 250 # Waktu jeda tembakan (milidetik)
        self.last_shot = pygame.time.get_ticks()

    def update(self):
        # Mengatur kecepatan default menjadi 0
        self.speed_x = 0
        
        # Mendeteksi input keyboard
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_LEFT] or keystate[pygame.K_a]:
            self.speed_x = -8
        if keystate[pygame.K_RIGHT] or keystate[pygame.K_d]:
            self.speed_x = 8
        if keystate[pygame.K_SPACE]:
            self.shoot()
            
        # Menggerakkan kapal secara horizontal
        self.rect.x += self.speed_x
        
        # Mencegah kapal keluar dari layar
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            bullet = Bullet(self.rect.centerx, self.rect.top)
            all_sprites.add(bullet)
            bullets.add(bullet)
            # shoot_sound.play() # Uncomment untuk suara tembakan

class Enemy(pygame.sprite.Sprite):
    """Kelas yang merepresentasikan kapal musuh."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.set_colorkey(BLACK)
        # Menggambar bentuk musuh (segi tiga terbalik)
        enemy_ship_points = [(0, 0), (30, 0), (15, 30)]
        pygame.draw.polygon(self.image, RED, enemy_ship_points)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speed_y = random.randrange(1, 5)
        self.speed_x = random.randrange(-2, 2)

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x
        
        # Jika musuh keluar layar, munculkan lagi dari atas
        if self.rect.top > SCREEN_HEIGHT + 10 or self.rect.left < -35 or self.rect.right > SCREEN_WIDTH + 35:
            self.rect.x = random.randrange(SCREEN_WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speed_y = random.randrange(1, 8)

class Bullet(pygame.sprite.Sprite):
    """Kelas untuk proyektil/tembakan."""
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 15))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speed_y = -10

    def update(self):
        self.rect.y += self.speed_y
        # Hapus peluru jika keluar dari layar
        if self.rect.bottom < 0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    """Kelas untuk animasi ledakan."""
    def __init__(self, center):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.set_colorkey(BLACK)
        pygame.draw.circle(self.image, YELLOW, (25, 25), 25)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50 # Kecepatan animasi

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == 3: # Animasi ledakan selesai
                self.kill()
            else:
                center = self.rect.center
                # Mengecilkan ukuran ledakan seiring waktu
                size = 60 - self.frame * 20
                self.image = pygame.Surface((size, size))
                self.image.set_colorkey(BLACK)
                pygame.draw.circle(self.image, YELLOW, (size // 2, size // 2), size // 2)
                self.rect = self.image.get_rect()
                self.rect.center = center

# --- Fungsi untuk Layar Tampilan ---

def show_start_screen():
    """Menampilkan layar menu utama."""
    screen.fill(BLACK)
    draw_text(screen, "GALACTIC INTERCEPTOR", 64, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4, WHITE)
    draw_text(screen, "Gunakan panah Kiri/Kanan atau A/D untuk bergerak, Spasi untuk menembak", 22,
              SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, WHITE)
    draw_text(screen, "Tekan tombol apapun untuk memulai", 18, SCREEN_WIDTH / 2, SCREEN_HEIGHT * 3 / 4, YELLOW)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYUP:
                waiting = False

def show_game_over_screen(score):
    """Menampilkan layar Game Over."""
    screen.fill(BLACK)
    draw_text(screen, "GAME OVER", 64, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4, RED)
    draw_text(screen, f"Skor Akhir: {score}", 30, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, WHITE)
    draw_text(screen, "Tekan 'R' untuk bermain lagi atau 'Q' untuk keluar", 20,
              SCREEN_WIDTH / 2, SCREEN_HEIGHT * 3 / 4, YELLOW)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_q:
                    return "quit"
                if event.key == pygame.K_r:
                    return "restart"

# --- Inisialisasi Sprite Group ---
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# Memunculkan musuh di awal permainan
for i in range(8):
    spawn_enemy()

score = 0

# Membuat latar belakang bintang
stars = []
for i in range(150):
    x = random.randrange(SCREEN_WIDTH)
    y = random.randrange(SCREEN_HEIGHT)
    size = random.randint(1, 3)
    stars.append([x, y, size])

# --- Game Loop Utama ---
game_state = "start"
running = True
while running:
    if game_state == "start":
        show_start_screen()
        game_state = "playing"
        # Reset game
        all_sprites = pygame.sprite.Group()
        enemies = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        for i in range(8):
            spawn_enemy()
        score = 0

    elif game_state == "playing":
        # Menjaga loop berjalan pada kecepatan yang tepat
        clock.tick(FPS)
        
        # 1. --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 2. --- Update ---
        all_sprites.update()

        # Cek tabrakan: peluru mengenai musuh
        hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
        for hit in hits:
            score += 50 - hit.rect.width # Skor lebih besar untuk musuh yg lebih kecil (jika ada variasi)
            # expl_sound.play() # Uncomment untuk suara ledakan
            explosion = Explosion(hit.rect.center)
            all_sprites.add(explosion)
            spawn_enemy() # Munculkan musuh baru setiap kali ada yg hancur

        # Cek tabrakan: musuh mengenai pemain
        hits = pygame.sprite.spritecollide(player, enemies, True, pygame.sprite.collide_circle)
        for hit in hits:
            player.shield -= 25 # Mengurangi nyawa
            explosion = Explosion(hit.rect.center)
            all_sprites.add(explosion)
            spawn_enemy()
            if player.shield <= 0:
                game_state = "game_over"

        if player.shield <= 0:
            game_state = "game_over"
        
        # 3. --- Drawing / Rendering ---
        screen.fill(BLACK)
        
        # Menggambar dan menggerakkan bintang
        for star in stars:
            star[1] += 1 # Gerakkan bintang ke bawah
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randrange(SCREEN_WIDTH)
            pygame.draw.circle(screen, WHITE, (star[0], star[1]), star[2])
            
        all_sprites.draw(screen)
        
        # Menggambar UI
        draw_text(screen, f"Skor: {score}", 18, SCREEN_WIDTH / 2, 10, WHITE)
        draw_shield_bar(screen, 10, 10, player.shield)
        
        # Balikkan display setelah menggambar semuanya
        pygame.display.flip()

    elif game_state == "game_over":
        action = show_game_over_screen(score)
        if action == "quit":
            running = False
        elif action == "restart":
            game_state = "start"

# --- Keluar dari Game ---
pygame.quit()
