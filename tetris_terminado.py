import pygame
import random

# --- CONFIGURACIÓN GENERAL ---
COLOR_FONDO = (20, 20, 30)
COLOR_GRID = (40, 40, 50)
COLOR_TEXTO = (255, 255, 255)
COLOR_UI = (50, 50, 70)

COLORES = [
    (0, 0, 0),
    (120, 37, 179), # 1: T (Morado)
    (100, 179, 37), # 2: S (Verde)
    (220, 37, 63),  # 3: Z (Rojo)
    (220, 179, 37), # 4: O (Amarillo)
    (37, 220, 220), # 5: I (Cyan)
    (62, 37, 220),  # 6: J (Azul)
    (220, 100, 37)  # 7: L (Naranja)
]

# --- DIMENSIONES CORREGIDAS (UI FIX) ---
# Aumentamos el ancho de 500 a 650 para que quepa el texto del panel derecho
ANCHO_PANTALLA = 650  
ALTO_PANTALLA = 600
TAMANO_BLOQUE = 30
ANCHO_JUEGO = 10
ALTO_JUEGO = 20

# Calculamos el margen para que el TABLERO quede visualmente equilibrado
# (No centrado perfecto en ventana, sino desplazado a la izquierda para dejar sitio al panel)
ancho_tablero_px = ANCHO_JUEGO * TAMANO_BLOQUE
MARGEN_IZQ = (ANCHO_PANTALLA - ancho_tablero_px) // 2 - 80 # Desplazamos -80 a la izq
MARGEN_SUP = (ALTO_PANTALLA - (ALTO_JUEGO * TAMANO_BLOQUE)) // 2

class Tetromino:
    """Clase Pieza: Define formas y rotaciones"""
    x = 0
    y = 0
    
    figuras = [
        [[1, 5, 9, 13], [4, 5, 6, 7]],  # I
        [[4, 5, 9, 10], [2, 6, 5, 9]],  # Z
        [[6, 7, 9, 10], [1, 5, 6, 10]], # S
        [[1, 2, 5, 9], [0, 4, 5, 6], [1, 5, 9, 8], [4, 5, 6, 10]], # J
        [[1, 2, 6, 10], [5, 6, 7, 9], [2, 6, 10, 11], [3, 5, 6, 7]], # L
        [[1, 4, 5, 6], [1, 4, 5, 9], [4, 5, 6, 9], [1, 5, 6, 9]],  # T
        [[1, 2, 5, 6]],  # O
    ]

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tipo = random.randint(0, len(self.figuras) - 1)
        self.color = random.randint(1, len(COLORES) - 1)
        self.rotacion = 0

    def imagen(self):
        return self.figuras[self.tipo][self.rotacion]

    def rotar(self):
        self.rotacion = (self.rotacion + 1) % len(self.figuras[self.tipo])

class Tetris:
    """Clase Controlador: Maneja el estado del juego"""
    def __init__(self, alto, ancho, extremo=False):
        self.alto = alto
        self.ancho = ancho
        self.campo = []
        self.score = 0
        self.estado = "start"
        self.nivel = 1
        self.lineas_totales = 0
        self.extremo = extremo
        
        for i in range(alto):
            linea = [0] * ancho
            self.campo.append(linea)
            
        self.figura = None
        self.siguiente_figura = Tetromino(3, 0)
        self.nueva_figura()

    def nueva_figura(self):
        self.figura = self.siguiente_figura
        self.figura.x = 3
        self.figura.y = 0
        self.siguiente_figura = Tetromino(3, 0) 

    def colisiona(self):
        interseccion = False
        for i in range(4):
            for j in range(4):
                if i * 4 + j in self.figura.imagen():
                    if i + self.figura.y > self.alto - 1 or \
                       j + self.figura.x > self.ancho - 1 or \
                       j + self.figura.x < 0 or \
                       self.campo[i + self.figura.y][j + self.figura.x] > 0:
                        interseccion = True
        return interseccion

    def congelar(self):
        for i in range(4):
            for j in range(4):
                if i * 4 + j in self.figura.imagen():
                    self.campo[i + self.figura.y][j + self.figura.x] = self.figura.color
        self.eliminar_lineas()
        self.nueva_figura()
        if self.colisiona():
            self.estado = "gameover"

    def eliminar_lineas(self):
        lineas = 0
        for i in range(1, self.alto):
            ceros = 0
            for j in range(self.ancho):
                if self.campo[i][j] == 0:
                    ceros += 1
            if ceros == 0:
                lineas += 1
                for i1 in range(i, 1, -1):
                    for j in range(self.ancho):
                        self.campo[i1][j] = self.campo[i1 - 1][j]
        
        puntajes = [0, 100, 300, 500, 800]
        self.score += puntajes[lineas] * self.nivel
        self.lineas_totales += lineas
        self.nivel = 1 + (self.lineas_totales // 5) 

    def ir_espacio(self):
        while not self.colisiona():
            self.figura.y += 1
        self.figura.y -= 1
        self.congelar()

    def ir_abajo(self):
        self.figura.y += 1
        if self.colisiona():
            self.figura.y -= 1
            self.congelar()

    def ir_lado(self, dx):
        old_x = self.figura.x
        self.figura.x += dx
        if self.colisiona():
            self.figura.x = old_x

    def rotar_figura(self):
        old_rot = self.figura.rotacion
        self.figura.rotar()
        if self.colisiona():
            self.figura.rotacion = old_rot

# --- FUNCIÓN PRINCIPAL ---
def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
    pygame.display.set_caption("Tetris POO - Entrega Final v3")
    clock = pygame.time.Clock()
    game = Tetris(ALTO_JUEGO, ANCHO_JUEGO)
    
    font = pygame.font.SysFont('Consolas', 25, bold=True)
    font_grande = pygame.font.SysFont('Consolas', 45, bold=True)
    
    contador = 0
    presionando_abajo = False
    
    corriendo = True
    while corriendo:
        if game.figura is None:
            game.nueva_figura()
            
        contador += 1
        if contador > 100000: contador = 0

        velocidad_base = max(3, 30 - (game.nivel * 3))
        if game.extremo:
            velocidad_caida = max(1, velocidad_base // 3)
        else:
            velocidad_caida = velocidad_base
        
        if contador % velocidad_caida == 0 or presionando_abajo:
            if game.estado == "jugando":
                game.ir_abajo()

        # --- EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                corriendo = False
            if event.type == pygame.KEYDOWN:
                if game.estado == "jugando":
                    if event.key == pygame.K_UP: game.rotar_figura()
                    if event.key == pygame.K_DOWN: presionando_abajo = True
                    if event.key == pygame.K_LEFT: game.ir_lado(-1)
                    if event.key == pygame.K_RIGHT: game.ir_lado(1)
                    if event.key == pygame.K_SPACE: game.ir_espacio()
                
                if event.key == pygame.K_ESCAPE:
                    game.__init__(ALTO_JUEGO, ANCHO_JUEGO)
                    game.estado = "start"
                    
                if event.key == pygame.K_RETURN and (game.estado == "start" or game.estado == "gameover"):
                    game.__init__(ALTO_JUEGO, ANCHO_JUEGO, extremo=False)
                    game.estado = "jugando"
                
                if event.key == pygame.K_e and (game.estado == "start" or game.estado == "gameover"):
                    game.__init__(ALTO_JUEGO, ANCHO_JUEGO, extremo=True)
                    game.estado = "jugando"

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN: presionando_abajo = False

        # --- DIBUJADO ---
        pantalla.fill(COLOR_FONDO)

        # 1. Dibujar Tablero
        for i in range(game.alto):
            for j in range(game.ancho):
                rect_x = MARGEN_IZQ + j * TAMANO_BLOQUE
                rect_y = MARGEN_SUP + i * TAMANO_BLOQUE
                pygame.draw.rect(pantalla, COLOR_GRID, [rect_x, rect_y, TAMANO_BLOQUE, TAMANO_BLOQUE], 1)
                if game.campo[i][j] > 0:
                    pygame.draw.rect(pantalla, COLORES[game.campo[i][j]], 
                                     [rect_x + 1, rect_y + 1, TAMANO_BLOQUE - 2, TAMANO_BLOQUE - 2])

        # 2. Dibujar Pieza Actual
        if game.estado == "jugando" or game.estado == "gameover":
            if game.figura is not None:
                for i in range(4):
                    for j in range(4):
                        if i * 4 + j in game.figura.imagen():
                            pixel_x = MARGEN_IZQ + (j + game.figura.x) * TAMANO_BLOQUE
                            pixel_y = MARGEN_SUP + (i + game.figura.y) * TAMANO_BLOQUE
                            pygame.draw.rect(pantalla, COLORES[game.figura.color], 
                                             [pixel_x + 1, pixel_y + 1, TAMANO_BLOQUE - 2, TAMANO_BLOQUE - 2])

        # 3. Panel Lateral (UI) - AHORA TIENE ESPACIO DE SOBRA
        panel_x = MARGEN_IZQ + (ANCHO_JUEGO * TAMANO_BLOQUE) + 20
        
        texto_score = font.render(f"PUNTOS: {game.score}", True, COLOR_TEXTO)
        texto_nivel = font.render(f"NIVEL: {game.nivel}", True, COLOR_TEXTO)
        
        if game.extremo:
            texto_modo = font.render("MODO: EXTREMO", True, (255, 50, 50))
        else:
            texto_modo = font.render("MODO: NORMAL", True, (50, 255, 50))
            
        texto_sig = font.render("SIGUIENTE:", True, COLOR_TEXTO)
        
        pantalla.blit(texto_score, [panel_x, 50])
        pantalla.blit(texto_nivel, [panel_x, 90])
        pantalla.blit(texto_modo, [panel_x, 130])
        pantalla.blit(texto_sig, [panel_x, 180])

        if game.siguiente_figura:
            for i in range(4):
                for j in range(4):
                    if i * 4 + j in game.siguiente_figura.imagen():
                        px = panel_x + 20 + j * 20
                        py = 220 + i * 20
                        pygame.draw.rect(pantalla, COLORES[game.siguiente_figura.color], [px, py, 18, 18])

        # CENTRADO DE TEXTOS SOBRE EL TABLERO
        centro_grid_x = MARGEN_IZQ + (ANCHO_JUEGO * TAMANO_BLOQUE) // 2

        if game.estado == "gameover":
            rect_overlay = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA))
            rect_overlay.set_alpha(200)
            rect_overlay.fill((0,0,0))
            pantalla.blit(rect_overlay, (0,0))
            
            msg1 = font_grande.render("GAME OVER", True, (255, 50, 50))
            msg2 = font.render("ENTER: Jugar Normal", True, COLOR_TEXTO)
            msg3 = font.render("E: Jugar Extremo", True, (255, 100, 100))
            
            pantalla.blit(msg1, (centro_grid_x - msg1.get_width()//2, ALTO_PANTALLA//2 - 50))
            pantalla.blit(msg2, (centro_grid_x - msg2.get_width()//2, ALTO_PANTALLA//2 + 20))
            pantalla.blit(msg3, (centro_grid_x - msg3.get_width()//2, ALTO_PANTALLA//2 + 50))

        if game.estado == "start":
            msg_inicio = font_grande.render("TETRIS POO", True, (50, 255, 50))
            msg_instr = font.render("ENTER: Iniciar Normal", True, COLOR_TEXTO)
            msg_instr2 = font.render("E: Iniciar Extremo", True, (255, 100, 100))
            
            pantalla.blit(msg_inicio, (centro_grid_x - msg_inicio.get_width()//2, ALTO_PANTALLA//2 - 50))
            pantalla.blit(msg_instr, (centro_grid_x - msg_instr.get_width()//2, ALTO_PANTALLA//2 + 20))
            pantalla.blit(msg_instr2, (centro_grid_x - msg_instr2.get_width()//2, ALTO_PANTALLA//2 + 50))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

if __name__ == "__main__":
    main()