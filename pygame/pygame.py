import pygame #2D
import random #position aleatoire
import json #lire/ecrire les scores
import os #gere les chemins

# Initialisation de Pygame
pygame.init()

# Configuration de base
WIDTH, HEIGHT = 800, 600
BLOCK_SIZE = 20
FPS = 10
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

#les fichiers
SCORE_FILE = "scores.json"
SOUNDS_DIR = "sounds"
IMAGES_DIR = "images"

# Création des dossiers nécessaires
os.makedirs(SOUNDS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

# Vérification des fichiers nécessaires
REQUIRED_IMAGES = [
    "background1.jfif",  # Arrière-plan principal
    "background2.jfif",  # Arrière-plan du mode de jeu
    "donatee.png",
    "tres_petit_monster.png",
    "petiiiiit_monster.png",
    "grand_monster.png",
    "mur.png",  #mur
]
for image in REQUIRED_IMAGES:
    if not os.path.exists(os.path.join(IMAGES_DIR, image)):
        print(f"ERREUR : Le fichier '{image}' est manquant dans le dossier 'images'.")
        exit(1) #verification de images sont eexist

# Chargement des sons
def load_sound(filename):
    sound_path = os.path.join(SOUNDS_DIR, filename)
    if not os.path.exists(sound_path):
        print(f"ERREUR : Le fichier son '{filename}' est manquant dans le dossier 'sounds'.")
        exit(1)
    return pygame.mixer.Sound(sound_path)

eat_sound = load_sound("eat.wav")
collision_sound = load_sound("collision.wav")

# Charger la musique de fond
pygame.mixer.music.load(os.path.join(SOUNDS_DIR, "background.mp3"))

# Chargement des images
def load_image(filename):
    image_path = os.path.join(IMAGES_DIR, filename)
    if not os.path.exists(image_path):
        print(f"ERREUR : Le fichier image '{filename}' est manquant dans le dossier 'images'.")
        exit(1)
    return pygame.image.load(image_path).convert_alpha()

# Classe principale du jeu
class SnakeGame:
    def __init__(self):
        # Création de la fenêtre Pygame
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock() #controler les taux de refraichissement
        
        # Charger les arrière-plans
        self.background_main = pygame.transform.scale(load_image("background1.jfif"), (WIDTH, HEIGHT))
        self.background_game = pygame.transform.scale(load_image("background2.jfif"), (WIDTH, HEIGHT))
        
        # Paramètres configurables
        self.initial_speed = FPS // 2 #vitesse initial
        self.portals_enabled = False #activation de protails
        self.obstacle_count = 5 #nb obs
        
        # Charger les images après avoir créé la fenêtre
        self.donate_images = {
            "donatee": load_image("donatee.png"),
        }
        self.monster_images = {
            "tres_petit_monster": load_image("tres_petit_monster.png"),
            "petiiiiit_monster": load_image("petiiiiit_monster.png"),
            "grand_monster": load_image("grand_monster.png"),
        }
        
        # Charger l'image du mur
        self.wall_image = pygame.transform.scale(load_image("mur.png"), (BLOCK_SIZE * 4, BLOCK_SIZE * 4)) 
        
        # Initialisation des attributs nécessaires
        self.obstacles = []
        self.reset_game()

    def reset_game(self):
        self.snake = [(WIDTH // 2, HEIGHT // 2)]
        self.direction = (0, -1)
        self.food = self.generate_food()
        self.bonus_food = None
        self.bonus_timer = 0
        self.score = 0
        self.speed = self.initial_speed
        self.portals = self.portals_enabled
        self.missions = {"eat_10_apples": {"target": 10, "completed": False}}
        self.obstacles = []
        self.load_high_score()

    def load_high_score(self):
        with open(SCORE_FILE, "r") as f:
            data = json.load(f)
            self.high_score = data.get("high_score", 0)

    def save_high_score(self):
        with open(SCORE_FILE, "w") as f:
            json.dump({"high_score": self.high_score}, f)

    def generate_food(self):
        while True:
            food = (
                random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE,
                random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE,
            )
            if food not in self.snake and food not in self.obstacles:
                return food

    def generate_bonus_food(self):
        self.bonus_food = (
            random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE,
            random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE,
        )
        self.bonus_timer = 10 * FPS

    def generate_obstacles(self, count=5):
        self.obstacles = []
        for _ in range(count):
            while True:
                obstacle = (
                    random.randint(0, (WIDTH - BLOCK_SIZE * 2) // BLOCK_SIZE) * BLOCK_SIZE,  # Position ajustée pour éviter les bords
                    random.randint(0, (HEIGHT - BLOCK_SIZE * 2) // BLOCK_SIZE) * BLOCK_SIZE,
                )
                if obstacle not in self.snake and obstacle != self.food:
                    self.obstacles.append(obstacle)
                    break

    def draw_donate(self):
        donate_image = self.donate_images["donatee"]
        scaled_donate = pygame.transform.scale(donate_image, (BLOCK_SIZE * 3, BLOCK_SIZE * 3))
        self.screen.blit(scaled_donate, self.food)

    def draw_bonus_food(self):
        if self.bonus_food:
            bonus_image = load_image("bonus_donate.png")
            scaled_bonus = pygame.transform.scale(bonus_image, (BLOCK_SIZE * 3, BLOCK_SIZE * 3))
            self.screen.blit(scaled_bonus, self.bonus_food)

    def draw_obstacles(self):
        # Dessiner les murs à la place des obstacles
        for obstacle in self.obstacles:
            self.screen.blit(self.wall_image, obstacle)

    def draw_monster(self):
        if self.score < 2:
            monster_image = self.monster_images["tres_petit_monster"]
        elif self.score < 5:
            monster_image = self.monster_images["petiiiiit_monster"]
        else:
            monster_image = self.monster_images["grand_monster"]
        scaled_monster = pygame.transform.scale(monster_image, (BLOCK_SIZE * 3, BLOCK_SIZE * 3))
        self.screen.blit(scaled_monster, self.snake[0])

    def move_snake(self): #calculer la nv pos de monster
        head = self.snake[0]
        new_head = (
            head[0] + self.direction[0] * BLOCK_SIZE,
            head[1] + self.direction[1] * BLOCK_SIZE,
        )
        if self.portals:
            new_head = (new_head[0] % WIDTH, new_head[1] % HEIGHT)
        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = self.generate_food()
            eat_sound.play()
            self.increase_speed()
        elif self.bonus_food and new_head == self.bonus_food:
            self.score += 5
            self.bonus_food = None
            self.bonus_timer = 0
            eat_sound.play()
        else:
            self.snake.pop()
        if self.bonus_food:
            self.bonus_timer -= 1
            if self.bonus_timer <= 0:
                self.bonus_food = None

    def increase_speed(self):
        self.speed += 1

    def check_collision(self):
        head = self.snake[0]
        if (
            head in self.snake[1:]
            or head[0] < 0
            or head[0] >= WIDTH
            or head[1] < 0
            or head[1] >= HEIGHT
            or any(
                pygame.Rect(obstacle[0], obstacle[1], BLOCK_SIZE * 2, BLOCK_SIZE * 2).collidepoint(head)
                for obstacle in self.obstacles
            )
        ):
            collision_sound.play()
            self.game_over()

    def game_over(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.reset_game()

    def update_missions(self):
        for mission, data in self.missions.items():
            if mission == "eat_10_apples" and self.score >= data["target"]:
                data["completed"] = True

    def run(self, mode="classic"):
        running = True
        paused = False
        pygame.mixer.music.play(-1)  # Démarrer la musique en boucle
        background_game = pygame.transform.scale(load_image("background2.jfif"), (WIDTH, HEIGHT))
        if mode == "survival":
            self.generate_obstacles()
        while running:
            self.screen.blit(background_game, (0, 0))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP and self.direction != (0, 1):
                        self.direction = (0, -1) #vers haut
                    elif event.key == pygame.K_DOWN and self.direction != (0, -1):
                        self.direction = (0, 1) #vers bas
                    elif event.key == pygame.K_LEFT and self.direction != (1, 0):
                        self.direction = (-1, 0) #gauche
                    elif event.key == pygame.K_RIGHT and self.direction != (-1, 0):
                        self.direction = (1, 0) #droite
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE: #stop
                        paused = not paused
                        if paused:
                            pygame.mixer.music.pause()  # Mettre la musique en pause
                        else:
                            pygame.mixer.music.unpause()  # Reprendre la musique
            if paused:
                font = pygame.font.SysFont(None, 72)
                pause_text = font.render("PAUSE", True, RED)
                self.screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2 - pause_text.get_height() // 2))
                pygame.display.flip()
                self.clock.tick(FPS)
                continue
            if mode == "survival" and not self.bonus_food and random.random() < 0.01:
                self.generate_bonus_food()
            self.move_snake()
            self.check_collision()
            self.update_missions()
            self.draw_donate()
            self.draw_bonus_food()
            self.draw_obstacles()
            self.draw_monster()
            font = pygame.font.SysFont(None, 36)
            score_text = font.render(f"Score: {self.score}", True, WHITE)
            high_score_text = font.render(f"High Score: {self.high_score}", True, WHITE)
            self.screen.blit(score_text, (10, 10))
            self.screen.blit(high_score_text, (10, 50))
            pygame.display.flip()
            self.clock.tick(self.speed)

# Menu Principal
def main_menu():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game - Menu Principal")
    font = pygame.font.SysFont(None, 48)
    background_main = pygame.transform.scale(load_image("background1.jfif"), (WIDTH, HEIGHT))
    selected_option = 0
    options = ["Jouer", "Règles du Jeu", "Quitter"]
    settings = None
    while True:
        screen.blit(background_main, (0, 0))
        for i, option in enumerate(options):
            color = GREEN if i == selected_option else WHITE
            text = font.render(option, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 + i * 50))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    if selected_option == 0:
                        game = SnakeGame()
                        if settings:
                            game.initial_speed = settings[0]["value"]
                            game.portals_enabled = settings[1]["value"]
                            game.obstacle_count = settings[2]["value"]
                        select_mode(game)
                    elif selected_option == 1:
                        rules_menu()
                    elif selected_option == 2:
                        pygame.quit()
                        exit()

#Mode de Jeu
def select_mode(game):
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game - Sélection du Mode")
    font = pygame.font.SysFont(None, 48)
    selected_option = 0
    modes = ["Classique", "Survie", "Retour"]
    while True:
        screen.fill(BLACK)
        for i, mode in enumerate(modes):
            color = GREEN if i == selected_option else WHITE
            text = font.render(mode, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 + i * 50))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(modes)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(modes)
                elif event.key == pygame.K_RETURN:
                    if selected_option == 0:
                        game.run(mode="classic")
                    elif selected_option == 1:
                        game.run(mode="survival")
                    elif selected_option == 2:
                        return

#Règles du Jeu
def rules_menu():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game - Règles du Jeu")
    font = pygame.font.SysFont(None, 24)
    rules = [
        "- Appuyez sur 'ESPACE' pour mettre le jeu en pause.",
        "- Appuyez sur 'ÉCHAP' pour quitter le jeu et retourner au menu principal.",
        "- Utilisez les flèches directionnelles pour déplacer le serpent :",
        "  - FLÈCHE HAUT : Déplacement vers le haut.",
        "  - FLÈCHE BAS : Déplacement vers le bas.",
        "  - FLÈCHE GAUCHE : Déplacement vers la gauche.",
        "  - FLÈCHE DROITE : Déplacement vers la droite.",
        "- Le serpent grandit en mangeant des donuts. Chaque donut augmente votre score.",
        "- En mode survie, évitez les murs rouges ou vous perdrez la partie.",
        "- Si le serpent touche les bords de l'écran (sauf avec les portails activés), il perd.",
        "- Si le serpent se mord lui-même, il perd également.",
        "- Appuyez sur 'RETOUR' pour revenir au menu principal."
    ]
    selected_option = 0
    while True:
        screen.fill(BLACK)
        title_font = pygame.font.SysFont(None, 48)
        title_text = title_font.render("Règles du Jeu", True, GREEN)
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 50))
        y_offset = 150
        for i, rule in enumerate(rules):
            text = font.render(rule, True, WHITE)
            screen.blit(text, (50, y_offset + i * 30))
        back_text = font.render("Retour", True, GREEN if selected_option == 0 else WHITE)
        screen.blit(back_text, (WIDTH // 2 - back_text.get_width() // 2, HEIGHT - 100))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    selected_option = 0
                elif event.key == pygame.K_RETURN:
                    if selected_option == 0:
                        return

###################
if __name__ == "__main__":
    main_menu()
