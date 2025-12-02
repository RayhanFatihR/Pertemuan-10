import tkinter as tk
import random
import os

# --- High Score Global ---
# File untuk menyimpan High Score
HIGH_SCORE_FILE = 'breakout_highscore.txt'
HIGH_SCORE = 0

def load_high_score():
    """Memuat high score dari file."""
    global HIGH_SCORE
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, 'r') as f:
            try:
                HIGH_SCORE = int(f.read())
            except ValueError:
                HIGH_SCORE = 0
    
def save_high_score(score):
    """Menyimpan high score ke file jika score baru lebih tinggi."""
    global HIGH_SCORE
    if score > HIGH_SCORE:
        HIGH_SCORE = score
        with open(HIGH_SCORE_FILE, 'w') as f:
            f.write(str(HIGH_SCORE))
            
# Muat skor saat startup
load_high_score()

# --- Kelas Dasar ---

class GameObject(object):
    """Kelas dasar untuk semua objek dalam game."""
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item
    
    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)

class PowerUp(GameObject):
    """Power-Up yang jatuh setelah bata dihancurkan."""
    def __init__(self, canvas, x, y, type):
        self.type = type
        
        # Power-Up berwarna KUNING TERANG
        color = '#FFD700' 
        
        # Gambar Power-Up sebagai LINGKARAN kecil yang bersinar
        item = canvas.create_oval(x - 8, y - 8, x + 8, y + 8,
                                    fill=color, tags='powerup', outline='#FFA500', width=2)
        super(PowerUp, self).__init__(canvas, item)

    def update(self):
        """Power-Up jatuh ke bawah."""
        self.move(0, 3)

class Ball(GameObject):
    """Objek bola yang memantul."""
    def __init__(self, canvas, x, y):
        self.radius = 8
        self.direction = [1, -1]
        self.base_speed = 5
        self.speed = self.base_speed 
        # Bola berwarna MERAH MENYALA dengan outline
        item = canvas.create_oval(x - self.radius, y - self.radius,
                                    x + self.radius, y + self.radius,
                                    fill='#FF4500', outline='#FFFFFF', width=1)
        super(Ball, self).__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        if coords[1] <= 0:
            self.direction[1] *= -1
            
        x = self.direction[0] * self.speed
        y = self.direction[1] * self.speed
        self.move(x, y)

    def collide(self, game_objects):
        """Logika tabrakan bola."""
        
        if len(game_objects) > 1:
            self.direction[1] *= -1
        
        elif len(game_objects) == 1:
            game_object = game_objects[0]
            coords = game_object.get_position()
            ball_x = (self.get_position()[0] + self.get_position()[2]) * 0.5
            
            if isinstance(game_object, Paddle):
                # Perhitungan pantulan yang lebih baik dari paddle
                paddle_center = (coords[0] + coords[2]) * 0.5
                relative_hit = (ball_x - paddle_center) / (self.canvas.game_instance.paddle.width / 2)
                
                self.direction[0] = relative_hit * 1.5 
                self.direction[1] = -abs(self.direction[1])
                return 
            else:
                 self.direction[1] *= -1 
                  
        for game_object in game_objects:
            if isinstance(game_object, Brick):
                game_object.hit(self.canvas.game_instance)

    def increase_speed(self, amount=0.3):
        """Meningkatkan kecepatan bola."""
        if self.speed is not None:
             self.speed += amount

class Paddle(GameObject):
    """Objek paddle pemain."""
    def __init__(self, canvas, x, y):
        self.width = 80
        self.height = 10
        self.ball = None
        # Paddle UNGU DENGAN OUTLINE TEBAL
        item = canvas.create_rectangle(x - self.width / 2,
                                         y - self.height / 2,
                                         x + self.width / 2,
                                         y + self.height / 2,
                                         fill='#673AB7', outline='#B39DDB', tags='paddle', width=3)
        super(Paddle, self).__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            super(Paddle, self).move(offset, 0)
            if self.ball is not None:
                self.ball.move(offset, 0)

class Brick(GameObject):
    """Objek bata yang dapat dihancurkan."""
    # Warna yang lebih kontras untuk tingkat ketahanan
    COLORS = {1: '#4CAF50', 2: '#FFC107', 3: '#F44336'} # Hijau, Kuning, Merah (Paling Kuat)

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 20
        self.hits = hits
        color = Brick.COLORS[hits]
        # Bata dengan outline tebal dan warna kontras
        item = canvas.create_rectangle(x - self.width / 2,
                                         y - self.height / 2,
                                         x + self.width / 2,
                                         y + self.height / 2,
                                         fill=color, tags='brick', outline='#FFFFFF', width=2) 
        super(Brick, self).__init__(canvas, item)

    def hit(self, game_instance):
        """Dipanggil saat bata terkena bola."""
        self.hits -= 1
        
        if self.hits == 0:
            coords = self.get_position()
            x_center = (coords[0] + coords[2]) / 2
            y_center = (coords[1] + coords[3]) / 2
            
            # Efek 'Explosion' lebih jelas
            explosion = self.canvas.create_oval(x_center-10, y_center-10, x_center+10, y_center+10, fill='#FFFF00', outline='#FFA500')
            self.canvas.after(150, lambda: self.canvas.delete(explosion))
            
            self.delete()
            game_instance.score += 10
            game_instance.update_hud()
            game_instance.ball.increase_speed(0.3) 
            game_instance.add_powerup(x_center, y_center)
        else:
            # Ganti warna bata yang tersisa
            self.canvas.itemconfig(self.item, fill=Brick.COLORS[self.hits])
        
class Game(tk.Frame):
    """Kelas utama game."""
    def __init__(self, master):
        super(Game, self).__init__(master)
        self.lives = 3
        self.score = 0
        self.width = 610
        self.height = 400
        self.original_paddle_width = 80
        self.running = False # State game
        
        # Latar Belakang GELAP
        self.canvas = tk.Canvas(self, bg='#212121',
                                  width=self.width,
                                  height=self.height)
        self.canvas.pack()
        self.pack()
        
        self.canvas.game_instance = self 

        self.items = {}
        self.powerups = {}
        self.ball = None
        
        self.paddle = Paddle(self.canvas, self.width/2, 360) # Posisikan paddle lebih ke bawah
        self.items[self.paddle.item] = self.paddle
        
        # Pastikan bata dibuat saat inisialisasi awal
        self.create_bricks() 
        
        self.hud = None
        self.setup_game()
        
        self.canvas.focus_set()
        self.canvas.bind('<Left>', lambda _: self.paddle.move(-15)) # Gerakan lebih cepat
        self.canvas.bind('<Right>', lambda _: self.paddle.move(15))

    def create_bricks(self):
        """Membuat susunan bata awal."""
        # Hapus semua bata lama jika ada
        brick_items = self.canvas.find_withtag('brick')
        for item_id in brick_items:
            # Hapus dari self.items sebelum menghapus dari canvas
            if item_id in self.items: 
                 del self.items[item_id]
            self.canvas.delete(item_id)
            
        for x in range(5, self.width - 5, 75):
            x_center = x + 37.5 
            # Mengatur baris bata lebih tinggi
            self.add_brick(x_center, 50, 3) 
            self.add_brick(x_center, 75, 2)
            self.add_brick(x_center, 100, 1)

    def setup_game(self):
        """Mengatur ulang game untuk level baru atau nyawa baru."""
        self.canvas.delete('text') # Hapus semua teks seperti 'start' atau 'game over'
        
        if self.lives <= 0:
            # Dipanggil saat Game Over, tidak perlu setup lagi
            return 
            
        self.add_ball()
        self.update_hud()
        
        # Tambahkan kembali tombol space jika game belum berjalan
        if not self.running:
             self.text = self.draw_text(self.width/2, self.height/2,
                                            'Press Space to start', tags='text', fill='#B39DDB')
             self.canvas.bind('<space>', lambda _: self.start_game())

    def add_ball(self):
        if self.ball is not None:
            self.ball.delete()
            if self.ball.item in self.items:
                del self.items[self.ball.item]
        
        paddle_coords = self.paddle.get_position()
        x = (paddle_coords[0] + paddle_coords[2]) * 0.5
        # Posisi bola di atas paddle
        self.ball = Ball(self.canvas, x, 344) 
        self.items[self.ball.item] = self.ball
        
        # Set ball ke paddle hanya jika game belum dimulai (untuk menempelkannya)
        if not self.running:
             self.paddle.set_ball(self.ball)

    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick

    def add_powerup(self, x, y):
        """Menjatuhkan Power-Up dengan peluang 30%."""
        if random.random() < 0.3: 
            p_up = PowerUp(self.canvas, x, y, 'lengthen')
            self.items[p_up.item] = p_up
            self.powerups[p_up.item] = p_up

    def activate_powerup(self, p_up):
        p_up.delete()
        if p_up.item in self.items:
             del self.items[p_up.item]
        if p_up.item in self.powerups:
             del self.powerups[p_up.item]

        if p_up.type == 'lengthen':
            old_item = self.paddle.item
            self.paddle.width = 120 
            
            coords = self.canvas.coords(old_item)
            x_center = (coords[0] + coords[2]) / 2
            y_center = (coords[1] + coords[3]) / 2
            
            new_item = self.canvas.create_rectangle(x_center - self.paddle.width / 2,
                                                     y_center - self.paddle.height / 2,
                                                     x_center + self.paddle.width / 2,
                                                     y_center + self.paddle.height / 2,
                                                     fill='#673AB7', outline='#B39DDB', tags='paddle', width=3)
            
            self.canvas.delete(old_item)
            # Perbarui item paddle di dict items
            if old_item in self.items:
                del self.items[old_item] 
            self.paddle.item = new_item
            self.items[new_item] = self.paddle
                
            self.after(5000, self.reset_paddle_size)

    def reset_paddle_size(self):
        """Mengembalikan ukuran paddle ke default."""
        if self.paddle.width == self.original_paddle_width:
            return
            
        old_item = self.paddle.item
        self.paddle.width = self.original_paddle_width
        
        coords = self.canvas.coords(old_item)
        x_center = (coords[0] + coords[2]) / 2
        y_center = (coords[1] + coords[3]) / 2
        
        new_item = self.canvas.create_rectangle(x_center - self.paddle.width / 2,
                                                 y_center - self.paddle.height / 2,
                                                 x_center + self.paddle.width / 2,
                                                 y_center + self.paddle.height / 2,
                                                 fill='#673AB7', outline='#B39DDB', tags='paddle', width=3)
        
        self.canvas.delete(old_item)
        # Perbarui item paddle di dict items
        if old_item in self.items:
            del self.items[old_item]
        self.paddle.item = new_item
        self.items[new_item] = self.paddle


    def draw_text(self, x, y, text, size='40', tags=None, fill='white'):
        # Font modern dan besar
        font = ('Helvetica', size, 'bold')
        return self.canvas.create_text(x, y, text=text,
                                         font=font, fill=fill, tags='text' if tags is None else tags)

    def update_hud(self):
        """Memperbarui teks Score, Lives, dan High Score."""
        global HIGH_SCORE
        
        lives_text = f'LIVES: {self.lives}'
        score_text = f'SCORE: {self.score}'
        high_score_text = f'HIGH SCORE: {HIGH_SCORE}'
        text = f'{lives_text} | {score_text} | {high_score_text}'
        
        if self.hud is None:
            # Posisi HUD di kiri atas, warna Putih
            self.hud = self.draw_text(self.width/2, 20, text, 15, fill='white', tags='hud')
        else:
            self.canvas.itemconfig(self.hud, text=text)

    def start_game(self):
        self.canvas.unbind('<space>')
        self.canvas.delete('text')
        self.paddle.ball = None
        self.running = True
        self.game_loop()

    def restart_game(self):
        """Merestart game dari awal."""
        # Hapus tombol/teks Game Over
        self.canvas.delete('game_over_message')
        self.canvas.delete('retry_button')
        self.canvas.delete('retry_text')
        
        self.running = False
        self.lives = 3
        self.score = 0
        self.reset_paddle_size() # Pastikan paddle kembali normal
        # PENTING: Panggil create_bricks di sini agar bata terbuat kembali
        self.create_bricks() 
        self.setup_game()


    def game_over(self):
        """Tampilkan Game Over dan tombol Retry."""
        global HIGH_SCORE
        self.running = False
        save_high_score(self.score)
        self.update_hud()
        
        self.draw_text(self.width/2, self.height/2 - 40, 'GAME OVER! 💔', size='50', tags='game_over_message')
        self.draw_text(self.width/2, self.height/2 + 20, f'Final Score: {self.score}', size='20', tags='game_over_message')

        # Tambahkan Tombol Retry
        retry_button_item = self.canvas.create_rectangle(self.width/2 - 60, self.height/2 + 70,
                                                        self.width/2 + 60, self.height/2 + 110,
                                                        fill='#4CAF50', outline='#FFFFFF', tags='retry_button')
        self.draw_text(self.width/2, self.height/2 + 90, 'RETRY', size='15', tags='retry_text')
        
        # Ikat klik pada tombol retry
        self.canvas.tag_bind('retry_button', '<Button-1>', lambda e: self.restart_game())
        self.canvas.tag_bind('retry_text', '<Button-1>', lambda e: self.restart_game())


    def game_loop(self):
        if not self.running:
            return

        self.check_collisions()
        
        for item_id, p_up in list(self.powerups.items()):
            p_up.update()
            if p_up.get_position()[3] >= self.height:
                p_up.delete()
                if item_id in self.items:
                     del self.items[item_id]
                if item_id in self.powerups:
                     del self.powerups[item_id]

        # Cek jumlah bata yang tersisa
        num_bricks = len(self.canvas.find_withtag('brick'))
        
        if num_bricks == 0: 
            # Menang
            self.ball.speed = None
            self.running = False
            save_high_score(self.score)
            self.update_hud() 
            self.draw_text(self.width/2, self.height/2, 'YOU WIN! 🎉', size='50', tags='game_over_message')
            return
            
        # Logika bola jatuh dan nyawa berkurang
        elif self.ball.get_position()[3] >= self.height: 
            self.lives -= 1
            self.update_hud()
            self.ball.speed = None
            self.running = False # Hentikan loop sementara
            
            # Hapus semua power-up yang jatuh
            for item_id in list(self.powerups.keys()):
                self.items[item_id].delete()
                if item_id in self.items:
                    del self.items[item_id]
                if item_id in self.powerups:
                    del self.powerups[item_id]

            if self.lives <= 0:
                # Ketika nyawa habis, Game Over (dengan tombol Retry)
                self.after(1000, self.game_over)
            else:
                # Jika masih ada nyawa, beri kesempatan baru
                self.after(1000, self.setup_game)
            return
            
        else:
            self.ball.update()
            self.after(30, self.game_loop) # Loop lebih cepat (30ms)

    def check_collisions(self):
        # 1. Cek tabrakan Bola dengan objek
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)
        objects = [self.items[x] for x in items if x in self.items and not isinstance(self.items[x], PowerUp) and self.items[x] != self.ball]
        
        if objects and self.ball.speed is not None:
             self.ball.collide(objects)

        # 2. Cek tabrakan Power-Up dengan Paddle
        paddle_coords = self.paddle.get_position()
        powerup_items = self.canvas.find_overlapping(*paddle_coords) 
        
        for item_id in powerup_items:
            if item_id in self.powerups:
                # Cek apakah item tersebut BUKAN paddle dan memang PowerUp
                if self.powerups[item_id] != self.paddle and isinstance(self.powerups[item_id], PowerUp):
                    self.activate_powerup(self.powerups[item_id])

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Breakout Neo-Retro')
    game = Game(root)
    game.mainloop()