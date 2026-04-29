import pygame
from pygame.locals import *
from sys import exit
import random

pygame.init()

largura = 1280
altura = 720
tela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("Sky Hopper")

clock = pygame.time.Clock()
fonte = pygame.font.SysFont("Arial", 30)
fundo = pygame.image.load("Floresta.jpg").convert()
fundo = pygame.transform.scale(fundo, (largura, altura))

fundo_gelo = pygame.image.load("Gelo.png").convert_alpha()
fundo_gelo = pygame.transform.scale(fundo_gelo, (largura, altura))

fundo_melhor = pygame.image.load("melhordomundo.png").convert_alpha()
fundo_melhor = pygame.transform.scale(fundo_melhor, (largura, altura))

chao = pygame.Rect(0, altura - 80, largura, 80)

pontos = 0
game_over = False

fase_gelo = False
fase_melhor = False

vel_cenario = 7

canos_baixos = False
spawn_timer = 0

poder = 0
poder_max = 100
poder_pronto = False

canos = []


def reset_game():
    global pontos, game_over, canos, spawn_timer
    global poder, poder_pronto
    global fase_gelo, fase_melhor, canos_baixos

    pontos = 0
    game_over = False
    canos = []
    spawn_timer = 0

    poder = 0
    poder_pronto = False

    fase_gelo = False
    fase_melhor = False
    canos_baixos = False

    sapo.reset()

class Sapo:
    def __init__(self):
        self.image_right = pygame.image.load("sapo.png").convert_alpha()
        self.image_right = pygame.transform.scale(self.image_right, (120, 120))

        self.image_left = pygame.transform.flip(self.image_right, True, False)

        self.image = self.image_right
        self.rect = self.image.get_rect()

        self.rect.x = 100
        self.rect.bottom = chao.top

        self.vel_y = 0
        self.gravidade = 0.6
        self.pulando = False

    def reset(self):
        self.rect.x = 100
        self.rect.bottom = chao.top
        self.vel_y = 0
        self.pulando = False

    def update(self, keys, poder_ativo):

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += 5
            self.image = self.image_right

        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.x > 0:
            self.rect.x -= 5
            self.image = self.image_left

        if keys[pygame.K_LSHIFT] and poder_ativo:
            self.vel_y = -22
        elif (keys[pygame.K_SPACE] or keys[pygame.K_w]) and not self.pulando:
            self.vel_y = -14
            self.pulando = True

        self.vel_y += self.gravidade
        if self.vel_y > 14:
            self.vel_y = 14

        self.rect.y += self.vel_y

        if self.rect.colliderect(chao):
            self.rect.bottom = chao.top
            self.vel_y = 0
            self.pulando = False

class Cano:
    def __init__(self, x):
        self.image = pygame.image.load("cano.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (80, 120))
        self.x = x

    def update(self):
        self.x -= vel_cenario

    def draw(self):
        y = chao.top - 120
        if canos_baixos:
            y = chao.top - 60
        tela.blit(self.image, (self.x, y))


sapo = Sapo()


def criar_cano():
    x = largura + random.randint(200, 600)
    canos.append(Cano(x))

while True:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()

        if event.type == KEYDOWN:
            if event.key == pygame.K_r:
                reset_game()

    keys = pygame.key.get_pressed()

    if not game_over:

        poder += 0.3
        if poder >= poder_max:
            poder = poder_max
            poder_pronto = True

        sapo.update(keys, poder_pronto)

        if keys[pygame.K_LSHIFT] and poder_pronto:
            poder = 0
            poder_pronto = False

        spawn_timer += 1
        if spawn_timer > 100:
            criar_cano()
            spawn_timer = 0

        for cano in canos:
            cano.update()

    canos = [c for c in canos if c.x > -100]

    sapo_rect = pygame.Rect(
        sapo.rect.x + 10,
        sapo.rect.y + 10,
        sapo.rect.width - 20,
        sapo.rect.height - 20
    )

    for cano in canos:
        cano_rect = pygame.Rect(cano.x + 15, chao.top - 120 + 15, 50, 100)

        if sapo_rect.colliderect(cano_rect):
            game_over = True

    if sapo.rect.y > altura:
        game_over = True

    if not game_over:
        pontos += 1

        if pontos >= 2000:
            fase_gelo = True

        if pontos >= 2500:
            fase_melhor = True

    if fase_melhor:
        tela.blit(fundo_melhor, (0, 0))

    elif fase_gelo:
        tela.blit(fundo_gelo, (0, 0))

    else:
        tela.blit(fundo, (0, 0))

    for cano in canos:
        cano.draw()

    tela.blit(sapo.image, sapo.rect)

    texto = fonte.render(f"Pontos: {pontos}", True, (255, 255, 255))
    tela.blit(texto, (20, 20))

    pygame.draw.rect(tela, (50, 50, 50), (20, 70, 200, 20))
    pygame.draw.rect(tela, (0, 255, 0), (20, 70, int(2 * poder), 20))

    if poder_pronto:
        txt = fonte.render("SHIFT!", True, (255, 255, 0))
        tela.blit(txt, (230, 60))

    if game_over:
        fade = pygame.Surface((largura, altura))
        fade.set_alpha(150)
        fade.fill((0, 0, 0))
        tela.blit(fade, (0, 0))

        texto_go = fonte.render("GAME OVER - Sky Hopper | Aperte R", True, (255, 255, 255))
        tela.blit(texto_go, (largura//2 - 280, altura//2))

    pygame.display.update()
    clock.tick(60)