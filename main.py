
import pygame
from os import listdir
from os.path import isfile,join

pygame.init()

pygame.display.set_caption("Catch the player")

WIDTH, HEIGHT = 1000,800
FPS = 144 
PLAYER_SPEED = 5

window = pygame.display.set_mode((WIDTH,HEIGHT))

def flip(sprites):
    return [pygame.transform.flip(sprite,True , False) for sprite in sprites]

def load_sprite_frames(dir1, dir2, width , height, direction = False):
    path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path,f))]
    allSprites = {}
    
    for image in images:
        sprite_sheet = pygame.image.load(join(path,image)).convert_alpha()
        sprites = []
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0,0), rect)
            sprites.append(pygame.transform.scale2x(surface))
            
        if direction:
            allSprites[image.replace(".png", "") + "_right"] = sprites
            allSprites[image.replace(".png", "") + "_left"] = flip(sprites)
        else:
            allSprites[image.replace(".png", "")]  = sprites
            
    return allSprites

def get_block(size):
    path = join("assets", "Terrain", "Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size,size), pygame.SRCALPHA,32)
    rect = pygame.Rect(96,128,size,size)  
    surface.blit(image, (0,0), rect)
    return pygame.transform.scale2x(surface)
    
    

class Player(pygame.sprite.Sprite):
    COLOR = (255,0,0)
    GRAVITY = 1
    
    ANIMATION_FRAME = 5
    
    def __init__(self, x,y,width,height, level, character_name):
        super().__init__()
        self.SPRITES = load_sprite_frames("MainCharacters", character_name, 32, 32, True) 
        self.rect = pygame.Rect(x,y,width,height)
        self.x_speed = 0
        self.y_speed = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.gravity_fall = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        self.level_image = self.load_level_image(level)
        self.level_rect = self.level_image.get_rect()
        
    def load_level_image(self, level_num):
        file_name = f"{level_num:02d}.png" 
        path = join("assets", "Menu", "Levels", file_name) 
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(image, (int(image.get_width() * 1.5), int(image.get_height() * 1.5)))
        
        
    def update_level(self,newLevel):
        if 1<= newLevel <= 50:
            self.level = newLevel
            self.level_image = self.load_level_image(self.level)
            self.level_rect =self.level_image.get_rect()
            
    def jump(self):
        self.y_speed = -self.GRAVITY * 8
        self.animation_count = 0
        self.jump_count += 1
        if self.jump_count == 1:
            self.gravity_fall = 0
        
    def move(self,dx,dy):
        self.rect.x += dx
        self.rect.y += dy
        
    def make_hit(self):
        self.hit = True
        self.hit_count = 0
        
    def move_left(self,speed):
        self.x_speed = -speed

        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0
    def move_right(self,speed):
        self.x_speed = speed
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0
            
        
    def loop(self,fps):
        self.y_speed += min(1,(self.gravity_fall/fps)* self.GRAVITY)
        self.move(self.x_speed, self.y_speed)
        
        if self.hit:
            self.hit_count += 1
        if self.hit_count > fps*2:
            self.hit = False
            self.hit_count = 0
                
        self.gravity_fall += 1
        self.upd_sprite()
        
    def landed(self):
        self.gravity_fall = 0
        self.y_speed = 0
        self.jump_count = 0
        
    def hit_head(self):
        self.count = 0
        self.y_speed *= -1
        
    def upd_sprite(self):
        sprite_sheet = "idle"
        if self.hit :
            sprite_sheet = "hit"
        if self.y_speed < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
            
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        elif self.y_speed > self.GRAVITY * 2:
            sprite_sheet = "fall"
        elif self.x_speed != 0:
            sprite_sheet = "run"
        
        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count // self.ANIMATION_FRAME) % len(sprites)
        self.sprite = sprites[sprite_index]
        self.animation_count += 1
        self.upd()
        
    def upd(self):
        self.rect =  self.sprite.get_rect(topleft = (self.rect.x , self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)
    
    
    def Draw(self,win, offset_x):
        
        win.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))
        self.level_rect.midbottom = (self.rect.centerx - offset_x, self.rect.top - 10)
        win.blit(self.level_image, self.level_rect)
        


class Object(pygame.sprite.Sprite):
    def __init__ (self,x , y ,width, height, name = None):
        super().__init__ ()
        self.rect = pygame.Rect(x,y,width,height)
        self.image = pygame.Surface((width,height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name
        
    def Draw (self,win, offset_x) :
        win.blit(self.image, (self.rect.x - offset_x, self.rect.y))
        
class Block(Object):
    def __init__(self, x,y,size):
        super().__init__(x,y,size,size)
        block = get_block(size)
        self.image.blit(block,(0,0))
        self.mask = pygame.mask.from_surface(self.image)
        
class Fire(Object):
    ANIMATION_DELAY = 3 
    
    def __init__(self, x, y, width, height):
        super().__init__( x, y, width, height, "fire")
        self.fire = load_sprite_frames("Traps", "Fire", width, height)
        self.image = self.fire["off"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "off"
    
    def on(self):
        self.animation_name = "on"
        
    
    def off(self):
        self.animation_name = "off"
        
    
    def loop(self):
        sprites = self.fire[self.animation_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        self.rect =  self.image.get_rect(topleft = (self.rect.x , self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)
        
        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0
                    
def get_background(name):
    image = pygame.image.load(join("assets", "Background", name))
    _,_,width,height = image.get_rect()
    tiles = []
    for i in range (WIDTH//width + 1):
        for j in range (HEIGHT// height + 1):
            pos = (i * width, j * height)
            tiles.append(pos)
    return tiles,image

def Draw(window,background, bg_image,player,playerSecond, objects, offset_x):
    for tile in background:
        window.blit(bg_image,tile)
    
    for obj in objects:
        obj.Draw(window, offset_x)
    
    player.Draw(window, offset_x)
    playerSecond.Draw(window,offset_x)
    
    pygame.display.update()
    
    
def vertical_collision(player,objects,dy):
    collided_objects = []
    for obj in objects:
        if pygame.sprite.collide_mask(player,obj):
            if dy > 0 :
                player.rect.bottom = obj.rect.top
                player.landed()
            elif dy < 0 :
                player.rect.top = obj.rect.bottom
                player.hit_head()
                
            collided_objects.append(obj)
        
    return collided_objects

def collide(player,objects,dx):
    player.move(dx,0)
    player.upd()
    collided_object = None
    for obj in objects:
        if pygame.sprite.collide_mask(player,obj):
            collided_object = obj
            break
        
    player.move(-dx,0)
    player.upd()
    return collided_object

def keyMove(player1,player2, objects):
    key = pygame.key.get_pressed()
    
    player1.x_speed = 0 
    collide_left1 = collide(player1,objects, -PLAYER_SPEED)
    collide_right1= collide(player1,objects, PLAYER_SPEED)
    
    if key[pygame.K_LEFT] and not collide_left1:
        player1.move_left(PLAYER_SPEED)
    if key[pygame.K_RIGHT] and not collide_right1:
        player1.move_right(PLAYER_SPEED)
        
    vertical_collide1 = vertical_collision(player1, objects, player1.y_speed)
    to_check = [collide_left1, collide_right1, *vertical_collide1]
    for obj in to_check:
        if obj and obj.name == "fire" : 
            player1.make_hit()
            
    player2.x_speed = 0 
    collide_left2 = collide(player2,objects, -PLAYER_SPEED)
    collide_right2= collide(player2,objects, PLAYER_SPEED)
    
    if key[pygame.K_a] and not collide_left2:
        player2.move_left(PLAYER_SPEED)
    if key[pygame.K_d] and not collide_right2:
        player2.move_right(PLAYER_SPEED)
        
    vertical_collide2 = vertical_collision(player2, objects, player2.y_speed)
    to_check = [collide_left2, collide_right2, *vertical_collide2]
    for obj in to_check:
        if obj and obj.name == "fire" : 
            player2.make_hit()
            
def draw_bitmap_text(window, text, x,y, scale=6):
    path = join("assets", "Menu", "Text", "Text (white) (8x10).png")
    sheet = pygame.image.load(path).convert_alpha()
    
    char_width = 8
    char_height = 10
    font_order = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-!?"
    
    columns = sheet.get_width()// char_width
    text = text.upper()
    
    for i, char in enumerate(text):
        if char == ' ':
            continue
        
        ascii_val = ord(char)
        index = ascii_val - 32
        
        if char in font_order:
            index = font_order.find(char)
            
            
            char_x = (index % columns) * char_width
            char_y = (index // columns) * char_height
            
            char_img = pygame.Surface((char_width, char_height), pygame.SRCALPHA)
            char_img.blit(sheet, (0, 0), (char_x, char_y, char_width, char_height))
            char_img = pygame.transform.scale(char_img, (char_width * scale, char_height * scale))
            window.blit(char_img, (x + (i * char_width * scale), y))

def main(window):
    clock = pygame.time.Clock()
    background,bg_image = get_background("Blue.png")
    running = True
    currentLevel = 1
    player = Player(70,70,50,50,currentLevel, "VirtualGuy")
    playerSecond = Player(300,300,50,50,currentLevel, "NinjaFrog")
    block_size = 96
    fire = Fire(100,HEIGHT-block_size - 64,16,32)
    fire.on()
    ground = [Block(i*block_size, HEIGHT-block_size,block_size) for i in range (-WIDTH // block_size, (WIDTH * 2) // block_size)]
    offset_x = 0
    objects = [*ground,Block(0, HEIGHT - block_size * 2, block_size), Block(block_size *3, HEIGHT - block_size * 4, block_size),fire]
    scroll_area_width = 200
    game_over = False
    
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                if event.key == pygame.K_x and playerSecond.jump_count < 2:
                    playerSecond.jump()
                    
                if event.key == pygame.K_k:
                    currentLevel += 1
                    if currentLevel > 50:
                        currentLevel = 50
                    player.update_level(currentLevel)
                    playerSecond.update_level(currentLevel)
                    
                if event.key == pygame.K_l:
                    currentLevel -= 1
                    if currentLevel < 1:
                        currentLevel = 1
                    player.update_level(currentLevel)
                    playerSecond.update_level(currentLevel)
                    
        if not game_over : 
            player.loop(FPS)
            playerSecond.loop(FPS)
            fire.loop()
            keyMove(player,playerSecond, objects) 
            
        
        
        if pygame.sprite.collide_mask(player,playerSecond):
            game_over = True
        
        Draw(window,background,bg_image,player,playerSecond,objects, offset_x)
        
        if game_over : 
            draw_bitmap_text(window, "GAME OVER", 180, 250, 8)
            pygame.display.update()
        
        if (player.rect.right - offset_x >= WIDTH - scroll_area_width and player.x_speed > 0) or (
            player.rect.left - offset_x <= scroll_area_width and player.x_speed < 0):
            offset_x += player.x_speed
        
    pygame.quit ()
    quit()


if __name__ == '__main__':
    main(window)
    

