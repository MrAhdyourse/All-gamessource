=begin
------------------------------------------------------------------
-- PENJELAJAH BAWAH TANAH (RUBY DUNGEON DESCENT)                --
-- Sebuah game roguelike di terminal yang dibuat dengan Ruby.    --
--                                                              --
-- Oleh: Gemini                                                 --
------------------------------------------------------------------

[ CARA MENJALANKAN ]

1. Pastikan Anda sudah menginstal Ruby di komputer Anda.
   (Anda bisa mengunduhnya dari ruby-lang.org)

2. Simpan kode ini sebagai sebuah file, misalnya: `dungeon_descent.rb`

3. Buka Terminal atau Command Prompt, navigasi ke folder tempat Anda menyimpan file.

4. Jalankan game dengan perintah:
   ruby dungeon_descent.rb

   Selamat bermain!
=end

# Kita memerlukan 'io/console' untuk mendapatkan input keyboard
# secara langsung tanpa perlu menekan Enter.
require 'io/console'

class Game
  # --- Konfigurasi Game ---
  MAP_WIDTH = 70
  MAP_HEIGHT = 25
  
  # --- Karakter Tampilan ---
  PLAYER_CHAR = '@'
  WALL_CHAR = '#'
  FLOOR_CHAR = '.'
  STAIRS_CHAR = '>'
  POTION_CHAR = '+'
  GOBLIN_CHAR = 'g'
  ORC_CHAR = 'o'

  def initialize
    # --- Inisialisasi State Game ---
    @level = 1
    @player = {
      x: 1,
      y: 1,
      hp: 100,
      max_hp: 100,
      attack: 10
    }
    @enemies = []
    @potions = []
    @stairs = {}
    @map = []
    @message_log = ["Selamat datang, Penjelajah! Turunlah sedalam mungkin."]
    
    generate_floor
  end

  # Fungsi untuk membersihkan layar terminal (cross-platform)
  def clear_screen
    system('clear') || system('cls')
  end

  # Membuat lantai/level baru secara acak
  def generate_floor
    # 1. Buat peta dasar yang penuh dengan lantai
    @map = Array.new(MAP_HEIGHT) { Array.new(MAP_WIDTH, FLOOR_CHAR) }

    # 2. Buat tembok di sekeliling peta
    @map.each_with_index do |row, y|
      row.each_with_index do |_, x|
        if y == 0 || y == MAP_HEIGHT - 1 || x == 0 || x == MAP_WIDTH - 1
          @map[y][x] = WALL_CHAR
        end
      end
    end
    
    # 3. Tambahkan beberapa "pilar" tembok di dalam secara acak
    (MAP_WIDTH * MAP_HEIGHT / 20).times do
      x = rand(1..MAP_WIDTH-2)
      y = rand(1..MAP_HEIGHT-2)
      @map[y][x] = WALL_CHAR
    end

    # 4. Tempatkan pemain di posisi awal
    @player[:x], @player[:y] = find_empty_space

    # 5. Tempatkan tangga
    @stairs[:x], @stairs[:y] = find_empty_space
    @map[@stairs[:y]][@stairs[:x]] = STAIRS_CHAR

    # 6. Tempatkan potion
    @potions.clear
    (2 + @level / 2).times do
      x, y = find_empty_space
      @potions << { x: x, y: y }
    end

    # 7. Tempatkan musuh
    @enemies.clear
    (@level + 2).times do
      x, y = find_empty_space
      type = rand(0..1) == 0 ? :goblin : :orc
      if type == :goblin
        @enemies << { x: x, y: y, type: :goblin, char: GOBLIN_CHAR, hp: 20 + @level * 2, attack: 3 + @level }
      else
        @enemies << { x: x, y: y, type: :orc, char: ORC_CHAR, hp: 40 + @level * 3, attack: 5 + @level }
      end
    end
  end

  # Helper untuk mencari posisi kosong di peta
  def find_empty_space
    loop do
      x = rand(1..MAP_WIDTH - 2)
      y = rand(1..MAP_HEIGHT - 2)
      
      # Pastikan posisi yang ditemukan benar-benar kosong
      is_empty = @map[y][x] == FLOOR_CHAR
      is_far_from_player = (x - @player[:x]).abs > 5 || (y - @player[:y]).abs > 5

      return [x, y] if is_empty && is_far_from_player
    end
  end

  # Menggambar seluruh tampilan game
  def draw
    clear_screen
    
    # Buat salinan peta untuk digambar (agar tidak mengubah data asli)
    display_map = @map.map(&:clone)

    # Gambar potion
    @potions.each { |p| display_map[p[:y]][p[:x]] = POTION_CHAR }
    
    # Gambar musuh
    @enemies.each { |e| display_map[e[:y]][e[:x]] = e[:char] }
    
    # Gambar tangga dan pemain (terakhir agar di atas segalanya)
    display_map[@stairs[:y]][@stairs[:x]] = STAIRS_CHAR
    display_map[@player[:y]][@player[:x]] = PLAYER_CHAR

    # Cetak peta ke layar
    display_map.each { |row| puts row.join }
    
    # Tampilkan status bar
    puts "=" * MAP_WIDTH
    puts "Level Bawah Tanah: #{@level} | HP: #{@player[:hp]}/#{@player[:max_hp]} | Serangan: #{@player[:attack]}"
    puts "=" * MAP_WIDTH
    
    # Tampilkan log pesan
    @message_log.last(3).each { |msg| puts msg }
  end
  
  # Menambahkan pesan ke log
  def log_message(message)
    @message_log << message
  end

  # Logika utama game
  def run
    loop do
      draw
      
      # Ambil input dari user
      input = STDIN.getch
      
      # Keluar dari game jika menekan 'q'
      break if input.downcase == 'q'
      
      handle_player_move(input)
      move_enemies if @player[:hp] > 0
      
      # Cek kondisi kalah
      if @player[:hp] <= 0
        draw
        log_message("Anda telah gugur...")
        puts "ANDA KALAH. Tekan tombol apa saja untuk keluar."
        STDIN.getch
        break
      end
    end
  end

  # Memproses pergerakan pemain
  def handle_player_move(input)
    # Tentukan posisi tujuan berdasarkan input
    target_x, target_y = @player[:x], @player[:y]
    case input.downcase
    when 'w' then target_y -= 1
    when 's' then target_y += 1
    when 'a' then target_x -= 1
    when 'd' then target_x += 1
    else return # Input tidak valid
    end

    # Cek apa yang ada di posisi tujuan
    target_char = @map[target_y][target_x]
    
    # Jika menabrak tembok, jangan lakukan apa-apa
    return if target_char == WALL_CHAR

    # Cek apakah ada musuh di posisi tujuan
    enemy_at_target = @enemies.find_index { |e| e[:x] == target_x && e[:y] == target_y }
    if enemy_at_target
      handle_combat(enemy_at_target)
      return
    end

    # Jika tidak ada musuh, pindahkan pemain
    @player[:x], @player[:y] = target_x, target_y

    # Cek interaksi setelah bergerak
    if @player[:x] == @stairs[:x] && @player[:y] == @stairs[:y]
      # Pindah ke level selanjutnya
      @level += 1
      log_message("Anda turun lebih dalam ke bawah tanah...")
      generate_floor
    end
    
    potion_at_target = @potions.find_index { |p| p[:x] == @player[:x] && p[:y] == @player[:y] }
    if potion_at_target
        healed_amount = @player[:max_hp] / 2
        @player[:hp] = [@player[:hp] + healed_amount, @player[:max_hp]].min
        log_message("Anda meminum potion dan pulih #{healed_amount} HP!")
        @potions.delete_at(potion_at_target)
    end
  end
  
  # Memproses logika pertempuran
  def handle_combat(enemy_index)
      enemy = @enemies[enemy_index]
      
      # Pemain menyerang musuh
      player_damage = @player[:attack] + rand(-2..2)
      enemy[:hp] -= player_damage
      log_message("Anda menyerang #{enemy[:type]} dan memberikan #{player_damage} kerusakan!")
      
      if enemy[:hp] <= 0
          log_message("#{enemy[:type]} telah dikalahkan!")
          @enemies.delete_at(enemy_index)
      else
          # Musuh menyerang balik
          enemy_damage = enemy[:attack] + rand(-1..1)
          @player[:hp] -= enemy_damage
          log_message("#{enemy[:type]} menyerang balik dan memberikan #{enemy_damage} kerusakan!")
      end
  end
  
  # Menggerakkan semua musuh
  def move_enemies
    @enemies.each do |enemy|
      # Musuh hanya bergerak jika pemain berada dalam jarak pandang (10 petak)
      distance_to_player = Math.sqrt((@player[:x] - enemy[:x])**2 + (@player[:y] - enemy[:y])**2)
      next if distance_to_player > 10

      # Tentukan arah pergerakan (menuju pemain atau acak)
      dx, dy = 0, 0
      
      # 80% kemungkinan bergerak menuju pemain
      if rand(1..100) <= 80
        dx = @player[:x] <=> enemy[:x] # -1, 0, atau 1
        dy = @player[:y] <=> enemy[:y] # -1, 0, atau 1
      else # 20% kemungkinan bergerak acak
        dx = rand(-1..1)
        dy = rand(-1..1)
      end
      
      target_x = enemy[:x] + dx
      target_y = enemy[:y] + dy

      # Cek apakah target valid
      next if @map[target_y][target_x] == WALL_CHAR
      next if @enemies.any? { |e| e[:x] == target_x && e[:y] == target_y }
      
      # Jika menabrak pemain, serang
      if target_x == @player[:x] && target_y == @player[:y]
        enemy_damage = enemy[:attack] + rand(-1..1)
        @player[:hp] -= enemy_damage
        log_message("#{enemy[:type]} bergerak dan menyerang Anda sebesar #{enemy_damage} kerusakan!")
      else
        # Jika tidak, pindahkan musuh
        enemy[:x] = target_x
        enemy[:y] = target_y
      end
    end
  end

end

# --- Mulai Game ---
Game.new.run
