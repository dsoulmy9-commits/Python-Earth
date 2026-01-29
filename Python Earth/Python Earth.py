import pygame
import sys
import math
import requests
import io
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

class Earth3D:
    def __init__(self, width=1000, height=700):
        pygame.init()
        self.width = width
        self.height = height
        self.display = (width, height)
        self.screen = pygame.display.set_mode(self.display, DOUBLEBUF | OPENGL)
        pygame.display.set_caption("3D Планета Земля - Вращайте мышкой")

        # Иконка приложения
        try:
            icon_surface = pygame.Surface((32, 32))
            icon_surface.fill((0, 0, 255))
            pygame.draw.circle(icon_surface, (0, 150, 255), (16, 16), 12)
            pygame.draw.circle(icon_surface, (0, 200, 0), (22, 10), 4)
            pygame.display.set_icon(icon_surface)
        except:
            pass

        # Параметры вращения
        self.rotation_x = 0
        self.rotation_y = 0
        self.dragging = False
        self.last_mouse_pos = (0, 0)

        # Инициализация OpenGL
        self.init_opengl()

        # Загрузка текстуры Земли
        self.texture = None
        if not self.load_earth_texture():
            print("Не удалось загрузить текстуру Земли из файла. Используем встроенную текстуру.")
            self.create_earth_texture()

        # Создание сферы
        self.sphere = gluNewQuadric()
        gluQuadricNormals(self.sphere, GLU_SMOOTH)
        gluQuadricTexture(self.sphere, GL_TRUE)

    def init_opengl(self):
        """Инициализация настроек OpenGL"""
        glClearColor(0.0, 0.0, 0.0, 1.0)  # Черный фон
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Настройка освещения
        glLightfv(GL_LIGHT0, GL_POSITION, (5, 5, 5, 1))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.2, 0.2, 0.2, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.8, 0.8, 0.8, 1.0))

        # Настройка проекции
        glMatrixMode(GL_PROJECTION)
        gluPerspective(45, (self.display[0] / self.display[1]), 0.1, 50.0)

        # Начальная позиция камеры
        glMatrixMode(GL_MODELVIEW)
        gluLookAt(0, 0, 5, 0, 0, 0, 0, 1, 0)

    def load_earth_texture(self):
        """Загрузка текстуры Земли из файла или URL"""
        texture_loaded = False

        # Список возможных путей к файлам текстур
        texture_paths = [
            "earth_texture.jpg",
            "earth.jpg",
            "earth_texture.png",
            "earth.png",
            "world_map.jpg",
            "textures/earth_texture.jpg"
        ]

        # Пробуем загрузить из локальных файлов
        for path in texture_paths:
            try:
                texture_surface = pygame.image.load(path)
                texture_data = pygame.image.tostring(texture_surface, "RGB", 1)
                width, height = texture_surface.get_width(), texture_surface.get_height()

                self.texture = glGenTextures(1)
                glBindTexture(GL_TEXTURE_2D, self.texture)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0,
                            GL_RGB, GL_UNSIGNED_BYTE, texture_data)

                # Настройки текстуры
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

                print(f"Текстура Земли загружена из файла: {path}")
                texture_loaded = True
                break
            except:
                continue

        # Если не нашли локально, пробуем загрузить из интернета
        if not texture_loaded:
            try:
                print("Попытка загрузить текстуру Земли из интернета...")
                url = "https://raw.githubusercontent.com/sschwartzman/3d-earth-texture/master/earth_texture.jpg"
                response = requests.get(url)
                image_data = io.BytesIO(response.content)
                texture_surface = pygame.image.load(image_data)
                texture_data = pygame.image.tostring(texture_surface, "RGB", 1)
                width, height = texture_surface.get_width(), texture_surface.get_height()

                self.texture = glGenTextures(1)
                glBindTexture(GL_TEXTURE_2D, self.texture)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0,
                            GL_RGB, GL_UNSIGNED_BYTE, texture_data)

                # Настройки текстуры
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

                print("Текстура Земли загружена из интернета")
                texture_loaded = True
            except Exception as e:
                print(f"Ошибка при загрузке текстуры из интернета: {e}")

        if texture_loaded:
            glEnable(GL_TEXTURE_2D)

        return texture_loaded

    def create_earth_texture(self):
        """Создание текстуры Земли программно (запасной вариант)"""
        texture_size = 512

        # Генерация более детальной текстуры Земли
        texture_data = []
        for i in range(texture_size):
            for j in range(texture_size):
                # Нормализованные координаты текстуры
                u = i / texture_size * 2 * math.pi
                v = j / texture_size * math.pi

                # Создание более реалистичной текстуры
                # Континенты
                continent1 = math.sin(u * 5) * math.sin(v * 3) > 0.3
                continent2 = math.cos(u * 4) * math.sin(v * 2) > 0.2
                continent3 = math.sin(u * 6 + v * 2) > 0.4

                # Полярные шапки
                polar = abs(v - math.pi/2) > math.pi/3

                if polar:
                    # Полярные шапки (белые)
                    r = g = b = 0.9 + 0.1 * math.sin(u * 10)
                elif continent1 or continent2 or continent3:
                    # Континенты (зелёные и коричневые)
                    if math.sin(u * 8) > 0.5:
                        # Леса
                        r = 0.1 + 0.2 * math.sin(v * 5)
                        g = 0.5 + 0.2 * math.sin(u * 7)
                        b = 0.1 + 0.1 * math.sin((u + v) * 3)
                    else:
                        # Пустыни/горы
                        r = 0.6 + 0.2 * math.sin(v * 4)
                        g = 0.5 + 0.1 * math.sin(u * 5)
                        b = 0.3 + 0.1 * math.sin((u + v) * 2)
                else:
                    # Океаны (синие)
                    depth = 0.5 + 0.3 * math.sin(u * 3) * math.cos(v * 2)
                    r = 0.1 * depth
                    g = 0.2 * depth
                    b = 0.7 * depth

                # Добавление облаков
                cloud = math.sin(u * 8) * math.sin(v * 6) > 0.7
                if cloud:
                    cloud_strength = 0.3
                    r = r * (1 - cloud_strength) + 0.9 * cloud_strength
                    g = g * (1 - cloud_strength) + 0.9 * cloud_strength
                    b = b * (1 - cloud_strength) + 0.9 * cloud_strength

                texture_data.extend([int(r * 255), int(g * 255), int(b * 255)])

        # Создание текстуры OpenGL
        self.texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, texture_size, texture_size, 0,
                     GL_RGB, GL_UNSIGNED_BYTE, (GLubyte * len(texture_data))(*texture_data))

        # Настройки текстуры
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glGenerateMipmap(GL_TEXTURE_2D)

        glEnable(GL_TEXTURE_2D)

    def handle_events(self):
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Левая кнопка мыши
                    self.dragging = True
                    self.last_mouse_pos = pygame.mouse.get_pos()
                elif event.button == 4:  # Колесико вверх
                    glTranslatef(0, 0, 0.5)  # Приближение
                elif event.button == 5:  # Колесико вниз
                    glTranslatef(0, 0, -0.5)  # Отдаление

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:  # Левая кнопка мыши
                    self.dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if self.dragging:
                    current_pos = pygame.mouse.get_pos()
                    dx = current_pos[0] - self.last_mouse_pos[0]
                    dy = current_pos[1] - self.last_mouse_pos[1]

                    # Обновление вращения
                    self.rotation_y += dx * 0.5
                    self.rotation_x += dy * 0.5

                    self.last_mouse_pos = current_pos

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_r:  # Сброс вращения
                    self.rotation_x = 0
                    self.rotation_y = 0
                    glLoadIdentity()
                    gluLookAt(0, 0, 5, 0, 0, 0, 0, 1, 0)
                elif event.key == pygame.K_SPACE:  # Пауза/возобновление вращения
                    self.dragging = not self.dragging

    def draw_earth(self):
        """Отрисовка Земли"""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        # Позиционирование камеры
        gluLookAt(0, 0, 5, 0, 0, 0, 0, 1, 0)

        # Применение вращения
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)

        # Привязка текстуры
        glBindTexture(GL_TEXTURE_2D, self.texture)

        # Рисование сферы (Земли) с большим количеством деталей
        gluSphere(self.sphere, 2.0, 100, 100)

        # Автоматическое медленное вращение, если пользователь не взаимодействует
        if not self.dragging:
            self.rotation_y += 0.1

    def draw_stars(self):
        """Отрисовка звезд на фоне"""
        # Переключение в режим 2D для рисования звезд
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # Отключение освещения и текстуры для звезд
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_DEPTH_TEST)

        # Рисование случайных звезд
        glPointSize(2.0)
        glBegin(GL_POINTS)

        # Используем фиксированный seed для одинаковых звезд каждый раз
        import random
        random.seed(42)

        for _ in range(200):
            x = random.uniform(0, self.width)
            y = random.uniform(0, self.height)
            brightness = random.uniform(0.5, 1.0)
            glColor3f(brightness, brightness, brightness)
            glVertex2f(x, y)

        glEnd()

        # Несколько более ярких звезд
        glPointSize(3.0)
        glBegin(GL_POINTS)

        for _ in range(20):
            x = random.uniform(0, self.width)
            y = random.uniform(0, self.height)
            glColor3f(1.0, 1.0, 0.8)  # Слегка желтоватый цвет
            glVertex2f(x, y)

        glEnd()

        # Восстановление настроек
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

    def draw_ui(self):
        """Отрисовка интерфейса пользователя"""
        # Переключение на 2D режим для отрисовки текста
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # Отключение 3D функций для отрисовки 2D текста
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)

        # Рендеринг текста с помощью pygame
        font_large = pygame.font.SysFont('Arial', 32, bold=True)
        font = pygame.font.SysFont('Arial', 20)

        # Заголовок
        title = font_large.render("3D ПЛАНЕТА ЗЕМЛЯ", True, (100, 200, 255))
        title_data = pygame.image.tostring(title, "RGBA", True)
        glWindowPos2d(self.width//2 - title.get_width()//2, 20)
        glDrawPixels(title.get_width(), title.get_height(),
                    GL_RGBA, GL_UNSIGNED_BYTE, title_data)

        instructions = [
            "Управление:",
            "• ЛКМ + движение мыши - вращение планеты",
            "• Колесико мыши - приближение/отдаление",
            "• R - сброс вращения",
            "• ПРОБЕЛ - пауза/возобновление вращения",
            "• ESC - выход"
        ]

        for i, text in enumerate(instructions):
            color = (255, 255, 255) if i == 0 else (200, 200, 200)
            text_surface = font.render(text, True, color)
            text_data = pygame.image.tostring(text_surface, "RGBA", True)

            glWindowPos2d(20, 80 + i * 30)
            glDrawPixels(text_surface.get_width(), text_surface.get_height(),
                        GL_RGBA, GL_UNSIGNED_BYTE, text_data)

        # Отображение текущих координат вращения
        rotation_text = font.render(f"Вращение: X:{self.rotation_x:.1f}° Y:{self.rotation_y:.1f}°",
                                   True, (150, 255, 150))
        rotation_data = pygame.image.tostring(rotation_text, "RGBA", True)
        glWindowPos2d(20, self.height - 40)
        glDrawPixels(rotation_text.get_width(), rotation_text.get_height(),
                    GL_RGBA, GL_UNSIGNED_BYTE, rotation_data)

        # Восстановление 3D настроек
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

    def run(self):
        """Главный цикл программы"""
        clock = pygame.time.Clock()

        while True:
            self.handle_events()
            self.draw_earth()
            self.draw_stars()
            self.draw_ui()
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    app = Earth3D()
    app.run()
