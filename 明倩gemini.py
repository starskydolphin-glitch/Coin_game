import pygame
import sys
import random
import math

# --- 設定視窗與參數 ---
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
TITLE = "太空捕手 - 狀態機、商店與暫停版"

# 顏色常數
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          
BLUE = (0, 100, 255)
GRAY = (100, 100, 100)
GREEN = (0, 255, 0)
PURPLE = (160, 32, 240)
RED = (255, 50, 50)

# 遊戲平衡參數
BASE_COINS = 3
BOOSTED_COINS = 8
POWER_UP_DURATION = 10000 
MAGNET_DURATION = 20000
MAGNET_PRICE = 200

# --- 資源管理 ---
assets = {}
player_options = ["dog1", "dog2", "dog3"]

def load_assets():
    asset_paths = {
        "dog1": "assets/dog1.png",
        "dog2": "assets/dog2.png",
        "dog3": "assets/dog3.png",
        "coin": "assets/bone.png",
        "powerup": "assets/coin.png",
        "magnet": "assets/magnet.png"
    }
    fallback_colors = {
        "dog1": (255, 100, 100), "dog2": (100, 255, 100), "dog3": (100, 100, 255),
        "coin": YELLOW, "powerup": BLUE, "magnet": PURPLE
    }
    for key, path in asset_paths.items():
        try:
            img = pygame.image.load(path).convert_alpha()
            assets[key] = img
        except:
            fallback = pygame.Surface((100, 100), pygame.SRCALPHA)
            pygame.draw.rect(fallback, fallback_colors.get(key, WHITE), (0, 0, 100, 100), border_radius=15)
            assets[key] = fallback

# --- 遊戲物件類別 ---

class Player(pygame.sprite.Sprite):
    def __init__(self, character_key):
        super().__init__()
        self.size = 60
        self.image = pygame.transform.scale(assets[character_key], (self.size, self.size))
        self.rect = self.image.get_rect(midbottom=(WINDOW_WIDTH//2, WINDOW_HEIGHT))
        self.speed = 6
        self.vel_y = 0
        self.jump_power = -18
        self.gravity = 0.8
        self.on_ground = True

    def update(self, player_pos=None, magnet_active=False):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]: self.rect.x += self.speed
        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False

        self.vel_y += self.gravity
        self.rect.y += self.vel_y
        if self.rect.bottom >= WINDOW_HEIGHT:
            self.rect.bottom = WINDOW_HEIGHT
            self.vel_y = 0
            self.on_ground = True
        
        self.rect.clamp_ip(pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))

class FallingItem(pygame.sprite.Sprite):
    def __init__(self, asset_key, speed_range=(3, 5)):
        super().__init__()
        self.asset_key = asset_key
        self.image = pygame.transform.scale(assets[asset_key], (40, 40))
        self.rect = self.image.get_rect()
        self.speed = random.randint(*speed_range)
        self.spawn()

    def spawn(self):
        self.rect.x = random.randint(0, WINDOW_WIDTH - self.rect.width)
        self.rect.y = random.randint(-600, -40)

    def update(self, player_pos=None, magnet_active=False):
        if magnet_active and self.asset_key == "coin" and player_pos:
            dx = player_pos[0] - self.rect.centerx
            dy = player_pos[1] - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist > 0:
                self.rect.x += (dx / dist) * 8
                self.rect.y += (dy / dist) * 8
        else:
            self.rect.y += self.speed

        if self.rect.top > WINDOW_HEIGHT:
            return True 
        return False

# --- 狀態機管理器 ---

class GameStateManager:
    def __init__(self):
        self.state = "MENU" # MENU, PLAYING, SHOP, PAUSED
        self.selected_dog_idx = 0
        self.font_l = pygame.font.Font(None, 60)
        self.font_s = pygame.font.Font(None, 36)
        
        # 跨場景持久數據
        self.total_coins = 0 # 玩家總錢包
        self.has_magnet = False # 已購買磁鐵(待使用)
        
        self.reset_game_data()

    def reset_game_data(self):
        self.current_score = 0
        self.session_coins = 0 # 追蹤本局賺到的錢
        self.power_up_active = False
        self.power_up_start_time = 0
        self.magnet_active = False
        self.magnet_start_time = 0
        self.pause_start_time = 0
        self.all_sprites = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.power_ups = pygame.sprite.Group()
        self.player = None

    def start_game(self):
        self.reset_game_data()
        self.player = Player(player_options[self.selected_dog_idx])
        self.all_sprites.add(self.player)
        
        p_up = FallingItem("powerup", (4, 4))
        self.all_sprites.add(p_up)
        self.power_ups.add(p_up)
        
        if self.has_magnet:
            self.magnet_active = True
            self.magnet_start_time = pygame.time.get_ticks()
            self.has_magnet = False 

        self.state = "PLAYING"

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if self.state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.selected_dog_idx = (self.selected_dog_idx - 1) % len(player_options)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_dog_idx = (self.selected_dog_idx + 1) % len(player_options)
                    elif event.key == pygame.K_SPACE:
                        self.start_game()
                    elif event.key == pygame.K_s:
                        self.state = "SHOP"
            
            elif self.state == "SHOP":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
                        self.state = "MENU"
                    elif event.key == pygame.K_1:
                        if self.total_coins >= MAGNET_PRICE and not self.has_magnet:
                            self.total_coins -= MAGNET_PRICE
                            self.has_magnet = True

            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p: # 暫停鍵
                        self.pause_start_time = pygame.time.get_ticks()
                        self.state = "PAUSED"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "MENU"

            elif self.state == "PAUSED":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p or event.key == pygame.K_SPACE:
                        pause_duration = pygame.time.get_ticks() - self.pause_start_time
                        if self.power_up_active: self.power_up_start_time += pause_duration
                        if self.magnet_active: self.magnet_start_time += pause_duration
                        self.state = "PLAYING"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "MENU"

    def update(self):
        if self.state == "PLAYING":
            current_time = pygame.time.get_ticks()
            player_center = self.player.rect.center
            
            self.all_sprites.update(player_pos=player_center, magnet_active=self.magnet_active)

            max_coins = BOOSTED_COINS if self.power_up_active else BASE_COINS
            while len(self.coins) < max_coins:
                c = FallingItem("coin")
                self.coins.add(c)
                self.all_sprites.add(c)

            if self.power_up_active:
                if current_time - self.power_up_start_time > POWER_UP_DURATION:
                    self.power_up_active = False
                    for i, c in enumerate(self.coins):
                        if i >= BASE_COINS: c.kill()
            
            if self.magnet_active:
                if current_time - self.magnet_start_time > MAGNET_DURATION:
                    self.magnet_active = False

            if pygame.sprite.spritecollide(self.player, self.power_ups, False):
                for p in self.power_ups:
                    if self.player.rect.colliderect(p.rect):
                        self.power_up_active = True
                        self.power_up_start_time = current_time
                        p.spawn()

            hits = pygame.sprite.spritecollide(self.player, self.coins, False)
            for hit in hits:
                self.current_score += 10
                self.session_coins += 1 # 增加本局計數
                self.total_coins += 1   # 同步累積至錢包
                hit.spawn()

            for c in self.coins:
                if c.rect.top > WINDOW_HEIGHT:
                    if not self.power_up_active: self.current_score -= 5
                    c.spawn()
            for p in self.power_ups:
                if p.rect.top > WINDOW_HEIGHT: p.spawn()

    def draw(self, surface):
        surface.fill(BLACK)
        
        if self.state == "MENU":
            title = self.font_l.render("Select Your Character", True, WHITE)
            surface.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, 80))
            
            for i, key in enumerate(player_options):
                x = (WINDOW_WIDTH // 4) * (i + 1) - 50
                y = WINDOW_HEIGHT // 2 - 50
                color = YELLOW if i == self.selected_dog_idx else WHITE
                if i == self.selected_dog_idx:
                    pygame.draw.rect(surface, YELLOW, (x-10, y-10, 120, 120), 5)
                
                img = pygame.transform.scale(assets[key], (100, 100))
                surface.blit(img, (x, y))
                name = self.font_s.render(f"Dog {i+1}", True, color)
                surface.blit(name, (x + 50 - name.get_width()//2, y + 120))
            
            hint = self.font_s.render("LEFT/RIGHT to Select, SPACE to Start, S for SHOP", True, GRAY)
            surface.blit(hint, (WINDOW_WIDTH//2 - hint.get_width()//2, WINDOW_HEIGHT - 80))
            
            wallet = self.font_s.render(f"Your Wallet: {self.total_coins} Coins", True, YELLOW)
            surface.blit(wallet, (20, 20))

        elif self.state == "SHOP":
            title = self.font_l.render("Space Shop", True, YELLOW)
            surface.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, 50))
            
            wallet = self.font_s.render(f"Your Wallet: {self.total_coins} Coins", True, WHITE)
            surface.blit(wallet, (WINDOW_WIDTH//2 - wallet.get_width()//2, 110))

            pygame.draw.rect(surface, GRAY, (100, 180, 600, 120), border_radius=10)
            
            mag_img = pygame.transform.scale(assets["magnet"], (80, 80))
            surface.blit(mag_img, (120, 200))
            
            item_name = self.font_s.render("1. Golden Magnet", True, WHITE)
            surface.blit(item_name, (220, 200))
            item_desc = self.font_s.render("Auto-collect bones for 20s in next game", True, GRAY)
            surface.blit(item_desc, (220, 235))
            
            price_color = GREEN if self.total_coins >= MAGNET_PRICE else RED
            status_text = "BOUGHT" if self.has_magnet else f"Price: {MAGNET_PRICE}"
            price_txt = self.font_s.render(status_text, True, price_color)
            surface.blit(price_txt, (550, 220))

            hint = self.font_s.render("Press 1 to Buy, ESC to Menu", True, WHITE)
            surface.blit(hint, (WINDOW_WIDTH//2 - hint.get_width()//2, WINDOW_HEIGHT - 100))

        elif self.state in ["PLAYING", "PAUSED"]:
            self.all_sprites.draw(surface)
            
            # 左上角顯示分數與本局賺取的錢
            score_txt = self.font_s.render(f"Score: {self.current_score}", True, WHITE)
            coin_txt = self.font_s.render(f"Current Coins: {self.session_coins}", True, YELLOW)
            surface.blit(score_txt, (20, 20))
            surface.blit(coin_txt, (20, 55))
            
            # 計時顯示
            y_offset = 20
            current_time = pygame.time.get_ticks() if self.state == "PLAYING" else self.pause_start_time
            
            if self.power_up_active:
                rem = max(0, (POWER_UP_DURATION - (current_time - self.power_up_start_time)) // 1000)
                fever_txt = self.font_s.render(f"FEVER MODE! {rem}s", True, YELLOW)
                surface.blit(fever_txt, (WINDOW_WIDTH - fever_txt.get_width() - 20, y_offset))
                y_offset += 40
            
            if self.magnet_active:
                rem = max(0, (MAGNET_DURATION - (current_time - self.magnet_start_time)) // 1000)
                mag_txt = self.font_s.render(f"MAGNET ACTIVE! {rem}s", True, PURPLE)
                surface.blit(mag_txt, (WINDOW_WIDTH - mag_txt.get_width() - 20, y_offset))

            if self.state == "PAUSED":
                overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                surface.blit(overlay, (0, 0))
                
                pause_txt = self.font_l.render("PAUSED", True, WHITE)
                surface.blit(pause_txt, (WINDOW_WIDTH//2 - pause_txt.get_width()//2, WINDOW_HEIGHT//2 - 50))
                
                resume_hint = self.font_s.render("Press P to Resume, ESC to Quit", True, GRAY)
                surface.blit(resume_hint, (WINDOW_WIDTH//2 - resume_hint.get_width()//2, WINDOW_HEIGHT//2 + 20))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    
    load_assets()
    manager = GameStateManager()

    while True:
        events = pygame.event.get()
        manager.handle_events(events)
        manager.update()
        manager.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()