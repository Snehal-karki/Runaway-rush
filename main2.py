import pygame
import random
import sys
import os

# Print pygame welcome message and verify working directory
print(f"Current working directory: {os.getcwd()}")
assets_path = r"C:\Users\ASUS\Desktop\New folder\assets"
print(f"Assets path: {assets_path}")
if os.path.exists(assets_path):
    print(f"Assets folder exists. Files: {os.listdir(assets_path)}")
else:
    print(f"Error: Assets folder not found at {assets_path}")

# Define colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 120, 255)
GREEN = (0, 255, 0)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (150, 150, 150)
TRACK_COLOR = (60, 60, 60)

# Game configuration
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 30
LANES = [200, 400, 600]
RUNNER_WIDTH = 60
RUNNER_HEIGHT = 100
GRAVITY = 0.8
JUMP_STRENGTH = -15

# Game speeds
BASE_OBSTACLE_SPEED = 8
OBSTACLE_SPAWN_INTERVAL = 50
BASE_TRACK_SPEED = 8

class Player:
    def __init__(self):
        self.use_images = True
        player_images = ['player_normal.png', 'player_jumping.png', 'player_crouching.png']
        for img in player_images:
            found = False
            for ext in ['.png', '.png.png', '.png.jpg']:
                full_path = os.path.join(assets_path, img.replace('.png', ext))
                if os.path.exists(full_path):
                    found = True
                    break
            if not found:
                print(f"Error: File not found for {img} (tried .png, .png.png, .png.jpg)")
                self.use_images = False
                break
        if self.use_images:
            try:
                for ext in ['.png', '.png.png', '.png.jpg']:
                    try:
                        self.image_normal = pygame.image.load(os.path.join(assets_path, f'player_normal{ext}')).convert_alpha()
                        self.image_jumping = pygame.image.load(os.path.join(assets_path, f'player_jumping{ext}')).convert_alpha()
                        self.image_crouching = pygame.image.load(os.path.join(assets_path, f'player_crouching{ext}')).convert_alpha()
                        break
                    except FileNotFoundError:
                        continue
                self.image_normal = pygame.transform.scale(self.image_normal, (RUNNER_WIDTH, RUNNER_HEIGHT))
                self.image_jumping = pygame.transform.scale(self.image_jumping, (RUNNER_WIDTH, RUNNER_HEIGHT))
                self.image_crouching = pygame.transform.scale(self.image_crouching, (RUNNER_WIDTH, RUNNER_HEIGHT // 2))
                print("Player images loaded successfully")
            except Exception as e:
                print(f"Error loading player images: {e}. Using rectangles.")
                self.use_images = False
        else:
            print("Player images missing. Using rectangles.")
        self.reset()
        
    def reset(self):
        self.lane = 1
        self.x = LANES[self.lane]
        self.y = SCREEN_HEIGHT - RUNNER_HEIGHT - 20
        self.vel_y = 0
        self.jumping = False
        self.crouching = False
        
    def update(self):
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.y >= SCREEN_HEIGHT - RUNNER_HEIGHT - 20:
            self.y = SCREEN_HEIGHT - RUNNER_HEIGHT - 20
            self.vel_y = 0
            self.jumping = False
        target_x = LANES[self.lane]
        self.x += (target_x - self.x) * 0.2
        
    def jump(self):
        if not self.jumping:
            self.vel_y = JUMP_STRENGTH
            self.jumping = True
            self.crouching = False
            
    def crouch(self):
        if not self.jumping:
            self.crouching = True
            
    def stand(self):
        self.crouching = False
        
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            
    def move_right(self):
        if self.lane < 2:
            self.lane += 1
            
    def get_rect(self):
        height = RUNNER_HEIGHT if not self.crouching else RUNNER_HEIGHT // 2
        y_pos = self.y if not self.crouching else self.y + RUNNER_HEIGHT // 2
        return pygame.Rect(self.x - RUNNER_WIDTH // 2, y_pos, RUNNER_WIDTH, height)
    
    def draw(self, screen):
        if self.use_images:
            if self.crouching:
                image = self.image_crouching
                rect = image.get_rect(topleft=(self.x - RUNNER_WIDTH // 2, self.y + RUNNER_HEIGHT // 2))
            elif self.jumping:
                image = self.image_jumping
                rect = image.get_rect(topleft=(self.x - RUNNER_WIDTH // 2, self.y))
            else:
                image = self.image_normal
                rect = image.get_rect(topleft=(self.x - RUNNER_WIDTH // 2, self.y))
            screen.blit(image, rect)
        else:
            color = BLUE
            if self.crouching:
                rect = pygame.Rect(self.x - RUNNER_WIDTH // 2, 
                                 self.y + RUNNER_HEIGHT // 2, 
                                 RUNNER_WIDTH, RUNNER_HEIGHT // 2)
            elif self.jumping:
                rect = pygame.Rect(self.x - RUNNER_WIDTH // 2, 
                                 self.y, RUNNER_WIDTH, RUNNER_HEIGHT)
                color = (100, 200, 255)
            else:
                rect = pygame.Rect(self.x - RUNNER_WIDTH // 2, 
                                 self.y, RUNNER_WIDTH, RUNNER_HEIGHT)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, WHITE, rect, 2)

class Obstacle:
    def __init__(self, lane, speed):
        self.lane = lane
        self.x = LANES[lane]
        self.speed = speed
        obstacle_types = ['box', 'barrier', 'hole', 'train', 'low_barrier']
        self.type = random.choice(obstacle_types)
        self.y = -200
        
        if self.type == 'box':
            self.width, self.height = 60, 60
            image_name = 'box'
        elif self.type == 'barrier':
            self.width, self.height = 80, 80
            image_name = 'barrier'
        elif self.type == 'hole':
            self.width, self.height = 100, 40
            image_name = 'hole'
        elif self.type == 'train':
            self.width, self.height = 140, 120
            image_name = 'train'
        elif self.type == 'low_barrier':
            self.width, self.height = 70, 35
            image_name = 'low_barrier'
        
        found = False
        for ext in ['.png', '.png.png', '.png.jpg']:
            full_path = os.path.join(assets_path, f"{image_name}{ext}")
            if os.path.exists(full_path):
                try:
                    self.image = pygame.image.load(full_path).convert_alpha()
                    self.image = pygame.transform.scale(self.image, (self.width, self.height))
                    self.use_image = True
                    print(f"{self.type} image loaded successfully from {full_path}")
                    found = True
                    break
                except Exception as e:
                    print(f"Error loading {self.type} image from {full_path}: {e}")
        if not found:
            print(f"Error: File not found for {self.type} (tried {image_name}.png, .png.png, .png.jpg)")
            self.use_image = False
        
    def update(self):
        self.y += self.speed
        
    def draw(self, screen):
        if self.use_image:
            rect = self.image.get_rect(topleft=(self.x - self.width // 2, self.y))
            screen.blit(self.image, rect)
        else:
            if self.type == 'box':
                pygame.draw.rect(screen, RED, (self.x - self.width // 2, self.y, self.width, self.height))
                pygame.draw.rect(screen, (150, 0, 0), (self.x - self.width // 2 + 5, self.y + 5, self.width - 10, self.height - 10))
            elif self.type == 'barrier':
                pygame.draw.rect(screen, (200, 100, 0), (self.x - self.width // 2, self.y, self.width, self.height))
                for i in range(0, self.width, 10):
                    pygame.draw.rect(screen, YELLOW, (self.x - self.width // 2 + i, self.y, 5, self.height))
            elif self.type == 'hole':
                pygame.draw.rect(screen, BLACK, (self.x - self.width // 2, self.y, self.width, self.height))
                pygame.draw.rect(screen, YELLOW, (self.x - self.width // 2, self.y, 5, self.height))
                pygame.draw.rect(screen, YELLOW, (self.x + self.width // 2 - 5, self.y, 5, self.height))
            elif self.type == 'train':
                pygame.draw.rect(screen, (60, 60, 60), (self.x - self.width // 2, self.y, self.width, self.height))
                pygame.draw.rect(screen, (150, 200, 255), (self.x - self.width // 2 + 10, self.y + 15, 25, 20))
                pygame.draw.rect(screen, (150, 200, 255), (self.x - self.width // 2 + 45, self.y + 15, 25, 20))
                pygame.draw.rect(screen, (150, 200, 255), (self.x + self.width // 2 - 35, self.y + 15, 25, 20))
                pygame.draw.rect(screen, YELLOW, (self.x - self.width // 2 + 5, self.y + 25, 10, 8))
                pygame.draw.rect(screen, RED, (self.x - self.width // 2, self.y + 80, self.width, 10))
            elif self.type == 'low_barrier':
                pygame.draw.rect(screen, (255, 165, 0), (self.x - self.width // 2, self.y, self.width, self.height))
                for i in range(0, self.width, 15):
                    pygame.draw.rect(screen, YELLOW, (self.x - self.width // 2 + i, self.y, 8, self.height))
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
        
    def off_screen(self):
        return self.y > SCREEN_HEIGHT + 50

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Subway Runner - Hand Control")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 28)
        self.big_font = pygame.font.SysFont("Arial", 48)
        
        self.player = Player()
        self.obstacles = []
        self.score = 0
        self.spawn_timer = 0
        self.game_state = "menu"
        self.current_gesture = "none"
        
        self.track_offset = 0
        self.obstacle_speed = BASE_OBSTACLE_SPEED
        self.track_speed = BASE_TRACK_SPEED
        self.last_speed_increase_score = 0
        self.elapsed_time = 0
        
        # NEW: Load track image for lanes
        self.use_track_image = False
        track_found = False
        for ext in ['.png', '.png.png', '.png.jpg']:
            track_full_path = os.path.join(assets_path, f"track{ext}")
            if os.path.exists(track_full_path):
                try:
                    self.track_image = pygame.image.load(track_full_path).convert_alpha()
                    # Scale to lane width (160) and segment height (40)
                    self.track_image = pygame.transform.scale(self.track_image, (160, 40))
                    self.use_track_image = True
                    print(f"Track image loaded successfully from {track_full_path}")
                    track_found = True
                    break
                except Exception as e:
                    print(f"Error loading track image from {track_full_path}: {e}")
        if not track_found:
            print("Error: Track image not found (tried track.png, track.png.png, track.png.jpg). Using procedural tracks.")
        
    def handle_gesture(self, gesture):
        if self.game_state != "playing":
            return
        self.current_gesture = gesture
        if gesture == "jump":
            self.player.jump()
        elif gesture == "crouch":
            self.player.crouch()
        elif gesture == "left":
            self.player.move_left()
        elif gesture == "right":
            self.player.move_right()
        elif gesture == "none":
            self.player.stand()
    
    def spawn_objects(self):
        self.spawn_timer += 1
        if self.spawn_timer >= OBSTACLE_SPAWN_INTERVAL:
            lane = random.randint(0, 2)
            new_obstacle = Obstacle(lane, self.obstacle_speed)
            self.obstacles.append(new_obstacle)
            self.spawn_timer = 0
    
    def check_collisions(self):
        player_rect = self.player.get_rect()
        for obstacle in self.obstacles[:]:
            obstacle_rect = obstacle.get_rect()
            if obstacle.type == 'hole':
                if player_rect.colliderect(obstacle_rect) and not self.player.jumping:
                    self.game_state = "game_over"
                    return
            elif obstacle.type == 'low_barrier':
                if player_rect.colliderect(obstacle_rect) and not self.player.crouching:
                    self.game_state = "game_over"
                    return
            else:
                if player_rect.colliderect(obstacle_rect):
                    self.game_state = "game_over"
                    return
    
    def update_score(self):
        self.elapsed_time += 1/FPS
        if self.elapsed_time >= 0.1:
            points_to_add = int(self.obstacle_speed * 2)
            self.score += points_to_add
            self.elapsed_time = 0
    
    def increase_speed(self):
        if self.score > 0 and self.score % 50 == 0 and self.score != self.last_speed_increase_score:
            self.obstacle_speed += 1.0
            self.track_speed += 1.0
            self.last_speed_increase_score = self.score
            print(f"🚀 Speed increased to: {self.obstacle_speed}")
    
    def update(self):
        if self.game_state != "playing":
            return
        self.player.update()
        self.spawn_objects()
        for obstacle in self.obstacles[:]:
            obstacle.update()
            if obstacle.off_screen():
                self.obstacles.remove(obstacle)
        self.update_score()
        self.increase_speed()
        self.check_collisions()
        self.track_offset = (self.track_offset + self.track_speed) % 40  # Scroll offset for track image
    
    def draw_tracks(self):
        for lane in LANES:
            # NEW: Draw track image if loaded, tiled vertically with scrolling
            if self.use_track_image:
                # Tile the track image across the lane (160 wide, repeating every 40 height)
                for y in range(-40, SCREEN_HEIGHT + 40, 40):
                    track_y = y + self.track_offset  # Scroll with offset
                    track_rect = self.track_image.get_rect(topleft=(lane - 80, track_y))
                    self.screen.blit(self.track_image, track_rect)
            else:
                # Fallback: Original procedural drawing
                pygame.draw.rect(self.screen, TRACK_COLOR, (lane - 80, 0, 160, SCREEN_HEIGHT))
                for y in range(-40, SCREEN_HEIGHT + 40, 40):
                    pygame.draw.rect(self.screen, YELLOW, (lane - 60, y + self.track_offset, 120, 10))
            
            # Draw lane borders (unchanged)
            pygame.draw.rect(self.screen, LIGHT_GRAY, (lane - 80, 0, 10, SCREEN_HEIGHT))
            pygame.draw.rect(self.screen, LIGHT_GRAY, (lane + 70, 0, 10, SCREEN_HEIGHT))
    
    def draw(self):
        self.screen.fill(GRAY)
        self.draw_tracks()
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        self.player.draw(self.screen)
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        gesture_text = self.font.render(f"Gesture: {self.current_gesture}", True, (255, 200, 0))
        speed_text = self.font.render(f"Speed: {self.obstacle_speed:.1f}", True, GREEN)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(gesture_text, (SCREEN_WIDTH - 200, 20))
        self.screen.blit(speed_text, (20, 60))
        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "game_over":
            self.draw_game_over()
    
    def draw_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        title = self.big_font.render("SUBWAY RUNNER", True, YELLOW)
        controls = self.font.render("Hand Controls:", True, WHITE)
        control1 = self.font.render("Move Palm UP = Jump", True, GREEN)
        control2 = self.font.render("Move Palm DOWN = Crouch", True, GREEN)
        control3 = self.font.render("Move Palm LEFT = Move Left", True, GREEN)
        control4 = self.font.render("Move Palm RIGHT = Move Right", True, GREEN)
        start = self.font.render("Press SPACE to Start", True, YELLOW)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        self.screen.blit(controls, (SCREEN_WIDTH//2 - controls.get_width()//2, 200))
        self.screen.blit(control1, (SCREEN_WIDTH//2 - control1.get_width()//2, 250))
        self.screen.blit(control2, (SCREEN_WIDTH//2 - control2.get_width()//2, 290))
        self.screen.blit(control3, (SCREEN_WIDTH//2 - control3.get_width()//2, 330))
        self.screen.blit(control4, (SCREEN_WIDTH//2 - control4.get_width()//2, 370))
        self.screen.blit(start, (SCREEN_WIDTH//2 - start.get_width()//2, 450))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        game_over = self.big_font.render("GAME OVER", True, RED)
        score = self.font.render(f"Final Score: {self.score}", True, WHITE)
        speed = self.font.render(f"Final Speed: {self.obstacle_speed:.1f}", True, GREEN)
        restart = self.font.render("Press R to Restart or Q to Quit", True, GREEN)
        self.screen.blit(game_over, (SCREEN_WIDTH//2 - game_over.get_width()//2, 150))
        self.screen.blit(score, (SCREEN_WIDTH//2 - score.get_width()//2, 220))
        self.screen.blit(speed, (SCREEN_WIDTH//2 - speed.get_width()//2, 260))
        self.screen.blit(restart, (SCREEN_WIDTH//2 - restart.get_width()//2, 320))
    
    def reset_game(self):
        self.player.reset()
        self.obstacles = []
        self.score = 0
        self.spawn_timer = 0
        self.current_gesture = "none"
        self.obstacle_speed = BASE_OBSTACLE_SPEED
        self.track_speed = BASE_TRACK_SPEED
        self.last_speed_increase_score = 0
        self.elapsed_time = 0
    
    def run(self, hand_controller):
        running = True
        print("🎮 Game started! Press SPACE to begin...")
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.game_state == "menu":
                        self.game_state = "playing"
                        self.reset_game()
                        print("🚀 Game started! Use hand gestures to control.")
                    elif event.key == pygame.K_r and self.game_state == "game_over":
                        self.game_state = "playing"
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        running = False
            gesture = hand_controller.get_gesture()
            if gesture == "quit":
                running = False
            self.handle_gesture(gesture)
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        hand_controller.cleanup()
        pygame.quit()

if __name__ == "__main__":
    try:
        from hand_controller import HandController
        hand_controller = HandController()
        game = Game()
        game.run(hand_controller)
    except ImportError as e:
        print(f"Error: {e}")
        print("Please install: pip install opencv-python mediapipe pygame")
    except Exception as e:
        print(f"Error: {e}")
