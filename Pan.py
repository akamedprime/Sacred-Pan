import pygame
pygame.init()


back = (175, 175, 175)
mw = pygame.display.set_mode((500, 500))
mw.fill(back)
jam = pygame.time.Clock()
dx = 3
dy = 3


platform_x = 200
platform_y = 330
move_right = False
move_left = False
game_over = False


class Area():
  def __init__(self, x=0, y=0, width=10, height=10, color=None):
      self.rect = pygame.Rect(x, y, width, height)
      self.fill_color = back
      if color:
          self.fill_color = color
  def color(self, new_color):
      self.fill_color = new_color
  def fill(self):
      pygame.draw.rect(mw, self.fill_color, self.rect)
  def collidepoint(self, x, y):
      return self.rect.collidepoint(x, y)      
  def colliderect(self, rect):
      return self.rect.colliderect(rect)


class Label(Area):
  def set_text(self, text, fsize=12, text_color=(0, 0, 0)):
      self.image = pygame.font.SysFont('verdana', fsize).render(text, True, text_color)
  def draw(self, shift_x=0, shift_y=0):
      self.fill()
      mw.blit(self.image, (self.rect.x + shift_x, self.rect.y + shift_y))


class Picture(Area):
    def __init__(self, filename, x=0, y=0, width=10, height=10):
        super().__init__(x=x, y=y, width=width, height=height, color=None)
        image = pygame.image.load(filename).convert_alpha()
        self.image = pygame.transform.scale(image, (width, height))
     
    def draw(self):
        mw.blit(self.image, (self.rect.x, self.rect.y))


ball = Picture('round.png', 160, 200, 50, 50)
platform = Picture('frying-pan.png', platform_x, platform_y, 100, 100)
start_x = 5
start_y = 5
banyak = 9


monsters = []
for j in range(3):
  y = start_y + (55 * j)
  x = start_x + (27.5 * j)
  for i in range (banyak):
      d = Picture('letter-o.png',x, y, 50, 50)
      monsters.append(d)
      x = x + 55
  banyak = banyak - 1

pygame.mixer.init()
pygame.mixer.music.load('Finale.ogg')
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)

while not game_over:
  ball.fill()
  platform.fill()
   
  for event in pygame.event.get():
      if event.type == pygame.QUIT:
          game_over = True
      if event.type == pygame.KEYDOWN:
          if event.key == pygame.K_RIGHT:
              move_right = True
          if event.key == pygame.K_LEFT:
              move_left = True
      elif event.type == pygame.KEYUP:
          if event.key == pygame.K_RIGHT:
              move_right = False
          if event.key == pygame.K_LEFT:
              move_left = False
   
  if move_right:
      platform.rect.x +=3
  if move_left:
      platform.rect.x -=3
  ball.rect.x += dx
  ball.rect.y += dy
  if  ball.rect.y < 0:
      dy *= -1
  if ball.rect.x > 450 or ball.rect.x < 0:
      dx *= -1
  if ball.rect.y > 350:
      time_text = Label(150,150,50,50,back)
      time_text.set_text('YOU LOSE',60, (255,0,0))
      time_text.draw(10, 10)
      game_over = True
  if len(monsters) == 0:
      time_text = Label(150,150,50,50,back)
      time_text.set_text('YOU WIN',60, (0,200,0))
      time_text.draw(10, 10)
      game_over = True
  if ball.rect.colliderect(platform.rect):
      dy *= -1
  for m in monsters:
      m.draw()


      #jika monster disentuh bola, hapus monster dari list dan ganti arah dari pergerakan bola
      if m.rect.colliderect(ball.rect):
          monsters.remove(m)
          m.fill()
          dy *= -1


  platform.draw()
  ball.draw()
  pygame.display.update()
  jam.tick(40)

