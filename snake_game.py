# --- Python Snake Game ---
# Dibuat dengan modul Turtle bawaan Python
# Kreativitas tanpa batas untuk sebuah game klasik!

import turtle
import time
import random

delay = 0.1

# Skor
score = 0
high_score = 0

# --- Pengaturan Layar Game ---
wn = turtle.Screen()
wn.title("Snake Game by Gemini")
wn.bgcolor("black")
wn.setup(width=600, height=600)
wn.tracer(0) # Mematikan update layar otomatis untuk animasi manual

# --- Kepala Ular ---
head = turtle.Turtle()
head.speed(0)
head.shape("square")
head.color("green")
head.penup()
head.goto(0, 0)
head.direction = "stop"

# --- Makanan Ular ---
food = turtle.Turtle()
food.speed(0)
food.shape("circle")
food.color("red")
food.penup()
food.goto(0, 100)

# List untuk menyimpan segmen tubuh ular
segments = []

# --- Pena untuk Skor ---
pen = turtle.Turtle()
pen.speed(0)
pen.shape("square")
pen.color("white")
pen.penup()
pen.hideturtle()
pen.goto(0, 260)
pen.write("Score: 0  High Score: 0", align="center", font=("Courier", 24, "normal"))

# --- Fungsi-Fungsi Logika Game ---

def go_up():
    # Mencegah ular berbalik arah
    if head.direction != "down":
        head.direction = "up"

def go_down():
    if head.direction != "up":
        head.direction = "down"

def go_left():
    if head.direction != "right":
        head.direction = "left"

def go_right():
    if head.direction != "left":
        head.direction = "right"

def move():
    """Menggerakkan kepala ular berdasarkan arahnya."""
    if head.direction == "up":
        y = head.ycor()
        head.sety(y + 20)

    if head.direction == "down":
        y = head.ycor()
        head.sety(y - 20)

    if head.direction == "left":
        x = head.xcor()
        head.setx(x - 20)

    if head.direction == "right":
        x = head.xcor()
        head.setx(x + 20)

# --- Keyboard Bindings (Menghubungkan Tombol dengan Fungsi) ---
wn.listen()
wn.onkeypress(go_up, "Up")
wn.onkeypress(go_down, "Down")
wn.onkeypress(go_left, "Left")
wn.onkeypress(go_right, "Right")

# --- Loop Utama Game ---
while True:
    wn.update() # Mengupdate layar secara manual

    # --- Cek Tabrakan dengan Dinding ---
    if head.xcor() > 290 or head.xcor() < -290 or head.ycor() > 290 or head.ycor() < -290:
        time.sleep(1)
        head.goto(0, 0)
        head.direction = "stop"

        # Sembunyikan segmen tubuh
        for segment in segments:
            segment.goto(1000, 1000) # Pindahkan ke luar layar
        
        # Kosongkan list segmen
        segments.clear()

        # Reset skor
        score = 0
        pen.clear()
        pen.write(f"Score: {score}  High Score: {high_score}", align="center", font=("Courier", 24, "normal"))
        
        delay = 0.1 # Reset kecepatan

    # --- Cek Tabrakan dengan Makanan ---
    if head.distance(food) < 20:
        # Pindahkan makanan ke posisi acak
        x = random.randint(-280, 280)
        y = random.randint(-280, 280)
        food.goto(x, y)

        # Tambahkan segmen baru ke tubuh ular
        new_segment = turtle.Turtle()
        new_segment.speed(0)
        new_segment.shape("square")
        new_segment.color("lightgreen")
        new_segment.penup()
        segments.append(new_segment)

        # Percepat permainan sedikit
        delay -= 0.001

        # Tambah skor
        score += 10
        if score > high_score:
            high_score = score
        
        pen.clear()
        pen.write(f"Score: {score}  High Score: {high_score}", align="center", font=("Courier", 24, "normal"))

    # --- Gerakkan Segmen Tubuh Ular ---
    # Gerakkan segmen dari belakang ke depan
    for index in range(len(segments) - 1, 0, -1):
        x = segments[index - 1].xcor()
        y = segments[index - 1].ycor()
        segments[index].goto(x, y)

    # Gerakkan segmen pertama (setelah kepala) ke posisi kepala
    if len(segments) > 0:
        x = head.xcor()
        y = head.ycor()
        segments[0].goto(x, y)

    move() # Panggil fungsi untuk menggerakkan kepala

    # --- Cek Tabrakan dengan Tubuh Sendiri ---
    for segment in segments:
        if segment.distance(head) < 20:
            time.sleep(1)
            head.goto(0, 0)
            head.direction = "stop"

            # Sembunyikan segmen
            for seg in segments:
                seg.goto(1000, 1000)
            
            segments.clear()
            score = 0
            pen.clear()
            pen.write(f"Score: {score}  High Score: {high_score}", align="center", font=("Courier", 24, "normal"))
            
            delay = 0.1

    time.sleep(delay) # Memberi jeda agar game tidak terlalu cepat

wn.mainloop() # Menjaga window agar tetap terbuka
