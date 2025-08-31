import pygame
import sys
import math
import numpy as np

# Inicialização do Pygame
pygame.init()

# Configurações da tela
WIDTH, HEIGHT = 1000, 800
CANVAS_WIDTH = 700
BUTTON_AREA_WIDTH = 300
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Computação Gráfica - Algoritmos Interativos")

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
LIGHT_GRAY = (220, 220, 220)
DARK_GRAY = (150, 150, 150)
HIGHLIGHT = (180, 220, 255)

# Fontes
title_font = pygame.font.SysFont('Arial', 24, bold=True)
button_font = pygame.font.SysFont('Arial', 14)
info_font = pygame.font.SysFont('Arial', 14)


class Button:
    def __init__(self, x, y, width, height, text, algorithm_id):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.algorithm_id = algorithm_id
        self.hovered = False

    def draw(self, surface):
        color = HIGHLIGHT if self.hovered else LIGHT_GRAY
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, BLACK, self.rect, 2)

        # Quebra o texto em múltiplas linhas se necessário
        words = self.text.split(' ')
        lines = []
        current_line = []

        for word in words:
            test_line = ' '.join(current_line + [word])
            test_width = button_font.size(test_line)[0]
            if test_width <= self.rect.width - 10:
                current_line.append(word)
            else:
                lines.append(' '.join(current_line))
                current_line = [word]
        lines.append(' '.join(current_line))

        # Desenha cada linha
        for i, line in enumerate(lines):
            text_surface = button_font.render(line, True, BLACK)
            text_rect = text_surface.get_rect(center=(self.rect.centerx, self.rect.y + 10 + i * 15))
            surface.blit(text_surface, text_rect)

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered

    def check_click(self, pos):
        return self.rect.collidepoint(pos)


class GraphicsApp:
    def __init__(self):
        self.mode = "menu"
        self.canvas = pygame.Surface((CANVAS_WIDTH, HEIGHT))
        self.canvas.fill(WHITE)
        self.buttons = []
        self.create_buttons()
        self.animation_speed = 50
        self.animation_active = False
        self.current_algorithm = None
        self.step_by_step = False
        self.current_step = 0
        self.max_steps = 0
        self.clock = pygame.time.Clock()

    def create_buttons(self):
        button_width = 250
        button_height = 35
        button_margin = 10
        start_y = 70

        algorithms = [
            ("Bresenham - Linhas", "bresenham_line"),
            ("Bresenham - Círculos", "bresenham_circle"),
            ("Curvas de Bézier", "bezier"),
            ("Preenchimento Recursivo", "flood_fill"),
            ("Preenchimento Scanline", "scanline"),
            ("Recorte de Linha", "line_clip"),
            ("Recorte de Polígono", "polygon_clip"),
            ("Transformações Geométricas", "transformations"),
            ("Projeção Ortográfica", "orthographic"),
            ("Projeção Perspectiva", "perspective"),
        ]

        for i, (text, algo_id) in enumerate(algorithms):
            y_pos = start_y + i * (button_height + button_margin)
            self.buttons.append(
                Button(
                    WIDTH - BUTTON_AREA_WIDTH + 25,
                    y_pos,
                    button_width,
                    button_height,
                    text,
                    algo_id,
                )
            )

        # Botões de controle
        control_y = HEIGHT - 90
        self.buttons.append(
            Button(
                WIDTH - BUTTON_AREA_WIDTH + 25,
                control_y,
                button_width,
                button_height,
                "Modo: Contínuo",
                "step_by_step",
            )
        )

        self.buttons.append(
            Button(
                WIDTH - BUTTON_AREA_WIDTH + 25,
                control_y + button_height + 10,
                button_width,
                button_height,
                "Limpar Tela",
                "clear",
            )
        )

    def draw_interface(self):
        # Fundo
        screen.fill(WHITE)

        # Área de desenho
        pygame.draw.rect(screen, BLACK, (0, 0, CANVAS_WIDTH, HEIGHT), 2)
        screen.blit(self.canvas, (0, 0))

        # Área de botões
        pygame.draw.rect(screen, LIGHT_GRAY, (CANVAS_WIDTH, 0, BUTTON_AREA_WIDTH, HEIGHT))
        pygame.draw.line(screen, BLACK, (CANVAS_WIDTH, 0), (CANVAS_WIDTH, HEIGHT), 2)

        # Título
        title = title_font.render("Algoritmos Gráficos", True, BLACK)
        screen.blit(title, (CANVAS_WIDTH + (BUTTON_AREA_WIDTH - title.get_width()) // 2, 30))

     


        # Desenhar botões
        for button in self.buttons:
            button.draw(screen)

        # Informações
        if self.current_algorithm:
            algo_name = self.current_algorithm.replace("_", " ").title()
            info_text = f"Algoritmo: {algo_name}"
            info_surface = info_font.render(info_text, True, BLACK)
            screen.blit(info_surface, (CANVAS_WIDTH + 20, HEIGHT - 50))

            if self.step_by_step and self.animation_active:
                step_text = f"Passo: {self.current_step}/{self.max_steps}"
                step_surface = info_font.render(step_text, True, BLACK)
                screen.blit(step_surface, (CANVAS_WIDTH + 20, HEIGHT - 30))

    def draw_pixel(self, x, y, color=BLACK):
        if 0 <= x < CANVAS_WIDTH and 0 <= y < HEIGHT:
            self.canvas.set_at((x, y), color)

    def animate_line(self, x1, y1, x2, y2, color=BLACK):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steep = dy > dx

        if steep:
            x1, y1 = y1, x1
            x2, y2 = y2, x2

        if x1 > x2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        error = dx / 2
        y = y1
        y_step = 1 if y1 < y2 else -1

        steps = abs(x2 - x1) + 1
        self.max_steps = steps
        self.current_step = 0

        for x in range(x1, x2 + 1):
            self.current_step += 1

            if steep:
                self.draw_pixel(y, x, color)
            else:
                self.draw_pixel(x, y, color)

            error -= dy
            if error < 0:
                y += y_step
                error += dx

            # Atualiza a interface periodicamente
            if self.step_by_step:
                self.draw_interface()
                pygame.display.flip()
                pygame.time.delay(50)
            else:
                if x % 10 == 0 or x == x2:
                    self.draw_interface()
                    pygame.display.flip()
                    self.clock.tick(60)

    def animate_circle(self, xc, yc, r, color=BLACK):
        x = 0
        y = r
        d = 3 - 2 * r

        def draw_circle_points(xc, yc, x, y, color):
            self.draw_pixel(xc + x, yc + y, color)
            self.draw_pixel(xc - x, yc + y, color)
            self.draw_pixel(xc + x, yc - y, color)
            self.draw_pixel(xc - x, yc - y, color)
            self.draw_pixel(xc + y, yc + x, color)
            self.draw_pixel(xc - y, yc + x, color)
            self.draw_pixel(xc + y, yc - x, color)
            self.draw_pixel(xc - y, yc - x, color)

        # Calcular número total de passos
        steps = 0
        temp_x, temp_y, temp_d = 0, r, 3 - 2 * r
        while temp_y >= temp_x:
            steps += 1
            temp_x += 1
            if temp_d > 0:
                temp_y -= 1
                temp_d = temp_d + 4 * (temp_x - temp_y) + 10
            else:
                temp_d = temp_d + 4 * temp_x + 6

        self.max_steps = steps
        self.current_step = 0

        draw_circle_points(xc, yc, x, y, color)

        while y >= x:
            x += 1
            if d > 0:
                y -= 1
                d = d + 4 * (x - y) + 10
            else:
                d = d + 4 * x + 6

            self.current_step += 1
            draw_circle_points(xc, yc, x, y, color)

            self.draw_interface()
            pygame.display.flip()
            if self.step_by_step:
                pygame.time.delay(50)
            else:
                self.clock.tick(60)

    def bresenham_line(self, x1, y1, x2, y2, color=BLACK, animate=True):
        if animate:
            self.animate_line(x1, y1, x2, y2, color)
        else:
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)
            steep = dy > dx

            if steep:
                x1, y1 = y1, x1
                x2, y2 = y2, x2

            if x1 > x2:
                x1, x2 = x2, x1
                y1, y2 = y2, y1

            dx = abs(x2 - x1)
            dy = abs(y2 - y1)
            error = dx / 2
            y = y1
            y_step = 1 if y1 < y2 else -1

            for x in range(x1, x2 + 1):
                if steep:
                    self.draw_pixel(y, x, color)
                else:
                    self.draw_pixel(x, y, color)
                error -= dy
                if error < 0:
                    y += y_step
                    error += dx

    def bresenham_circle(self, xc, yc, r, color=BLACK, animate=True):
        if animate:
            self.animate_circle(xc, yc, r, color)
        else:
            x = 0
            y = r
            d = 3 - 2 * r

            def draw_circle_points(xc, yc, x, y, color):
                self.draw_pixel(xc + x, yc + y, color)
                self.draw_pixel(xc - x, yc + y, color)
                self.draw_pixel(xc + x, yc - y, color)
                self.draw_pixel(xc - x, yc - y, color)
                self.draw_pixel(xc + y, yc + x, color)
                self.draw_pixel(xc - y, yc + x, color)
                self.draw_pixel(xc + y, yc - x, color)
                self.draw_pixel(xc - y, yc - x, color)

            draw_circle_points(xc, yc, x, y, color)

            while y >= x:
                x += 1
                if d > 0:
                    y -= 1
                    d = d + 4 * (x - y) + 10
                else:
                    d = d + 4 * x + 6
                draw_circle_points(xc, yc, x, y, color)

    def bezier_curve(self, points, segments=100, color=BLACK):
        n = len(points) - 1
        curve_points = []

        for i in range(segments + 1):
            t = i / segments
            x, y = 0, 0
            for j in range(n + 1):
                binom = math.comb(n, j) if hasattr(math, 'comb') else self.comb(n, j)
                term = binom * (1 - t) ** (n - j) * t ** j
                x += points[j][0] * term
                y += points[j][1] * term
            curve_points.append((int(x), int(y)))

        # Desenhar pontos de controle
        for p in points:
            pygame.draw.circle(self.canvas, RED, p, 5)

        # Desenhar curva
        for i in range(len(curve_points) - 1):
            self.bresenham_line(curve_points[i][0], curve_points[i][1], curve_points[i + 1][0], curve_points[i + 1][1], color, animate=False)

    def comb(self, n, k):
        return math.factorial(n) // (math.factorial(k) * math.factorial(n - k))

    def flood_fill(self, x, y, target_color, replacement_color):
        if target_color == replacement_color:
            return

        queue = [(x, y)]
        processed = set()
        update_count = 0

        while queue:
            x, y = queue.pop(0)

            if (x, y) in processed:
                continue

            if not (0 <= x < CANVAS_WIDTH and 0 <= y < HEIGHT):
                continue

            current_color = self.canvas.get_at((x, y))
            if current_color != target_color:
                continue

            self.draw_pixel(x, y, replacement_color)
            processed.add((x, y))
            update_count += 1

            if update_count % 100 == 0:
                self.draw_interface()
                pygame.display.flip()
                if self.step_by_step:
                    pygame.time.delay(50)
                else:
                    self.clock.tick(60)

            queue.append((x + 1, y))
            queue.append((x - 1, y))
            queue.append((x, y + 1))
            queue.append((x, y - 1))

    def scanline_fill(self, polygon, color=BLACK):
        min_y = min(y for x, y in polygon)
        max_y = max(y for x, y in polygon)

        for y in range(min_y, max_y + 1):
            intersections = []
            for i in range(len(polygon)):
                x1, y1 = polygon[i]
                x2, y2 = polygon[(i + 1) % len(polygon)]

                if (y1 <= y < y2) or (y2 <= y < y1):
                    if y1 != y2:
                        x = int(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                        intersections.append(x)

            intersections.sort()
            for i in range(0, len(intersections), 2):
                if i + 1 < len(intersections):
                    self.bresenham_line(intersections[i], y, intersections[i + 1], y, color, animate=False)

            if y % 5 == 0 or y == max_y:
                self.draw_interface()
                pygame.display.flip()
                if self.step_by_step:
                    pygame.time.delay(50)
                else:
                    self.clock.tick(60)

    def cohen_sutherland_line_clip(self, x1, y1, x2, y2, xmin, ymin, xmax, ymax):
        # Códigos de região
        INSIDE = 0  # 0000
        LEFT = 1    # 0001
        RIGHT = 2   # 0010
        BOTTOM = 4  # 0100
        TOP = 8     # 1000

        def compute_code(x, y):
            code = INSIDE
            if x < xmin:
                code |= LEFT
            elif x > xmax:
                code |= RIGHT
            if y < ymin:
                code |= BOTTOM
            elif y > ymax:
                code |= TOP
            return code

        # Desenhar linha original
        self.bresenham_line(x1, y1, x2, y2, RED, animate=False)
        self.draw_interface()
        pygame.display.flip()
        if self.step_by_step:
            pygame.time.delay(500)

        code1 = compute_code(x1, y1)
        code2 = compute_code(x2, y2)
        accept = False

        while True:
            if code1 == 0 and code2 == 0:
                accept = True
                break
            elif code1 & code2 != 0:
                break
            else:
                x = 0
                y = 0
                code_out = code1 if code1 != 0 else code2

                if code_out & TOP:
                    x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
                    y = ymax
                elif code_out & BOTTOM:
                    x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
                    y = ymin
                elif code_out & RIGHT:
                    y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
                    x = xmax
                elif code_out & LEFT:
                    y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
                    x = xmin

                if code_out == code1:
                    x1, y1 = x, y
                    code1 = compute_code(x1, y1)
                else:
                    x2, y2 = x, y
                    code2 = compute_code(x2, y2)

                # Desenhar linha intermediária
                self.canvas.fill(WHITE)
                pygame.draw.rect(self.canvas, BLACK, (xmin, ymin, xmax - xmin, ymax - ymin), 2)
                self.bresenham_line(int(x1), int(y1), int(x2), int(y2), BLUE, animate=False)
                self.draw_interface()
                pygame.display.flip()
                if self.step_by_step:
                    pygame.time.delay(500)

        if accept:
            self.canvas.fill(WHITE)
            pygame.draw.rect(self.canvas, BLACK, (xmin, ymin, xmax - xmin, ymax - ymin), 2)
            self.bresenham_line(int(x1), int(y1), int(x2), int(y2), GREEN, animate=False)
            return True
        return False

    def sutherland_hodgman_polygon_clip(self, subject_polygon, clip_polygon):
        """Implementação do algoritmo Sutherland-Hodgman para recorte de polígonos"""

        def inside(p, edge):
            # edge: (x1, y1, x2, y2)
            # Retorna True se o ponto p está dentro da aresta
            x1, y1, x2, y2 = edge
            # Calcula o vetor normal apontando para dentro
            nx = -(y2 - y1)
            ny = x2 - x1
            # Vetor do ponto inicial da aresta até o ponto p
            vx = p[0] - x1
            vy = p[1] - y1
            # Produto escalar para determinar o lado
            return (nx * vx + ny * vy) >= 0

        def compute_intersection(s, p, edge):
            # Calcula a interseção entre a linha s-p e a aresta
            x1, y1, x2, y2 = edge
            x3, y3 = s
            x4, y4 = p

            # Fórmula da interseção de duas linhas
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            if den == 0:
                return s  # Linhas paralelas, retorna o ponto inicial como fallback

            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            x = x1 + t * (x2 - x1)
            y = y1 + t * (y2 - y1)
            return (int(x), int(y))

        # Converte o polígono de recorte em arestas
        clip_edges = []
        for i in range(len(clip_polygon)):
            x1, y1 = clip_polygon[i]
            x2, y2 = clip_polygon[(i + 1) % len(clip_polygon)]
            clip_edges.append((x1, y1, x2, y2))

        output = subject_polygon.copy()

        # Para cada aresta do polígono de recorte
        for edge in clip_edges:
            if len(output) == 0:
                break

            input_list = output
            output = []
            s = input_list[-1]

            for p in input_list:
                if inside(p, edge):
                    if not inside(s, edge):
                        output.append(compute_intersection(s, p, edge))
                    output.append(p)
                elif inside(s, edge):
                    output.append(compute_intersection(s, p, edge))
                s = p

        return output

    def draw_polygon_clip_demo(self):
        """Demonstração do recorte de polígono"""
        # Polígono sujeito (a ser recortado)
        subject_polygon = [
            (100, 100), (600, 150), (550, 500), (150, 450)
        ]

        # Polígono de recorte
        clip_polygon = [
            (200, 200), (500, 200), (500, 400), (200, 400)
        ]

        # Desenha o polígono de recorte
        for i in range(len(clip_polygon)):
            start = clip_polygon[i]
            end = clip_polygon[(i + 1) % len(clip_polygon)]
            self.bresenham_line(start[0], start[1], end[0], end[1], BLUE, animate=False)

        # Desenha o polígono sujeito
        for i in range(len(subject_polygon)):
            start = subject_polygon[i]
            end = subject_polygon[(i + 1) % len(subject_polygon)]
            self.bresenham_line(start[0], start[1], end[0], end[1], RED, animate=False)

        self.draw_interface()
        pygame.display.flip()
        if self.step_by_step:
            pygame.time.delay(1000)

        # Aplica o recorte
        clipped_polygon = self.sutherland_hodgman_polygon_clip(subject_polygon, clip_polygon)

        if clipped_polygon:
            # Desenha o polígono recortado
            for i in range(len(clipped_polygon)):
                start = clipped_polygon[i]
                end = clipped_polygon[(i + 1) % len(clipped_polygon)]
                self.bresenham_line(start[0], start[1], end[0], end[1], GREEN, animate=False)

                if self.step_by_step:
                    self.draw_interface()
                    pygame.display.flip()
                    pygame.time.delay(300)

    def draw_transformations_demo(self):
        """Demonstração de transformações geométricas"""
        # Define um triângulo
        triangle = [(300, 100), (200, 300), (400, 300)]

        # Desenha o triângulo original
        for i in range(len(triangle)):
            start = triangle[i]
            end = triangle[(i + 1) % len(triangle)]
            self.bresenham_line(start[0], start[1], end[0], end[1], RED, animate=False)

        self.draw_interface()
        pygame.display.flip()
        if self.step_by_step:
            pygame.time.delay(1000)

        # Aplica translação
        translated = [(x + 100, y + 50) for x, y in triangle]
        for i in range(len(translated)):
            start = translated[i]
            end = translated[(i + 1) % len(translated)]
            self.bresenham_line(start[0], start[1], end[0], end[1], GREEN, animate=False)

        self.draw_interface()
        pygame.display.flip()
        if self.step_by_step:
            pygame.time.delay(1000)

        # Aplica rotação (45 graus)
        center_x, center_y = 300, 300
        angle = math.radians(45)
        rotated = []
        for x, y in triangle:
            dx = x - center_x
            dy = y - center_y
            new_x = center_x + dx * math.cos(angle) - dy * math.sin(angle)
            new_y = center_y + dx * math.sin(angle) + dy * math.cos(angle)
            rotated.append((int(new_x), int(new_y)))

        for i in range(len(rotated)):
            start = rotated[i]
            end = rotated[(i + 1) % len(rotated)]
            self.bresenham_line(start[0], start[1], end[0], end[1], BLUE, animate=False)

        self.draw_interface()
        pygame.display.flip()
        if self.step_by_step:
            pygame.time.delay(1000)

        # Aplica escala
        scaled = [
            (int((x - center_x) * 1.5 + center_x), int((y - center_y) * 1.5 + center_y))
            for x, y in triangle
        ]
        for i in range(len(scaled)):
            start = scaled[i]
            end = scaled[(i + 1) % len(scaled)]
            self.bresenham_line(start[0], start[1], end[0], end[1], PURPLE, animate=False)

    def draw_axes(self):
        # Desenha eixos coordenados
        self.bresenham_line(0, HEIGHT // 2, CANVAS_WIDTH, HEIGHT // 2, BLUE, animate=False)
        self.bresenham_line(CANVAS_WIDTH // 2, 0, CANVAS_WIDTH // 2, HEIGHT, BLUE, animate=False)

        # Desenha marcadores nos eixos
        for i in range(-350, 351, 50):
            self.bresenham_line(CANVAS_WIDTH // 2 + i, HEIGHT // 2 - 5, CANVAS_WIDTH // 2 + i, HEIGHT // 2 + 5, BLUE, animate=False)
            self.bresenham_line(CANVAS_WIDTH // 2 - 5, HEIGHT // 2 + i, CANVAS_WIDTH // 2 + 5, HEIGHT // 2 + i, BLUE, animate=False)

    def draw_orthographic_projection(self):
        self.canvas.fill(WHITE)
        self.draw_axes()

        # Desenha um cubo 3D simples
        cube_vertices = [
            (-50, -50, -50), (50, -50, -50), (50, 50, -50), (-50, 50, -50),
            (-50, -50, 50), (50, -50, 50), (50, 50, 50), (-50, 50, 50)
        ]

        # Projeção ortográfica (simplesmente ignora a coordenada z)
        projected_vertices = [(CANVAS_WIDTH // 2 + x, HEIGHT // 2 - y) for x, y, z in cube_vertices]

        # Define as arestas do cubo
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]

        # Desenha as arestas
        for i, edge in enumerate(edges):
            start = projected_vertices[edge[0]]
            end = projected_vertices[edge[1]]
            self.bresenham_line(int(start[0]), int(start[1]), int(end[0]), int(end[1]), BLACK, animate=self.step_by_step)

            if self.step_by_step or i % 2 == 0:
                self.draw_interface()
                pygame.display.flip()
                if self.step_by_step:
                    pygame.time.delay(300)

    def draw_perspective_projection(self):
        self.canvas.fill(WHITE)
        self.draw_axes()

        # Desenha um cubo 3D simples
        cube_vertices = [
            (-50, -50, -50), (50, -50, -50), (50, 50, -50), (-50, 50, -50),
            (-50, -50, 50), (50, -50, 50), (50, 50, 50), (-50, 50, 50)
        ]

        # Parâmetros da projeção em perspectiva
        d = 500  # Distância do observador

        # Função de projeção em perspectiva
        def project(x, y, z):
            factor = d / (d + z)
            return (x * factor, y * factor)

        # Aplica a projeção
        projected_vertices = [
            (CANVAS_WIDTH // 2 + project(x, y, z)[0], HEIGHT // 2 - project(x, y, z)[1])
            for x, y, z in cube_vertices
        ]

        # Define as arestas do cubo
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]

        # Desenha as arestas
        for i, edge in enumerate(edges):
            start = projected_vertices[edge[0]]
            end = projected_vertices[edge[1]]
            self.bresenham_line(int(start[0]), int(start[1]), int(end[0]), int(end[1]), BLACK, animate=self.step_by_step)

            if self.step_by_step or i % 2 == 0:
                self.draw_interface()
                pygame.display.flip()
                if self.step_by_step:
                    pygame.time.delay(300)

    def run_algorithm(self, algorithm_id):
        self.animation_active = True
        self.current_algorithm = algorithm_id
        self.canvas.fill(WHITE)

        if algorithm_id == "bresenham_line":
            self.bresenham_line(100, 100, 600, 500, RED)
            self.bresenham_line(100, 500, 600, 100, BLUE)

        elif algorithm_id == "bresenham_circle":
            self.bresenham_circle(CANVAS_WIDTH // 2, HEIGHT // 2, 200, RED)
            self.bresenham_circle(CANVAS_WIDTH // 2, HEIGHT // 2, 100, BLUE)

        elif algorithm_id == "bezier":
            points = [(100, 100), (300, 500), (500, 100), (600, 500)]
            self.bezier_curve(points, color=BLUE)

        elif algorithm_id == "flood_fill":
            pygame.draw.rect(self.canvas, BLACK, (200, 150, 300, 300), 2)
            self.flood_fill(CANVAS_WIDTH // 2, HEIGHT // 2, WHITE, YELLOW)

        elif algorithm_id == "scanline":
            polygon = [(200, 150), (600, 150), (500, 450), (300, 450)]
            for i in range(len(polygon)):
                pygame.draw.line(self.canvas, BLACK, polygon[i], polygon[(i + 1) % len(polygon)], 2)
            self.scanline_fill(polygon, GREEN)

        elif algorithm_id == "line_clip":
            clip_rect = [200, 150, 300, 300]
            pygame.draw.rect(self.canvas, BLACK, clip_rect, 2)
            lines = [
                (100, 100, 500, 500),
                (300, 50, 300, 550),
                (50, 300, 650, 300),
                (100, 500, 600, 100),
            ]
            for line in lines:
                self.cohen_sutherland_line_clip(
                    *line,
                    clip_rect[0],
                    clip_rect[1],
                    clip_rect[0] + clip_rect[2],
                    clip_rect[1] + clip_rect[3],
                )

        elif algorithm_id == "polygon_clip":
            self.draw_polygon_clip_demo()

        elif algorithm_id == "transformations":
            self.draw_transformations_demo()

        elif algorithm_id == "orthographic":
            self.draw_orthographic_projection()

        elif algorithm_id == "perspective":
            self.draw_perspective_projection()

        self.animation_active = False
        self.draw_interface()
        pygame.display.flip()

    def run(self):
        running = True
        self.draw_interface()
        pygame.display.flip()

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                mouse_pos = pygame.mouse.get_pos()

                for button in self.buttons:
                    button.check_hover(mouse_pos)

                if event.type == pygame.MOUSEBUTTONDOWN:
                    for button in self.buttons:
                        if button.check_click(mouse_pos):
                            if button.algorithm_id == "clear":
                                self.canvas.fill(WHITE)
                                self.current_algorithm = None
                                self.draw_interface()
                                pygame.display.flip()
                            elif button.algorithm_id == "step_by_step":
                                self.step_by_step = not self.step_by_step
                                button.text = "Modo: Passo a Passo" if self.step_by_step else "Modo: Contínuo"
                                self.draw_interface()
                                pygame.display.flip()
                            else:
                                self.run_algorithm(button.algorithm_id)
                            break

            self.clock.tick(60)


if __name__ == "__main__":
    app = GraphicsApp()
    app.run()
    pygame.quit()
    sys.exit()
