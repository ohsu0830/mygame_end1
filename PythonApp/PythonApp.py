from tkinter import *
import random
import time
import pygame
import os

IMG_DIR = r"C:\Users\ohsu0\Desktop\PythonApp\image"
SOUND_DIR = r"C:\Users\ohsu0\Desktop\PythonApp\music"   # ✅ 수정 1


class LoveBulletAdventure:
    def __init__(self):
        self.window = Tk()
        self.window.title("꽃보다 소중한 짝사랑 지키자! 💖")
        self.window.geometry("800x600")
        self.canvas = Canvas(self.window, width=800, height=600)
        self.canvas.pack()

        self.name = ""
        self.get_name_screen()

    def draw_full_background(self, bg_image):
        w = bg_image.width()
        h = bg_image.height()
        for x in range(0, 800, w):
            for y in range(0, 600, h):
                self.canvas.create_image(x, y, anchor=NW, image=bg_image)

    def get_name_screen(self):
        self.canvas.delete("all")
        bg = PhotoImage(file=os.path.join(IMG_DIR, "background111.png"))
        self.canvas.bg = bg
        self.canvas.create_image(0, 0, anchor=NW, image=bg)

        self.canvas.create_text(400,130,text="주인공 이름을 입력하세요",
                                font=("Arial",24,"bold"),fill="white")

        self.name_entry = Entry(self.window, font=("Arial",18))
        self.name_entry.place(relx=0.5, rely=0.40, anchor=CENTER)

        self.start_btn = Button(self.window, text="시작!", font=("Arial",16),
                                command=self.show_manual)
        self.start_btn.place(relx=0.5, rely=0.52, anchor=CENTER)

    def show_manual(self):
        self.name = self.name_entry.get() or "주인공"
        self.name_entry.place_forget()
        self.start_btn.place_forget()

        self.canvas.delete("all")
        bg = PhotoImage(file=os.path.join(IMG_DIR, "background111.png"))
        self.canvas.bg = bg
        self.canvas.create_image(0,0,anchor=NW,image=bg)

        self.canvas.create_rectangle(120,120,680,480,
                                     fill="white", stipple="gray50", outline="black")

        manual_part1 = """← → : 움직이기
Space : 하트 발사 (1초에 한 번)

적 점수:
1점: 고백 편지 도둑 (1초마다 등장)
5점: 고백 실패 요정 (5초마다 등장)
"""
        red_text1 = "10점: 전썸의 잔상 (10초마다 등장)"
        red_text2 = "*주의: 사실 전썸남은 없었다... 흑역사라 안 보임!*"
        manual_part2 = """50점: 짝사랑의 정령 (25초마다 등장)

목표:
1스테이지 → 150점
2스테이지 → 300점
행운을 빌지!
"""
        self.canvas.create_text(400,210,text=manual_part1,
                                font=("Arial",16),fill="deeppink",justify="left")
        self.canvas.create_text(400,285,text=red_text1,
                                font=("Arial",16),fill="deeppink")
        self.canvas.create_text(400,310,text=red_text2,
                                font=("Arial",16),fill="red")
        self.canvas.create_text(400,405,text=manual_part2,
                                font=("Arial",16),fill="deeppink")

        self.window.after(3500, self.start_game)

    def start_game(self):
        self.canvas.delete("all")

        self.bg1 = PhotoImage(file=os.path.join(IMG_DIR, "background111.png"))
        self.bg2 = PhotoImage(file=os.path.join(IMG_DIR, "background2.gif"))
        self.end_bg = PhotoImage(file=os.path.join(IMG_DIR, "background3.png"))

        self.player_img = PhotoImage(file=os.path.join(IMG_DIR, "Girl.png")).zoom(3).subsample(2)
        self.bullet_img = PhotoImage(file=os.path.join(IMG_DIR, "heart.png"))

        self.enemy_imgs = {
            1: PhotoImage(file=os.path.join(IMG_DIR, "Hat_man1.png")).subsample(2),
            5: PhotoImage(file=os.path.join(IMG_DIR, "5s.png")).zoom(3).subsample(2),
            10: PhotoImage(file=os.path.join(IMG_DIR, "10s.png")),
            50: PhotoImage(file=os.path.join(IMG_DIR, "50s.png"))
        }

        # ====== 🔊 사운드 (경로만 수정) ======
        pygame.mixer.init()
        try:
            pygame.mixer.music.load(os.path.join(SOUND_DIR, "background_music.mp3"))  # ✅ 수정 2
            pygame.mixer.music.play(-1)

            self.shoot_sfx = pygame.mixer.Sound(os.path.join(SOUND_DIR, "hit.mp3"))   # ✅ 수정 3
            self.hit_sfx   = pygame.mixer.Sound(os.path.join(SOUND_DIR, "hit.mp3"))
        except:
            self.shoot_sfx = None
            self.hit_sfx = None

        self.player_x = 380
        self.player_y = 500
        self.bullets = []
        self.enemies = []

        self.score = 0
        self.time_left = 180

        self.spawn_times = {1:1, 5:5, 10:10, 50:25}
        self.last_spawn = {t: time.time() for t in self.spawn_times}

        self.last_shot = 0
        self.keys = {}

        self.enemy_lines = {
            1:["이 편지 내 거야!","넌 평생 고백 못해!","몰래 가져가볼까~?"],
            5:["고백…실패…","떨려서 말 못 했지?"],
            10:["잊은 줄 알았어…","썸…이었나?"],
            50:["넌 가능성이 있다"]
        }

        self.window.bind("<KeyPress>", self.key_down)
        self.window.bind("<KeyRelease>", self.key_up)

        self.stage = 1
        self.show_stage_text()

    def show_stage_text(self):
        self.canvas.delete("all")
        bg = self.bg1 if self.stage == 1 else self.bg2
        self.canvas.create_image(0,0,anchor=NW,image=bg)

        self.canvas.create_text(400,80,text=f"🌟 Stage {self.stage} 🌟",
                                font=("Arial",28,"bold"),fill="yellow")
        self.window.after(1000, self.run_stage)

    def run_stage(self):
        self.canvas.delete("all")

        if self.stage == 1:
            self.canvas.create_image(0,0,anchor=NW,image=self.bg1)
        else:
            self.draw_full_background(self.bg2)

        self.score_text = self.canvas.create_text(700,30,
            text=f"Score: {self.score}", font=("Arial",16,"bold"), fill="white")
        self.time_text = self.canvas.create_text(80,30,
            text=f"Time: {int(self.time_left)}", font=("Arial",16,"bold"), fill="white")

        self.player = self.canvas.create_image(self.player_x, self.player_y,
                                               anchor=NW, image=self.player_img)
        self.update_game()

    def key_down(self, e): self.keys[e.keysym] = True
    def key_up(self, e): self.keys[e.keysym] = False

    def shoot(self):
        now = time.time()
        if now - self.last_shot < 1: return
        self.last_shot = now
        b = self.canvas.create_image(self.player_x+20, self.player_y,
                                     anchor=NW, image=self.bullet_img)
        self.bullets.append(b)
        if self.shoot_sfx:
            self.shoot_sfx.play()

    def spawn_enemy(self, s):
        y = random.randint(40,420)
        img = self.enemy_imgs[s]
        self.enemies.append([self.canvas.create_image(800,y,anchor=NW,image=img),
                              800,y,s])

    def collide(self,a,b):
        if not self.canvas.bbox(a) or not self.canvas.bbox(b): return False
        ax1,ay1,ax2,ay2 = self.canvas.bbox(a)
        bx1,by1,bx2,by2 = self.canvas.bbox(b)
        return not (ax2<bx1 or bx2<ax1 or ay2<by1 or by2<ay1)

    def update_game(self):
        if self.keys.get("Left"): self.player_x -= 10
        if self.keys.get("Right"): self.player_x += 10
        if self.keys.get("space"): self.shoot()

        self.player_x = max(0,min(750,self.player_x))
        self.canvas.coords(self.player,self.player_x,self.player_y)

        self.time_left -= 1/30
        self.canvas.itemconfig(self.time_text,text=f"Time: {int(self.time_left)}")

        now = time.time()
        for t in self.spawn_times:
            if now - self.last_spawn[t] > self.spawn_times[t]:
                self.spawn_enemy(t)
                self.last_spawn[t] = now

        for b in self.bullets[:]:
            self.canvas.move(b,0,-12)
            if self.canvas.bbox(b)[3] < 0:
                self.canvas.delete(b)
                self.bullets.remove(b)

        for e in self.enemies[:]:
            img,x,y,s = e
            x -= 4
            e[1] = x
            self.canvas.coords(img,x,y)

            for b in self.bullets[:]:
                if self.collide(img,b):
                    if self.hit_sfx:
                        self.hit_sfx.play()
                    self.score += s
                    self.canvas.itemconfig(self.score_text,
                                           text=f"Score: {self.score}")
                    self.canvas.delete(img)
                    self.canvas.delete(b)
                    self.enemies.remove(e)
                    self.bullets.remove(b)
                    break

        if self.stage == 1 and self.score >= 150:
            self.stage = 2
            self.show_stage_text(); return
        if self.stage == 2 and self.score >= 300:
            self.show_ending(); return
        if self.time_left <= 0:
            self.show_ending(); return

        self.window.after(33,self.update_game)

    def show_ending(self):
        self.canvas.delete("all")
        pygame.mixer.music.stop()
        self.draw_full_background(self.end_bg)

        self.canvas.create_text(400,300,
            text=f"끝! {self.name}, 잘했어!\n"
            "수많은 방해와 속에서도…\n"
            "넌 결국 사랑을 지켜냈다.\n\n"
            "하트에 너의 진심이 담겨 있었어.\n"
            "실패할 뻔한 순간도 있었지만,\n"
            "결국 너의 용기는 모든 위험을 이겼지.\n\n"
            "…솔직히 말해도 될까?\n"
            "너 이렇게 사랑 잘하면 반칙이야.\n"
            "앞으로도 누군가의 마음을 따뜻하게 지켜줄\n"
            "사랑의 수호자는 바로 너일 것 같네ㅎ.",
            font=("Arial",28,"bold"), fill="yellow")

        self.canvas.create_text(400,520,text="클릭하면 다시 시작!",
            font=("Arial",22,"bold"),fill="black")

        self.canvas.bind("<Button-1>", self.restart)

    def restart(self,event):
        self.canvas.unbind("<Button-1>")
        self.get_name_screen()


if __name__ == "__main__":
    LoveBulletAdventure().window.mainloop()
