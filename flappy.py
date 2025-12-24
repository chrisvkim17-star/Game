import arcade as ad
import random as rd

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "flappy pypcik"
BIRD_SPEED = 5
PIPE_SPEED = 4


SCORE = 0


class Animate(ad.Sprite):
    def __init__(self, filename, scale=1.0):
        super().__init__(filename, scale)
        self.i = 0
        self.time = 0.0

    def update_animation(self, dt):
        self.time += dt
        if self.time >= 0.1:
            self.time = 0
            self.i = (self.i + 1) % len(self.textures)
            self.set_texture(self.i)


class Bird(Animate):
    def __init__(self, color):
        valid_colors = ["blue", "yellow", "red"]
        if color not in valid_colors:
             raise ValueError(f"Color must be one of {valid_colors}")
        
        super().__init__(f"bird/{color}bird-downflap.png", 1)
        self.append_texture(ad.load_texture(f"bird/{color}bird-midflap.png"))
        self.append_texture(ad.load_texture(f"bird/{color}bird-upflap.png"))
        self.center_x = 50
        self.center_y = SCREEN_HEIGHT // 2
        self.change_y = 0
        self.angle = 0
        self.hit_sound = ad.load_sound("audio/hit.wav")
        self.wing_sound = ad.load_sound("audio/wing.wav")

    def update(self):
        self.center_y += self.change_y
        self.change_y -= 0.4
        self.center_y = max(0, min(self.center_y, SCREEN_HEIGHT))
        self.angle = max(-45, self.angle - 2)

    def flap(self):
        self.change_y = BIRD_SPEED
        self.angle = 30
        ad.play_sound(self.wing_sound, 0.2)


class Pipe(ad.Sprite):
    def __init__(self, is_up):
        super().__init__("pipe.png", 0.2, flipped_vertically=is_up)
        self.is_up = is_up
        self.scored = False

    def update(self):
        self.center_x -= self.change_x
        if self.right < 0:
            self.left = SCREEN_WIDTH
            self.scored = False
            if self.is_up:
                self.center_y = rd.randint(SCREEN_HEIGHT - SCREEN_HEIGHT // 8, SCREEN_HEIGHT)
            else:
                self.center_y = rd.randint(0, SCREEN_HEIGHT // 8)

class Mygame(ad.Window):
    def __init__(self, w, h, t):
        super().__init__(w, h, t)
        self.bg = ad.load_texture("bg.png")
        self.birds = [Bird("red"), Bird("yellow"), Bird("blue")]
        self.pipelist = ad.SpriteList()
        self.grass = ad.load_texture("grass.png")
        self.game = True
        self.endgame = ad.load_texture("gameover.png")
        self.score = 0

    def setup(self):
        self.pipelist.clear()
        
        # Reset birds
        for bird in self.birds:
             bird.center_y = SCREEN_HEIGHT // 2
             bird.change_y = 0
             bird.angle = 0

        self.score = 0
        self.game = True

        for i in range(6):
            x = 150 * i + SCREEN_WIDTH
            p1 = Pipe(False)
            p1.center_y = rd.randint(0, SCREEN_HEIGHT // 8)
            p1.center_x = x
            p1.change_x = PIPE_SPEED
            self.pipelist.append(p1)
            p2 = Pipe(True)
            p2.center_y = rd.randint(SCREEN_HEIGHT - SCREEN_HEIGHT // 8, SCREEN_HEIGHT)
            p2.center_x = x
            p2.change_x = PIPE_SPEED
            self.pipelist.append(p2)

    def on_draw(self):
        self.clear((255, 255, 255))
        ad.draw_texture_rectangle(SCREEN_WIDTH/2, SCREEN_HEIGHT/2, SCREEN_WIDTH, SCREEN_HEIGHT, self.bg)
        self.pipelist.draw()
        for bird in self.birds:
            bird.draw()
        ad.draw_texture_rectangle(SCREEN_WIDTH/2, 30, SCREEN_WIDTH, 60, self.grass)
        ad.draw_text(f"Score: {self.score}", 10, SCREEN_HEIGHT - 30, ad.color.BLACK, 20)
        if not self.game:
            ad.draw_texture_rectangle(SCREEN_WIDTH/2, SCREEN_HEIGHT/2,
                                      self.endgame.width, self.endgame.height, self.endgame)
            
    def update(self, dt):
        if not self.game:
            return
        
        for bird in self.birds:
            bird.update_animation(dt)
            bird.update()
        
        self.pipelist.update()
        
        # Check collision for all birds
        for bird in self.birds:
            if ad.check_for_collision_with_list(bird, self.pipelist):
                self.game = False
                ad.play_sound(bird.hit_sound, 0.2)
                for p in self.pipelist:
                    p.stop()
                break # Game over on first collision

        # Score update
        for p in self.pipelist:
            if not p.is_up and not p.scored:
                # Assuming all birds are at same X, checking first bird
                if self.birds[0].center_x > p.center_x:
                    self.score += 1
                    p.scored = True

    def on_key_press(self, key, modifiers):
        if not self.game:
            if key == ad.key.C:
                self.setup()
            return
        
        if key == ad.key.R:
            self.birds[0].flap() # Red
        if key == ad.key.Y:
            self.birds[1].flap() # Yellow
        if key == ad.key.B:
            self.birds[2].flap() # Blue

window = Mygame(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
window.setup()
ad.run()
