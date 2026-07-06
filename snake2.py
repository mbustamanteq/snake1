# snake.py  —  funciona en a-Shell (iOS)
# No necesita instalar nada extra
# Ejecutar:  python snake.py

import curses
import random
import time

# ──────────────────────────────────────────────
#  CONFIGURACIÓN
# ──────────────────────────────────────────────
VELOCIDAD = 0.08 # segundos por tick (sube el número para ir más lento)

ARRIBA    = (-1,  0)
ABAJO     = ( 1,  0)
IZQUIERDA = ( 0, -1)
DERECHA   = ( 0,  1)

OPUESTAS = {
    ARRIBA: ABAJO,
    ABAJO: ARRIBA,
    IZQUIERDA: DERECHA,
    DERECHA: IZQUIERDA,
}

# En iOS la pantalla es pequeña, usamos caracteres simples
CHAR_CABEZA  = 'O'
CHAR_CUERPO  = 'o'
CHAR_COMIDA  = '*'


# ──────────────────────────────────────────────
#  LÓGICA
# ──────────────────────────────────────────────
def nueva_comida(cuerpo, alto, ancho):
    """Elige una posición libre al azar dentro del tablero."""
    while True:
        pos = (random.randint(1, alto - 2),
               random.randint(1, ancho - 2))
        if pos not in cuerpo:
            return pos


def mover(cuerpo, direccion, comida, alto, ancho):
    """
    Mueve la serpiente un paso en 'direccion'.
    Retorna: (nuevo_cuerpo, nueva_comida, vivo)
      - vivo=False si chocó con pared o consigo misma
    """
    df, dc = direccion
    nf = cuerpo[0][0] + df
    nc = cuerpo[0][1] + dc

    # Chocó con la pared
    if nf <= 0 or nf >= alto - 1 or nc <= 0 or nc >= ancho - 1:
        return cuerpo, comida, False

    # Chocó consigo misma (ignoramos la cola: va a desaparecer)
    if (nf, nc) in cuerpo[:-1]:
        return cuerpo, comida, False

    nuevo = [(nf, nc)] + cuerpo   # nueva cabeza al frente

    if (nf, nc) == comida:
        # Comió: no borramos la cola → la serpiente crece
        return nuevo, nueva_comida(nuevo, alto, ancho), True
    else:
        # No comió: borramos la cola → longitud igual
        return nuevo[:-1], comida, True


# ──────────────────────────────────────────────
#  DIBUJO
# ──────────────────────────────────────────────
def dibujar(win, cuerpo, comida, puntaje, alto, ancho):
    win.erase()    # borrar pantalla anterior
    win.border()   # dibujar marco

    # Puntaje arriba
    try:
        win.addstr(0, 2, f' Pts: {puntaje} ',
                   curses.color_pair(4) | curses.A_BOLD)
    except curses.error:
        pass

    # Instrucciones abajo
    try:
        win.addstr(alto - 1, 1, ' wasd=mover  q=salir ',
                   curses.color_pair(4))
    except curses.error:
        pass

    # Comida
    f, c = comida
    try:
        win.addch(f, c, ord(CHAR_COMIDA),
                  curses.color_pair(2) | curses.A_BOLD)
    except curses.error:
        pass

    # Serpiente
    for i, (f, c) in enumerate(cuerpo):
        try:
            if i == 0:
                win.addch(f, c, ord(CHAR_CABEZA),
                          curses.color_pair(3) | curses.A_BOLD)
            else:
                win.addch(f, c, ord(CHAR_CUERPO),
                          curses.color_pair(1))
        except curses.error:
            pass

    win.refresh()


def mensaje(win, lineas, alto, ancho):
    """Muestra texto centrado en pantalla."""
    win.erase()
    win.border()
    inicio = alto // 2 - len(lineas) // 2
    for i, linea in enumerate(lineas):
        f = inicio + i
        c = max(1, ancho // 2 - len(linea) // 2)
        if 0 < f < alto - 1:
            try:
                win.addstr(f, c, linea,
                           curses.color_pair(4) | curses.A_BOLD)
            except curses.error:
                pass
    win.refresh()


# ──────────────────────────────────────────────
#  BUCLE PRINCIPAL
# ──────────────────────────────────────────────
def jugar(stdscr):
    # Configurar curses
    curses.curs_set(0)       # ocultar cursor
    stdscr.keypad(True)      # habilitar flechas
    curses.start_color()
    curses.use_default_colors()

    # Colores: init_pair(N, texto, fondo)  -1 = color por defecto
    curses.init_pair(1, curses.COLOR_GREEN,  -1)  # cuerpo
    curses.init_pair(2, curses.COLOR_RED,    -1)  # comida
    curses.init_pair(3, curses.COLOR_YELLOW, -1)  # cabeza
    curses.init_pair(4, curses.COLOR_WHITE,  -1)  # texto

    alto, ancho = stdscr.getmaxyx()

    # ── Pantalla de inicio ──────────────────────
    stdscr.nodelay(False)   # esperar tecla (bloqueante)
    mensaje(stdscr, [
        " S N A K E ",
        "",
        " w = arriba",
        " s = abajo ",
        " a = izq   ",
        " d = der   ",
        "",
        " q = salir ",
        "",
        "Pulsa cualquier",
        "    tecla...   ",
    ], alto, ancho)
    stdscr.getch()
    stdscr.nodelay(True)    # modo no-bloqueante para el juego

    # ── Bucle de partidas ───────────────────────
    while True:
        # Estado inicial
        cf = alto // 2
        cc = ancho // 2
        cuerpo    = [(cf, cc), (cf, cc - 1), (cf, cc - 2)]
        direccion = DERECHA
        next_dir  = DERECHA
        comida    = nueva_comida(cuerpo, alto, ancho)
        puntaje   = 0
        longitud_anterior = len(cuerpo)

        # ── Bucle de un juego ───────────────────
        vivo = True
        while vivo:
            tick_inicio = time.time()

            # Leer tecla (no bloquea)
            tecla = stdscr.getch()

            # Mapa de teclas → dirección
            mapa = {
                ord('w'): ARRIBA,   ord('W'): ARRIBA,
                ord('s'): ABAJO,    ord('S'): ABAJO,
                ord('a'): IZQUIERDA,ord('A'): IZQUIERDA,
                ord('d'): DERECHA,  ord('D'): DERECHA,
                curses.KEY_UP:    ARRIBA,
                curses.KEY_DOWN:  ABAJO,
                curses.KEY_LEFT:  IZQUIERDA,
                curses.KEY_RIGHT: DERECHA,
            }

            if tecla in (ord('q'), ord('Q')):
                return   # salir del programa

            if tecla in mapa:
                nueva = mapa[tecla]
                # No permitir dar media vuelta
                if nueva != OPUESTAS.get(direccion):
                    next_dir = nueva

            # Mover
            direccion = next_dir
            cuerpo, comida, vivo = mover(
                cuerpo, direccion, comida, alto, ancho)

            # Sumar puntos cuando la serpiente crece
            if len(cuerpo) > longitud_anterior:
                puntaje += 10
                longitud_anterior = len(cuerpo)

            if vivo:
                dibujar(stdscr, cuerpo, comida, puntaje, alto, ancho)

            # Esperar el resto del tick
            espera = VELOCIDAD - (time.time() - tick_inicio)
            if espera > 0:
                time.sleep(espera)

        # ── Game Over ───────────────────────────
        mensaje(stdscr, [
            " GAME OVER ",
            "",
            f" Pts: {puntaje} ",
            "",
            " ENTER = otra vez",
            "   q   = salir   ",
        ], alto, ancho)

        stdscr.nodelay(False)
        while True:
            t = stdscr.getch()
            if t in (ord('q'), ord('Q')):
                return
            if t in (ord('\n'), ord('\r'), ord(' '),
                     curses.KEY_ENTER):
                break
        stdscr.nodelay(True)
        # → vuelve al inicio del while True = nueva partida


# ──────────────────────────────────────────────
#  ENTRADA
# ──────────────────────────────────────────────
if __name__ == '__main__':
    # curses.wrapper() inicializa curses y restaura
    # la terminal automáticamente al salir
    curses.wrapper(jugar)