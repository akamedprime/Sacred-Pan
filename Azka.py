import pygame
import random
import sys

# Inisialisasi pygame
pygame.init()

# Ukuran layar
LEBAR, TINGGI = 600, 400
layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Game Sederhana - Hindari Bola Jatuh")

# Warna
PUTIH = (255, 255, 255)
HITAM = (0, 0, 0)
MERAH = (200, 30, 30)
BIRU = (30, 100, 220)
HIJAU = (30, 180, 90)

# Font untuk skor
font = pygame.font.SysFont(None, 36)

# Pemain (kotak biru)
pemain_lebar, pemain_tinggi = 50, 50
pemain_x = LEBAR // 2 - pemain_lebar // 2
pemain_y = TINGGI - pemain_tinggi - 10
pemain_kecepatan = 7

# Musuh (bola merah jatuh dari atas)
def bola_baru():
    x = random.randint(0, LEBAR - 30)
    y = -30
    kecepatan = random.randint(4, 8)
    return [x, y, kecepatan]

daftar_bola = [bola_baru()]

clock = pygame.time.Clock()
skor = 0
game_over = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r:
                # Reset game
                pemain_x = LEBAR // 2 - pemain_lebar // 2
                daftar_bola = [bola_baru()]
                skor = 0
                game_over = False

    if not game_over:
        # Kontrol pemain
        tombol = pygame.key.get_pressed()
        if tombol[pygame.K_LEFT] and pemain_x > 0:
            pemain_x -= pemain_kecepatan
        if tombol[pygame.K_RIGHT] and pemain_x < LEBAR - pemain_lebar:
            pemain_x += pemain_kecepatan

        # Update posisi bola
        for bola in daftar_bola:
            bola[1] += bola[2]

        # Tambah bola baru sesekali
        if random.randint(1, 40) == 1:
            daftar_bola.append(bola_baru())

        # Hapus bola yang sudah lewat & tambah skor
        bola_baru_list = []
        for bola in daftar_bola:
            if bola[1] > TINGGI:
                skor += 1
            else:
                bola_baru_list.append(bola)
        daftar_bola = bola_baru_list

        # Cek tabrakan
        pemain_rect = pygame.Rect(pemain_x, pemain_y, pemain_lebar, pemain_tinggi)
        for bola in daftar_bola:
            bola_rect = pygame.Rect(bola[0], bola[1], 30, 30)
            if pemain_rect.colliderect(bola_rect):
                game_over = True

    # Gambar semua
    layar.fill(PUTIH)
    pygame.draw.rect(layar, BIRU, (pemain_x, pemain_y, pemain_lebar, pemain_tinggi))
    for bola in daftar_bola:
        pygame.draw.circle(layar, MERAH, (bola[0] + 15, bola[1] + 15), 15)

    teks_skor = font.render(f"Skor: {skor}", True, HITAM)
    layar.blit(teks_skor, (10, 10))

    if game_over:
        teks_over = font.render("GAME OVER - Tekan R untuk main lagi", True, HIJAU)
        layar.blit(teks_over, (LEBAR // 2 - teks_over.get_width() // 2, TINGGI // 2 - 20))

    pygame.display.flip()
    clock.tick(60)