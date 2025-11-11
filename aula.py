import pygame
import math
import random
from dataclasses import dataclass
from typing import List

# Inicialização
pygame.init()
WIDTH, HEIGHT = 960, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Aventura do Dinossauro")
clock = pygame.time.Clock()

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (76, 175, 80)
YELLOW = (255, 215, 0)
BLUE = (0, 102, 204)

@dataclass
class Phase:
    name: str
    dinos_to_kill: int
    spawn_rate: int
    dino_speed: float
    dino_health: int
    max_dinos: int
    sky_colors: tuple
    ground_color: tuple
    dirt_color: tuple
    ambient_type: str  # fireflies, sand, crystals, lava, snow
    has_fog: bool
    gravity_multiplier: float
    special_mechanic: str  # poison, heat, darkness, fire, ice

# Fases com mecânicas únicas
PHASES = [
    Phase("FLORESTA MÍSTICA", 6, 2800, 1.8, 3, 2,
          ((15, 32, 39), (32, 58, 67), (44, 83, 100)),
          (45, 80, 22), (26, 47, 15),
          "fireflies", True, 1.0, "poison"),
    Phase("DESERTO ESCALDANTE", 9, 2400, 2.2, 4, 3,
          ((242, 153, 74), (242, 201, 76), (249, 212, 35)),
          (212, 165, 116), (166, 124, 82),
          "sand", False, 0.8, "heat"),
    Phase("CAVERNA PROFUNDA", 12, 2000, 2.6, 5, 4,
          ((0, 0, 0), (26, 0, 51), (45, 0, 82)),
          (74, 74, 74), (42, 42, 42),
          "crystals", True, 1.2, "darkness"),
    Phase("VULCÃO ARDENTE", 15, 1600, 3.0, 6, 5,
          ((51, 0, 0), (102, 0, 0), (153, 0, 0)),
          (74, 14, 14), (42, 5, 5),
          "lava", False, 1.1, "fire"),
    Phase("TUNDRA CONGELADA", 20, 1300, 3.4, 7, 6,
          ((20, 30, 48), (36, 59, 85), (54, 79, 107)),
          (232, 244, 248), (184, 212, 232),
          "snow", True, 0.9, "ice")
]

class Player:
    def __init__(self):
        self.x = 100
        self.y = 450
        self.width = 35
        self.height = 55
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 6
        self.jump_power = 16
        self.grounded = False
        self.direction = 1
        self.gun_angle = 0
        self.poison_timer = 0
        self.ice_slow = 0
        
    def update(self, keys, platforms, phase):
        self.vel_x = 0
        
        # Efeito de gelo diminui velocidade
        speed_mod = 0.5 if self.ice_slow > 0 else 1.0
        
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel_x = -self.speed * speed_mod
            self.direction = -1
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel_x = self.speed * speed_mod
            self.direction = 1
            
        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and self.grounded:
            self.vel_y = -self.jump_power
            self.grounded = False
        
        # Gravidade com modificador da fase
        self.vel_y += 0.8 * PHASES[phase].gravity_multiplier
        self.x += self.vel_x
        self.y += self.vel_y
        
        if self.x < 0:
            self.x = 0
        if self.x + self.width > WIDTH:
            self.x = WIDTH - self.width
            
        self.grounded = False
        for platform in platforms:
            if (self.x + self.width > platform[0] and
                self.x < platform[0] + platform[2] and
                self.y + self.height > platform[1] and
                self.y + self.height < platform[1] + platform[3] and
                self.vel_y >= 0):
                self.y = platform[1] - self.height
                self.vel_y = 0
                self.grounded = True
        
        # Timers
        if self.poison_timer > 0:
            self.poison_timer -= 1
        if self.ice_slow > 0:
            self.ice_slow -= 1
                
    def draw(self, screen, mouse_pos):
        # Efeito visual de veneno
        if self.poison_timer > 0:
            pygame.draw.circle(screen, (0, 255, 0), 
                             (int(self.x + self.width/2), int(self.y + self.height/2)), 
                             40, 2)
        
        # Corpo
        body_color = (150, 150, 255) if self.ice_slow > 0 else (255, 107, 107)
        pygame.draw.rect(screen, body_color, 
                        (self.x, self.y + 20, self.width, self.height - 20))
        
        # Cabeça
        pygame.draw.circle(screen, (255, 204, 153), 
                          (int(self.x + self.width/2), int(self.y + 15)), 12)
        
        # Chapéu
        pygame.draw.rect(screen, (204, 0, 0), 
                        (self.x + 5, self.y - 8, self.width - 10, 10))
        
        # Olho
        eye_x = int(self.x + self.width/2 + (6 if self.direction > 0 else -6))
        pygame.draw.circle(screen, BLACK, (eye_x, int(self.y + 12)), 3)
        
        # Arma
        gun_x = self.x + self.width / 2
        gun_y = self.y + self.height / 3
        self.gun_angle = math.atan2(mouse_pos[1] - gun_y, mouse_pos[0] - gun_x)
        
        gun_end_x = gun_x + math.cos(self.gun_angle) * 28
        gun_end_y = gun_y + math.sin(self.gun_angle) * 28
        pygame.draw.line(screen, (51, 51, 51), (gun_x, gun_y), (gun_end_x, gun_end_y), 6)
        
        # Pernas
        pygame.draw.rect(screen, (0, 102, 204), 
                        (self.x + 6, self.y + self.height - 20, 11, 20))
        pygame.draw.rect(screen, (0, 102, 204), 
                        (self.x + self.width - 17, self.y + self.height - 20, 11, 20))
        
        # Sapatos
        pygame.draw.rect(screen, (26, 26, 26), 
                        (self.x + 4, self.y + self.height - 7, 15, 7))
        pygame.draw.rect(screen, (26, 26, 26), 
                        (self.x + self.width - 19, self.y + self.height - 7, 15, 7))

class Dinosaur:
    def __init__(self, phase_data, side, phase_num):
        rand = random.random()
        
        # Diferentes tipos por fase
        if phase_num == 0:  # Floresta - raptors venenosos
            self.type = 'raptor'
            self.color = (107, 142, 35)
            self.width = 60
            self.height = 70
            self.speed = phase_data.dino_speed * 1.3
            self.special = 'poison'
        elif phase_num == 1:  # Deserto - dinos rápidos
            if rand < 0.5:
                self.type = 'desert_runner'
                self.color = (210, 180, 140)
                self.width = 55
                self.height = 65
                self.speed = phase_data.dino_speed * 1.8
                self.special = 'fast'
            else:
                self.type = 'raptor'
                self.color = (189, 154, 122)
                self.width = 60
                self.height = 70
                self.speed = phase_data.dino_speed * 1.2
                self.special = 'heat'
        elif phase_num == 2:  # Caverna - voadores e lagartos
            if rand < 0.5:
                self.type = 'pterodactyl'
                self.color = (74, 93, 74)
                self.width = 70
                self.height = 60
                self.speed = phase_data.dino_speed * 1.5
                self.special = 'flying'
            else:
                self.type = 'cave_lizard'
                self.color = (60, 60, 100)
                self.width = 65
                self.height = 50
                self.speed = phase_data.dino_speed * 1.3
                self.special = 'wall_climb'
        elif phase_num == 3:  # Vulcão - dinos de fogo
            if rand < 0.33:
                self.type = 'trex'
                self.color = (139, 69, 19)
                self.width = 90
                self.height = 110
                self.speed = phase_data.dino_speed * 0.8
                self.special = 'tank'
            elif rand < 0.66:
                self.type = 'fire_raptor'
                self.color = (220, 20, 60)
                self.width = 65
                self.height = 75
                self.speed = phase_data.dino_speed * 1.4
                self.special = 'fire'
            else:
                self.type = 'lava_beast'
                self.color = (178, 34, 34)
                self.width = 80
                self.height = 90
                self.speed = phase_data.dino_speed * 1.0
                self.special = 'burn'
        else:  # Tundra - dinos de gelo
            if rand < 0.5:
                self.type = 'ice_rex'
                self.color = (176, 224, 230)
                self.width = 85
                self.height = 105
                self.speed = phase_data.dino_speed * 0.9
                self.special = 'freeze'
            else:
                self.type = 'frost_raptor'
                self.color = (135, 206, 235)
                self.width = 60
                self.height = 70
                self.speed = phase_data.dino_speed * 1.6
                self.special = 'ice'
            
        self.x = WIDTH + 50 if side > 0 else -100
        self.y = 300 if self.type == 'pterodactyl' else 420
        self.health = phase_data.dino_health
        self.max_health = phase_data.dino_health
        self.active = True
        self.hit_flash = 0
        self.anim_frame = 0
        self.attack_cooldown = 0
        
    def update(self, player):
        dx = player.x + player.width/2 - (self.x + self.width/2)
        dy = player.y + player.height/2 - (self.y + self.height/2)
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 40:
            self.x += (dx / distance) * self.speed
            
            if self.type in ['pterodactyl', 'cave_lizard']:
                self.y += (dy / distance) * self.speed * 0.6
                self.y = max(200, min(450, self.y))
            else:
                if self.y < 420:
                    self.y += 3
                elif self.y > 420:
                    self.y = 420
        
        # Ataque especial
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
                    
        if self.hit_flash > 0:
            self.hit_flash -= 1
            
        self.anim_frame += 0.1
        
    def draw(self, screen):
        if not self.active:
            return
            
        alpha = 128 if self.hit_flash > 0 else 255
        
        # Aura especial baseada no tipo
        if self.special == 'fire':
            pygame.draw.circle(screen, (255, 100, 0), 
                             (int(self.x + self.width/2), int(self.y + self.height/2)), 
                             int(self.width/2 + 5), 2)
        elif self.special == 'freeze':
            pygame.draw.circle(screen, (150, 200, 255), 
                             (int(self.x + self.width/2), int(self.y + self.height/2)), 
                             int(self.width/2 + 5), 2)
        elif self.special == 'poison':
            pygame.draw.circle(screen, (0, 255, 0), 
                             (int(self.x + self.width/2), int(self.y + self.height/2)), 
                             int(self.width/2 + 5), 2)
        
        # Corpo com diferentes formas
        if self.type in ['trex', 'ice_rex']:
            pygame.draw.ellipse(screen, self.color,
                              (self.x, self.y, self.width, self.height))
            # Braços pequenos
            pygame.draw.rect(screen, self.color, 
                           (self.x + self.width/2 - 5, self.y + 40, 8, 15))
        elif self.type in ['pterodactyl']:
            # Corpo voador
            pygame.draw.ellipse(screen, self.color,
                              (self.x + 10, self.y + 20, self.width - 20, self.height - 20))
            # Asas
            wing_offset = math.sin(self.anim_frame * 2) * 10
            pygame.draw.polygon(screen, self.color,
                              [(self.x, self.y + 30 + wing_offset),
                               (self.x - 30, self.y + 20 + wing_offset),
                               (self.x + 10, self.y + 35)])
            pygame.draw.polygon(screen, self.color,
                              [(self.x + self.width, self.y + 30 + wing_offset),
                               (self.x + self.width + 30, self.y + 20 + wing_offset),
                               (self.x + self.width - 10, self.y + 35)])
        else:
            # Corpo normal
            pygame.draw.ellipse(screen, self.color,
                              (self.x, self.y, self.width, self.height))
        
        # Cabeça
        head_size = 20 if self.type in ['trex', 'ice_rex'] else 18
        pygame.draw.circle(screen, self.color,
                         (int(self.x + self.width - 15), int(self.y + 20)), head_size)
        
        # Olho com cor especial
        eye_color = WHITE
        pupil_color = RED
        if self.special == 'freeze':
            pupil_color = (100, 200, 255)
        elif self.special == 'poison':
            pupil_color = (0, 255, 0)
        elif self.special == 'fire':
            pupil_color = (255, 100, 0)
            
        pygame.draw.circle(screen, eye_color,
                         (int(self.x + self.width - 10), int(self.y + 17)), 6)
        pygame.draw.circle(screen, pupil_color,
                         (int(self.x + self.width - 10), int(self.y + 17)), 4)
        
        # Barra de vida
        if self.health < self.max_health:
            bar_w = 60
            bar_h = 6
            bar_x = int(self.x + self.width/2 - bar_w/2)
            bar_y = int(self.y - 15)
            
            pygame.draw.rect(screen, (26, 26, 26), (bar_x, bar_y, bar_w, bar_h))
            
            hp_percent = self.health / self.max_health
            if hp_percent > 0.5:
                color = GREEN
            elif hp_percent > 0.25:
                color = (255, 165, 0)
            else:
                color = RED
                
            pygame.draw.rect(screen, color, 
                           (bar_x, bar_y, int(bar_w * hp_percent), bar_h))
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1)

class Bullet:
    def __init__(self, x, y, vel_x, vel_y):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.life = 50
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.life -= 1
        
    def draw(self, screen):
        pygame.draw.circle(screen, (255, 170, 0), (int(self.x), int(self.y)), 5)
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 3)

class AmbientParticle:
    def __init__(self, ambient_type):
        self.x = random.randint(0, WIDTH)
        self.type = ambient_type
        
        if ambient_type == "fireflies":
            self.y = random.randint(200, 500)
            self.vel_x = random.uniform(-0.5, 0.5)
            self.vel_y = random.uniform(-0.5, 0.5)
            self.color = (255, 255, 150)
            self.size = 3
            self.glow = random.uniform(0, math.pi * 2)
        elif ambient_type == "sand":
            self.y = -10
            self.vel_x = random.uniform(-2, 2)
            self.vel_y = random.uniform(0.5, 2)
            self.color = (194, 154, 107)
            self.size = 2
        elif ambient_type == "crystals":
            self.y = random.randint(100, 500)
            self.vel_x = 0
            self.vel_y = 0
            self.color = (150, 150, 255)
            self.size = 4
            self.pulse = random.uniform(0, math.pi * 2)
        elif ambient_type == "lava":
            self.y = HEIGHT
            self.vel_x = random.uniform(-2, 2)
            self.vel_y = random.uniform(-6, -3)
            self.color = (255, random.randint(50, 150), 0)
            self.size = 4
        elif ambient_type == "snow":
            self.y = -10
            self.vel_x = random.uniform(-1, 1)
            self.vel_y = random.uniform(1, 3)
            self.color = WHITE
            self.size = 3
            
        self.life = 200
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.life -= 1
        
        if hasattr(self, 'glow'):
            self.glow += 0.1
        if hasattr(self, 'pulse'):
            self.pulse += 0.05
            
        if self.y > HEIGHT + 20 or self.y < -20 or self.x < -20 or self.x > WIDTH + 20:
            self.life = 0
            
    def draw(self, screen):
        if self.life <= 0:
            return
            
        if self.type == "fireflies":
            alpha = int((math.sin(self.glow) + 1) * 127.5)
            glow_surf = pygame.Surface((self.size * 4, self.size * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*self.color, alpha), 
                             (self.size * 2, self.size * 2), self.size * 2)
            screen.blit(glow_surf, (int(self.x - self.size * 2), int(self.y - self.size * 2)))
        elif self.type == "crystals":
            brightness = int((math.sin(self.pulse) + 1) * 127.5)
            color = tuple(min(255, c + brightness // 2) for c in self.color)
            points = [
                (self.x, self.y - self.size),
                (self.x - self.size, self.y + self.size),
                (self.x + self.size, self.y + self.size)
            ]
            pygame.draw.polygon(screen, color, points)
        else:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)

class Coin:
    def __init__(self, x, y, offset):
        self.x = x
        self.y = y
        self.base_y = y
        self.radius = 13
        self.collected = False
        self.offset = offset
        self.rotation = 0
        
    def update(self):
        import time
        self.y = self.base_y + math.sin(time.time() * 4 + self.offset) * 10
        self.rotation += 0.08
        
    def draw(self, screen):
        if not self.collected:
            # Brilho
            glow_surf = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*YELLOW, 100), 
                             (self.radius * 2, self.radius * 2), self.radius * 2)
            screen.blit(glow_surf, (int(self.x - self.radius * 2), int(self.y - self.radius * 2)))
            
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(screen, (139, 101, 8), (int(self.x), int(self.y)), self.radius - 2, 2)
            
            font = pygame.font.Font(None, 20)
            text = font.render('$', True, (139, 101, 8))
            text_rect = text.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(text, text_rect)

class Particle:
    def __init__(self, x, y, vel_x, vel_y, color, size):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.size = size
        self.life = 40
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.3
        self.life -= 1
        self.size *= 0.96
        
    def draw(self, screen):
        if self.life > 0 and self.size > 0.5:
            pygame.draw.circle(screen, self.color, 
                             (int(self.x), int(self.y)), int(self.size))

class Obstacle:
    def __init__(self, phase_num):
        self.x = random.randint(100, WIDTH - 100)
        self.y = random.randint(350, 500)
        self.phase = phase_num
        
        if phase_num == 0:  # Floresta - árvores
            self.type = 'tree'
            self.width = 40
            self.height = 80
            self.color = (34, 139, 34)
        elif phase_num == 1:  # Deserto - cactos
            self.type = 'cactus'
            self.width = 30
            self.height = 60
            self.color = (107, 142, 35)
        elif phase_num == 2:  # Caverna - estalactites
            self.type = 'stalactite'
            self.width = 25
            self.height = random.randint(40, 80)
            self.color = (105, 105, 105)
            self.y = 0
        elif phase_num == 3:  # Vulcão - rochas quentes
            self.type = 'lava_rock'
            self.width = 50
            self.height = 40
            self.color = (70, 20, 20)
        else:  # Tundra - pinheiros
            self.type = 'pine'
            self.width = 45
            self.height = 90
            self.color = (46, 125, 50)
            
    def draw(self, screen):
        if self.type == 'tree':
            # Tronco
            pygame.draw.rect(screen, (101, 67, 33), 
                           (self.x + self.width//3, self.y, self.width//3, self.height))
            # Copa
            pygame.draw.circle(screen, self.color, 
                             (int(self.x + self.width//2), int(self.y)), self.width//2)
        elif self.type == 'cactus':
            pygame.draw.rect(screen, self.color, 
                           (self.x, self.y, self.width, self.height))
            # Braços do cacto
            pygame.draw.rect(screen, self.color,
                           (self.x - 15, self.y + 20, 15, 30))
            pygame.draw.rect(screen, self.color,
                           (self.x + self.width, self.y + 15, 15, 25))
        elif self.type == 'stalactite':
            points = [
                (self.x + self.width//2, self.y + self.height),
                (self.x, self.y),
                (self.x + self.width, self.y)
            ]
            pygame.draw.polygon(screen, self.color, points)
        elif self.type == 'lava_rock':
            pygame.draw.ellipse(screen, self.color, 
                              (self.x, self.y, self.width, self.height))
            # Brilho de lava
            if random.random() < 0.1:
                pygame.draw.ellipse(screen, (255, 100, 0), 
                                  (self.x + 10, self.y + 10, self.width - 20, self.height - 20))
        elif self.type == 'pine':
            # Tronco
            pygame.draw.rect(screen, (101, 67, 33),
                           (self.x + self.width//3, self.y + 40, self.width//3, self.height - 40))
            # Camadas do pinheiro
            for i in range(3):
                y_offset = i * 25
                width = self.width - i * 10
                points = [
                    (self.x + self.width//2, self.y + y_offset),
                    (self.x + (self.width - width)//2, self.y + y_offset + 30),
                    (self.x + self.width - (self.width - width)//2, self.y + y_offset + 30)
                ]
                pygame.draw.polygon(screen, self.color, points)

def create_explosion(particles, x, y, color, count):
    for i in range(count):
        angle = (math.pi * 2 * i) / count
        vel = random.uniform(3, 8)
        particles.append(Particle(
            x, y,
            math.cos(angle) * vel,
            math.sin(angle) * vel,
            color,
            random.uniform(4, 12)
        ))

def draw_gradient_rect(screen, rect, color1, color2, vertical=True):
    if vertical:
        for y in range(rect[3]):
            factor = y / rect[3]
            color = tuple(int(color1[i] + (color2[i] - color1[i]) * factor) for i in range(3))
            pygame.draw.line(screen, color, 
                           (rect[0], rect[1] + y), 
                           (rect[0] + rect[2], rect[1] + y))

def main():
    player = Player()
    dinosaurs = []
    bullets = []
    particles = []
    ambient_particles = []
    coins = []
    obstacles = []
    
    platforms = [
        (0, 550, WIDTH, 90),
        (250, 450, 150, 20),
        (500, 350, 150, 20),
        (150, 300, 120, 20)
    ]
    
    def reset_phase_elements(phase_num):
        coins.clear()
        obstacles.clear()
        ambient_particles.clear()
        
        # Criar moedas
        for i in range(12):
            coins.append(Coin(120 + i * 70, 200 + math.sin(i * 0.8) * 120, i * 0.5))
        
        # Criar obstáculos decorativos
        for _ in range(8):
            obstacles.append(Obstacle(phase_num))
    
    reset_phase_elements(0)
    
    current_phase = 0
    phase_kills = 0
    total_kills = 0
    score = 0
    collected_coins = 0
    health = 100
    last_spawn = 0
    game_running = True
    phase_transition = False
    victory = False
    
    font = pygame.font.Font(None, 24)
    big_font = pygame.font.Font(None, 64)
    medium_font = pygame.font.Font(None, 36)
    
    running = True
    while running:
        dt = clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and (not game_running or victory):
                    # Reiniciar jogo
                    player = Player()
                    dinosaurs.clear()
                    bullets.clear()
                    particles.clear()
                    current_phase = 0
                    phase_kills = 0
                    total_kills = 0
                    score = 0
                    collected_coins = 0
                    health = 100
                    game_running = True
                    victory = False
                    phase_transition = False
                    reset_phase_elements(0)
            elif event.type == pygame.MOUSEBUTTONDOWN and game_running and not phase_transition:
                # Atirar
                dx = mouse_pos[0] - (player.x + player.width / 2)
                dy = mouse_pos[1] - (player.y + player.height / 3)
                distance = math.sqrt(dx*dx + dy*dy)
                bullets.append(Bullet(
                    player.x + player.width / 2,
                    player.y + player.height / 3,
                    (dx / distance) * 15,
                    (dy / distance) * 15
                ))
                # Partículas de tiro
                for _ in range(8):
                    particles.append(Particle(
                        player.x + player.width / 2,
                        player.y + player.height / 3,
                        random.uniform(-4, 4),
                        random.uniform(-4, 4),
                        (255, random.randint(150, 255), 0),
                        random.uniform(2, 7)
                    ))
            elif event.type == pygame.USEREVENT:
                if phase_transition:
                    current_phase += 1
                    phase_kills = 0
                    dinosaurs.clear()
                    bullets.clear()
                    particles.clear()
                    reset_phase_elements(current_phase)
                    player.x = 100
                    player.y = 450
                    player.vel_x = 0
                    player.vel_y = 0
                    health = min(100, health + 35)
                    player.poison_timer = 0
                    player.ice_slow = 0
                    phase_transition = False
        
        if game_running and not phase_transition and not victory:
            # Atualizar jogador
            player.update(keys, platforms, current_phase)
            
            # Mecânicas especiais de fase
            phase_mechanic = PHASES[current_phase].special_mechanic
            
            # Veneno causa dano
            if player.poison_timer > 0:
                health -= 0.05
            
            # Calor do deserto causa dano lento
            if phase_mechanic == "heat" and random.random() < 0.01:
                health -= 0.2
            
            # Escuridão na caverna
            # (implementado visualmente mais tarde)
            
            # Fogo no vulcão causa dano periódico
            if phase_mechanic == "fire" and random.random() < 0.02:
                health -= 0.3
                create_explosion(particles, player.x + player.width/2, 
                               player.y + player.height/2, (255, 100, 0), 5)
            
            # Atualizar dinossauros
            for dino in dinosaurs[:]:
                if not dino.active:
                    dinosaurs.remove(dino)
                else:
                    dino.update(player)
                    
                    # Colisão com jogador
                    if (player.x + player.width > dino.x and
                        player.x < dino.x + dino.width and
                        player.y + player.height > dino.y and
                        player.y < dino.y + dino.height):
                        
                        health -= 0.5
                        
                        # Efeitos especiais de ataque
                        if dino.special == 'poison' and dino.attack_cooldown == 0:
                            player.poison_timer = 180
                            dino.attack_cooldown = 120
                        elif dino.special == 'freeze' and dino.attack_cooldown == 0:
                            player.ice_slow = 120
                            dino.attack_cooldown = 150
                        elif dino.special == 'fire' and dino.attack_cooldown == 0:
                            health -= 2
                            create_explosion(particles, player.x + player.width/2,
                                          player.y + player.height/2, (255, 100, 0), 10)
                            dino.attack_cooldown = 90
                        
                        if health <= 0:
                            game_running = False
            
            # Atualizar balas
            for bullet in bullets[:]:
                bullet.update()
                if bullet.life <= 0 or bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
                    bullets.remove(bullet)
                    continue
                    
                # Colisão com dinossauros
                for dino in dinosaurs:
                    if not dino.active:
                        continue
                    if (bullet.x > dino.x and bullet.x < dino.x + dino.width and
                        bullet.y > dino.y and bullet.y < dino.y + dino.height):
                        dino.health -= 1
                        dino.hit_flash = 15
                        bullets.remove(bullet)
                        create_explosion(particles, bullet.x, bullet.y, (100, 255, 100), 15)
                        
                        if dino.health <= 0:
                            dino.active = False
                            total_kills += 1
                            phase_kills += 1
                            
                            # Pontuação baseada no tipo
                            if dino.type in ['trex', 'ice_rex']:
                                score += 150
                            elif dino.type in ['pterodactyl']:
                                score += 120
                            elif dino.type in ['lava_beast']:
                                score += 140
                            elif dino.type in ['desert_runner', 'frost_raptor']:
                                score += 110
                            else:
                                score += 100
                                
                            create_explosion(particles, dino.x + dino.width/2, 
                                          dino.y + dino.height/2, RED, 40)
                            
                            if phase_kills >= PHASES[current_phase].dinos_to_kill:
                                if current_phase < len(PHASES) - 1:
                                    phase_transition = True
                                    pygame.time.set_timer(pygame.USEREVENT, 3500, 1)
                                else:
                                    victory = True
                        break
            
            # Atualizar moedas
            for coin in coins:
                coin.update()
                if not coin.collected:
                    dx = player.x + player.width / 2 - coin.x
                    dy = player.y + player.height / 2 - coin.y
                    distance = math.sqrt(dx*dx + dy*dy)
                    if distance < player.width / 2 + coin.radius:
                        coin.collected = True
                        collected_coins += 1
                        score += 15
                        create_explosion(particles, coin.x, coin.y, YELLOW, 20)
            
            # Atualizar partículas
            for particle in particles[:]:
                particle.update()
                if particle.life <= 0:
                    particles.remove(particle)
            
            # Atualizar partículas ambientais
            for ap in ambient_particles[:]:
                ap.update()
                if ap.life <= 0:
                    ambient_particles.remove(ap)
            
            # Gerar partículas ambientais
            if len(ambient_particles) < 50 and random.random() < 0.2:
                ambient_particles.append(AmbientParticle(PHASES[current_phase].ambient_type))
            
            # Spawn dinossauros
            current_time = pygame.time.get_ticks()
            phase = PHASES[current_phase]
            if (current_time - last_spawn > phase.spawn_rate and
                len([d for d in dinosaurs if d.active]) < phase.max_dinos and
                phase_kills < phase.dinos_to_kill):
                dinosaurs.append(Dinosaur(phase, random.choice([-1, 1]), current_phase))
                last_spawn = current_time
        
        # Desenhar
        phase = PHASES[current_phase]
        draw_gradient_rect(screen, (0, 0, WIDTH, HEIGHT), 
                          phase.sky_colors[0], phase.sky_colors[2])
        
        # Partículas ambientais (atrás)
        for ap in ambient_particles:
            ap.draw(screen)
        
        # Obstáculos decorativos
        for obstacle in obstacles:
            obstacle.draw(screen)
        
        # Plataformas
        for platform in platforms:
            if platform[1] == 550:
                pygame.draw.rect(screen, phase.ground_color, 
                               (platform[0], platform[1], platform[2], 30))
                pygame.draw.rect(screen, phase.dirt_color,
                               (platform[0], platform[1] + 30, platform[2], 60))
            else:
                pygame.draw.rect(screen, (96, 96, 96), platform)
                pygame.draw.rect(screen, (150, 150, 150), 
                               (platform[0], platform[1], platform[2], 3))
        
        # Desenhar elementos
        for coin in coins:
            coin.draw(screen)
        for particle in particles:
            particle.draw(screen)
        for bullet in bullets:
            bullet.draw(screen)
        for dino in dinosaurs:
            dino.draw(screen)
        player.draw(screen, mouse_pos)
        
        # Névoa para certas fases
        if phase.has_fog:
            fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fog.fill((200, 200, 200, 40))
            screen.blit(fog, (0, 0))
        
        # Escuridão na caverna
        if phase.special_mechanic == "darkness":
            darkness = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            darkness.fill((0, 0, 0, 150))
            # Luz ao redor do jogador
            pygame.draw.circle(darkness, (0, 0, 0, 0), 
                             (int(player.x + player.width/2), int(player.y + player.height/2)), 
                             120)
            screen.blit(darkness, (0, 0))
        
        # UI
        ui_bg = pygame.Surface((200, 180), pygame.SRCALPHA)
        ui_bg.fill((0, 0, 0, 150))
        screen.blit(ui_bg, (10, 10))
        
        ui_y = 20
        text = font.render(f"Vida: {max(0, int(health))}", True, WHITE)
        screen.blit(text, (20, ui_y))
        
        # Barra de vida
        bar_width = 160
        bar_height = 15
        pygame.draw.rect(screen, (100, 0, 0), (20, ui_y + 25, bar_width, bar_height))
        pygame.draw.rect(screen, (255, 0, 0), 
                        (20, ui_y + 25, int(bar_width * max(0, health) / 100), bar_height))
        pygame.draw.rect(screen, WHITE, (20, ui_y + 25, bar_width, bar_height), 2)
        ui_y += 50
        
        text = font.render(f"Moedas: {collected_coins}", True, YELLOW)
        screen.blit(text, (20, ui_y))
        ui_y += 30
        
        text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(text, (20, ui_y))
        ui_y += 30
        
        text = font.render(f"Mortos: {total_kills}", True, WHITE)
        screen.blit(text, (20, ui_y))
        ui_y += 30
        
        remaining = PHASES[current_phase].dinos_to_kill - phase_kills
        text = font.render(f"Restantes: {remaining}", True, GREEN)
        screen.blit(text, (20, ui_y))
        
        # Efeitos de status
        status_y = HEIGHT - 60
        if player.poison_timer > 0:
            text = font.render("ENVENENADO!", True, (0, 255, 0))
            screen.blit(text, (20, status_y))
            status_y -= 25
        if player.ice_slow > 0:
            text = font.render("CONGELADO!", True, (100, 200, 255))
            screen.blit(text, (20, status_y))
        
        # Info da fase
        phase_bg = pygame.Surface((300, 80), pygame.SRCALPHA)
        phase_bg.fill((0, 0, 0, 180))
        screen.blit(phase_bg, (WIDTH//2 - 150, 10))
        
        text = medium_font.render(f"FASE {current_phase + 1}", True, YELLOW)
        text_rect = text.get_rect(center=(WIDTH//2, 35))
        screen.blit(text, text_rect)
        
        text = font.render(phase.name, True, YELLOW)
        text_rect = text.get_rect(center=(WIDTH//2, 65))
        screen.blit(text, text_rect)
        
        # Controles
        controls_text = [
            "WASD/Setas - Mover",
            "Espaço - Pular",
            "Mouse - Atirar",
            "R - Reiniciar",
            "ESC - Sair"
        ]
        control_y = 20
        for control in controls_text:
            text = font.render(control, True, WHITE)
            screen.blit(text, (WIDTH - 180, control_y))
            control_y += 25
        
        # Game Over
        if not game_running and not victory:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 220))
            screen.blit(overlay, (0, 0))
            
            text = big_font.render("GAME OVER", True, RED)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Pontuação: {score}", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 10))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Fase: {current_phase + 1}", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 30))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Mortos: {total_kills}", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 70))
            screen.blit(text, text_rect)
            
            text = font.render("Pressione R para reiniciar", True, YELLOW)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 120))
            screen.blit(text, text_rect)
        
        # Transição de fase
        if phase_transition:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 240))
            screen.blit(overlay, (0, 0))
            
            text = big_font.render("FASE COMPLETA!", True, GREEN)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Pontuação: {score}", True, YELLOW)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 20))
            screen.blit(text, text_rect)
            
            if current_phase < len(PHASES) - 1:
                text = medium_font.render(f"Próxima: {PHASES[current_phase + 1].name}", True, WHITE)
                text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 30))
                screen.blit(text, text_rect)
            
            text = font.render(f"+35 Vida recuperada!", True, GREEN)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
            screen.blit(text, text_rect)
        
        # Vitória
        if victory:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 240))
            screen.blit(overlay, (0, 0))
            
            text = big_font.render("VITÓRIA!", True, YELLOW)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 100))
            screen.blit(text, text_rect)
            
            text = big_font.render("🏆", True, YELLOW)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 30))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Pontuação Final: {score}", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 40))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Total de Mortes: {total_kills}", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
            screen.blit(text, text_rect)
            
            text = medium_font.render(f"Moedas: {collected_coins}", True, YELLOW)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 120))
            screen.blit(text, text_rect)
            
            text = font.render("Pressione R para jogar novamente", True, GREEN)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + 170))
            screen.blit(text, text_rect)
        
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()