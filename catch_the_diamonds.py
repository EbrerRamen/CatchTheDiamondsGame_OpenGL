from OpenGL.GL import *
from OpenGL.GLUT import *
import random

w_height = 800
w_width = 600

# Game variables
y_position = 730
x_position = random.randint(15, 580)
color = (random.random(), random.random(), random.random())
playing = True
game_over = False
score = 0
catcher_x = w_width / 2
diamond_speed = 2

def findzone(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) >= abs(dy):  # zones 0, 3, 4, 7
        if dx >= 0:
            if dy >= 0:
                zone = 0
            else:
                zone = 7
        else:
            if dy >= 0:
                zone = 3
            else:
                zone = 4
    else:  # zones 1, 2, 5, 6
        if dx >= 0:
            if dy >= 0:
                zone = 1
            else:
                zone = 6
        else:
            if dy >= 0:
                zone = 2
            else:
                zone = 5
    return zone

def convertToZone0(zone, x, y):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y

def originalZone(zone, x, y):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y

def draw_line_raw(zone, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    d = 2 * dy - dx
    dNE = 2 * (dy - dx)
    dE = 2 * dy

    x, y = x1, y1

    while x <= x2:
        cx, cy = originalZone(zone, x, y)
        glVertex2f(cx, cy)
        if x == x2 and y == y2:
            break
        x += 1
        if d > 0:
            y += 1
            d += dNE
        else:
            d += dE

def draw_line_8way(x1, y1, x2, y2):
    zone = findzone(x1, y1, x2, y2)
    x1, y1 = convertToZone0(zone, x1, y1)
    x2, y2 = convertToZone0(zone, x2, y2)
    draw_line_raw(zone, x1, y1, x2, y2)

def draw_diamond(x, y, width, height):
    glBegin(GL_POINTS)
    draw_line_8way(x, y + height, x + width, y)
    draw_line_8way(x + width, y, x, y - height)
    draw_line_8way(x, y - height, x - width, y)
    draw_line_8way(x - width, y, x, y + height)
    glEnd()

def draw_left_arrow():
    glBegin(GL_POINTS)
    draw_line_8way(40, 790, 10, 770)
    draw_line_8way(10, 770, 40, 750)
    draw_line_8way(10, 770, 50, 770)
    glEnd()

def draw_play_pause_icon():
    glBegin(GL_POINTS)
    if playing:
        draw_line_8way(290, 750, 290, 790)
        draw_line_8way(310, 750, 310, 790)
    else:
        draw_line_8way(290, 750, 290, 790)
        draw_line_8way(290, 750, 310, 770)
        draw_line_8way(290, 790, 310, 770)
    glEnd()

def draw_cross():
    glBegin(GL_POINTS)
    draw_line_8way(550, 750, 590, 790)
    draw_line_8way(550, 790, 590, 750)
    glEnd()


def draw_catcher(x):
    glBegin(GL_POINTS)

    draw_line_8way(x - 50, 15, x + 50, 15)
    draw_line_8way(x - 40, 1, x - 50, 15)
    draw_line_8way(x + 50, 15, x + 40, 1)
    draw_line_8way(x - 40, 1, x + 40, 1)

    glEnd()

def iterate():
    glViewport(0, 0, w_width, w_height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, w_width, 0.0, w_height, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def has_collided(box1, box2):
    return (box1['x'] < box2['x'] + box2['width'] and
            box1['x'] + box1['width'] > box2['x'] and
            box1['y'] < box2['y'] + box2['height'] and
            box1['y'] + box1['height'] > box2['y'])

def update(value):
    global y_position, x_position, color, score, diamond_speed, playing, game_over
    if playing and not game_over:
        y_position -= diamond_speed
        catcher_box = {'x': catcher_x - 50, 'y': 1, 'width': 100, 'height': 15}
        diamond_box = {'x': x_position - 15, 'y': y_position - 20, 'width': 15 * 2, 'height': 20 * 2}
        if has_collided(catcher_box, diamond_box):
            score += 1
            print(f"Score: {score}")
            y_position = 730
            x_position = random.randint(15, 580)
            color = (random.random(), random.random(), random.random())
            diamond_speed += 0.2
        elif y_position  < -20:
            print(f"Game Over! Score: {score}")
            game_over = True
    glutPostRedisplay()
    glutTimerFunc(10, update, 0)

def keyboard(key, x, y):
    global catcher_x
    if not game_over and playing:
        if key == GLUT_KEY_LEFT and catcher_x > 50:
            catcher_x -= 10
        elif key == GLUT_KEY_RIGHT and catcher_x < 550:
            catcher_x += 10

def mouse(button, state, x, y):
    global playing, y_position, x_position, color, score, game_over, catcher_x, diamond_speed
    if state == GLUT_DOWN:
        y = 800 - y

        if 10 <= x <= 50 and 750 <= y <= 790:
            print("Starting Over!")
            score = 0
            y_position = 730
            x_position = random.randint(15, 580)
            color = (random.random(), random.random(), random.random())
            game_over = False
            playing = True
            diamond_speed = 2
            catcher_x = 250

        elif 290 <= x <= 310 and 750 <= y <= 790:
            playing = not playing

        elif 550 <= x <= 590 and 750 <= y <= 790:
            print(f"Goodbye! Score: {score}")
            glutLeaveMainLoop()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    glColor3f(color[0], color[1], color[2])
    draw_diamond(x_position, y_position, 15, 20)
    glColor3f(0, 1, 1)
    draw_left_arrow()
    glColor3f(1, 0.5, 0)
    draw_play_pause_icon()
    glColor3f(1, 0, 0)
    draw_cross()
    if game_over:
        glColor3f(1, 0, 0)
    else:
        glColor3f(1, 1, 1)
    draw_catcher(catcher_x)
    glFlush()
    glutSwapBuffers()

glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
glutInitWindowSize(w_width, w_height)
glutInitWindowPosition(0, 0)
wind = glutCreateWindow(b"Catch the Diamonds!")
glutDisplayFunc(showScreen)
glutMouseFunc(mouse)
glutSpecialFunc(keyboard)
glutTimerFunc(10, update, 0)

glutMainLoop()
