from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# Camera-related variables
camera_pos = (0, 500, 500)
camera_angle = 0  # Camera rotation angle around the game floor
camera_height_offset = 0  # Camera height adjustment
camera_follow_gun = False  # First-person mode toggle

fovY = 120  # Field of view
GRID_LENGTH = 600  # Length of grid lines
rand_var = 423

# Player-related variables
player_pos = [0, 0, 30]  # Player position [x, y, z]
gun_angle = 0  # Gun rotation angle in degrees
player_speed = 10  # Movement speed

# Game state variables
game_over = False
player_life = 5
game_score = 0
bullets_missed = 0
max_bullets_missed = 10

# Bullet system
bullets = []
bullet_speed = 8

# Enemy system
enemies = []
num_enemies = 5
enemy_speed = 0.5
enemy_size_factor = 1.0
enemy_size_direction = 1

# Cheat mode variables
cheat_mode = False
cheat_vision = False
cheat_rotation_speed = 3

# Animation and timing
frame_count = 0


def initialize_game():
    """Reset all game variables and (re)spawn the enemies.

    This function is called once at startup and again when the player presses R to restart.
    It puts the player back at the center, clears bullets, resets score/lives, and places
    five enemies at random positions on the grid, but not too close to the player.
    """
    global enemies, player_pos, gun_angle, game_over, player_life, game_score, bullets_missed, bullets

    # Clear outcome counters and flags so we start fresh
    game_over = False
    player_life = 5
    game_score = 0
    bullets_missed = 0
    bullets.clear()  # remove any bullets still flying

    # Player begins in the center of the floor, looking along +X (angle 0°)
    player_pos = [0, 0, 30]
    gun_angle = 0

    # Create 5 enemies at random locations on the floor. We avoid spawning
    # them right on top of the player to give a fair start.
    enemies.clear()
    for _ in range(num_enemies):
        x = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        y = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        while abs(x) < 100 and abs(y) < 100:  # keep at least ~100 units away
            x = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
            y = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        enemies.append([x, y, 25])  # store x, y, and a fixed z height for drawing


def draw_player():
    """Draw the player model (torso, head, shoulders, arms, legs, chest plate, and gun).

    We build the body from simple shapes:
    - A green cuboid for the torso (scaled cube)
    - A black sphere for the head
    - Two small skin-colored spheres for shoulders
    - Two skin-colored cylinders for the arms pointing forward (direction the gun fires)
    - Two blue tapered cylinders for legs/boots pointing downwards
    - A shallow gray cylinder as a chest plate
    - The gun: a dark gray cylinder (barrel) plus a small cuboid (handle)

    All of this is drawn in the local player coordinate frame, then rotated by gun_angle.
    """
    if game_over:
        draw_player_lying_down()
        return

    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2])
    glRotatef(gun_angle, 0, 0, 1)

    # -- Torso (green cuboid)
    glPushMatrix()
    glColor3f(0.0, 0.5, 0.0)
    glScalef(30, 18, 45)  # width (x), depth (y), height (z)
    glutSolidCube(1)
    glPopMatrix()

    # -- Head (black sphere)
    glPushMatrix()
    glTranslatef(0, 0, 32)  # above torso
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), 10, 12, 12)
    glPopMatrix()

    # -- Shoulder spheres and arms (skin + cylinders forward along +x)
    shoulder_height = 20
    shoulder_offset_y = 12
    arm_len = 35
    arm_radius = 4

    for side in (-1, 1):  # left (-1) and right (+1)
        glPushMatrix()
        glTranslatef(0, side * shoulder_offset_y, shoulder_height)
        # shoulder
        glColor3f(0.93, 0.82, 0.72)
        gluSphere(gluNewQuadric(), 6, 10, 10)
        # arm cylinder pointing forward (along +x)
        glRotatef(90, 0, 1, 0)
        glColor3f(0.95, 0.85, 0.75)
        gluCylinder(gluNewQuadric(), arm_radius, arm_radius, arm_len, 10, 1)
        glPopMatrix()

    # -- Legs/boots (blue tapered cylinders pointing downward)
    leg_z = -20
    leg_offset_y = 6
    glColor3f(0.15, 0.2, 1.0)
    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(-2, side * leg_offset_y, leg_z)
        glRotatef(180, 1, 0, 0)  # point downward
        gluCylinder(gluNewQuadric(), 6, 2, 22, 10, 1)
        glPopMatrix()

    # -- Chest plate (light gray shallow cylinder on the front)
    glPushMatrix()
    glTranslatef(17, 0, 8)  # front face of torso
    glRotatef(90, 0, 1, 0)  # orient along x
    glColor3f(0.75, 0.75, 0.75)
    gluCylinder(gluNewQuadric(), 6, 6, 2, 10, 1)
    glPopMatrix()

    # -- Gun barrel (dark gray cylinder in front of the player)
    glPushMatrix()
    glTranslatef(20, 0, 12)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.3, 0.3, 0.3)
    gluCylinder(gluNewQuadric(), 3, 3, 30, 10, 8)
    glPopMatrix()

    # -- Gun handle (cuboid under the barrel)
    glPushMatrix()
    glTranslatef(15, 0, 6)
    glColor3f(0.2, 0.2, 0.2)
    glScalef(8, 4, 10)
    glutSolidCube(1)
    glPopMatrix()

    glPopMatrix()


def draw_player_lying_down():
    """Draw the player lying down when game is over"""
    glPushMatrix()

    # Move to player position
    glTranslatef(player_pos[0], player_pos[1], 5)  # Lower z position

    # Rotate to lie down
    glRotatef(90, 0, 1, 0)
    glRotatef(gun_angle, 0, 0, 1)

    # Draw player body lying down
    glColor3f(0.8, 0.6, 0.4)
    glScalef(1, 1, 0.3)  # Flatten the player
    gluSphere(gluNewQuadric(), 15, 10, 10)

    glPopMatrix()


def draw_enemies():
    """Draw all enemies using two spheres each with shrinking/expanding animation"""
    global enemy_size_factor, enemy_size_direction

    # Update enemy size animation
    enemy_size_factor += enemy_size_direction * 0.02
    if enemy_size_factor > 1.3:
        enemy_size_direction = -1
    elif enemy_size_factor < 0.7:
        enemy_size_direction = 1

    for enemy in enemies:
        glPushMatrix()

        # Move to enemy position
        glTranslatef(enemy[0], enemy[1], enemy[2])

        # Draw main enemy body (larger sphere)
        glColor3f(1.0, 0.2, 0.2)  # Red color for enemies
        gluSphere(gluNewQuadric(), 20 * enemy_size_factor, 10, 10)

        # Draw enemy head (smaller sphere on top)
        glPushMatrix()
        glTranslatef(0, 0, 25 * enemy_size_factor)
        glColor3f(0.8, 0.1, 0.1)  # Darker red for head
        gluSphere(gluNewQuadric(), 12 * enemy_size_factor, 8, 8)
        glPopMatrix()

        glPopMatrix()


def update_enemies():
    """Update enemy positions to move towards the player"""
    if game_over:
        return

    for enemy in enemies:
        # Calculate direction towards player
        dx = player_pos[0] - enemy[0]
        dy = player_pos[1] - enemy[1]

        # Normalize direction
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 0:
            dx /= distance
            dy /= distance

            # Move enemy towards player
            enemy[0] += dx * enemy_speed
            enemy[1] += dy * enemy_speed


def spawn_enemy():
    """Spawn a new enemy at a random position"""
    x = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
    y = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)

    # Make sure enemy doesn't spawn too close to player
    while abs(x - player_pos[0]) < 100 and abs(y - player_pos[1]) < 100:
        x = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        y = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)

    return [x, y, 25]


def draw_grid():
    tile = 60
    start = -GRID_LENGTH
    end = GRID_LENGTH

    for x in range(start, end, tile):
        for y in range(start, end, tile):
            ix = (x - start) // tile
            iy = (y - start) // tile
            glColor3f(1.0, 1.0, 1.0) if ((ix + iy) % 2 == 0) else glColor3f(0.7, 0.5, 0.95)
            glBegin(GL_QUADS)
            glVertex3f(x, y, 0)
            glVertex3f(x + tile, y, 0)
            glVertex3f(x + tile, y + tile, 0)
            glVertex3f(x, y + tile, 0)
            glEnd()

    wall_height = 100

    glColor3f(0.1, 0.3, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, wall_height)
    glEnd()

    glColor3f(0.2, 0.9, 0.2)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, wall_height)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, wall_height)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glEnd()

    glColor3f(0.0, 1.0, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, wall_height)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glEnd()

    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, wall_height)
    glEnd()


def draw_bullets():
    """Draw all active bullets as cubes"""
    glColor3f(1.0, 1.0, 0.0)  # Yellow color for bullets

    for bullet in bullets:
        glPushMatrix()
        glTranslatef(bullet[0], bullet[1], bullet[2])
        glutSolidCube(4)  # Small cube for bullet
        glPopMatrix()


def update_bullets():
    """Update bullet positions and remove bullets that are out of bounds"""
    global bullets_missed

    bullets_to_remove = []

    for i, bullet in enumerate(bullets):
        # Move bullet forward based on its direction
        bullet[0] += bullet[3] * bullet_speed  # dx
        bullet[1] += bullet[4] * bullet_speed  # dy

        # Check if bullet is out of bounds
        if (abs(bullet[0]) > GRID_LENGTH or abs(bullet[1]) > GRID_LENGTH or
                bullet[2] < 0 or bullet[2] > 200):
            bullets_to_remove.append(i)
            bullets_missed += 1

    # Remove bullets that are out of bounds (in reverse order to maintain indices)
    for i in reversed(bullets_to_remove):
        bullets.pop(i)


def fire_bullet():
    """Create a new bullet at the player's gun position"""
    if game_over:
        return

    # Calculate bullet direction based on gun angle
    angle_rad = math.radians(gun_angle)
    dx = math.cos(angle_rad)
    dy = math.sin(angle_rad)

    # Create bullet at gun tip position
    gun_tip_x = player_pos[0] + 40 * dx  # 40 units in front of player
    gun_tip_y = player_pos[1] + 40 * dy
    gun_tip_z = player_pos[2]

    # Add bullet to list [x, y, z, dx, dy]
    bullets.append([gun_tip_x, gun_tip_y, gun_tip_z, dx, dy])


def check_collisions():
    """Check for bullet-enemy and player-enemy collisions"""
    global game_score, player_life, game_over

    # Check bullet-enemy collisions
    bullets_to_remove = []
    enemies_to_respawn = []

    for i, bullet in enumerate(bullets):
        for j, enemy in enumerate(enemies):
            # Calculate distance between bullet and enemy
            dx = bullet[0] - enemy[0]
            dy = bullet[1] - enemy[1]
            dz = bullet[2] - enemy[2]
            distance = math.sqrt(dx * dx + dy * dy + dz * dz)

            if distance < 25:  # Hit detected
                bullets_to_remove.append(i)
                enemies_to_respawn.append(j)
                game_score += 1
                break

    # Remove hit bullets and respawn enemies
    for i in reversed(bullets_to_remove):
        if i < len(bullets):
            bullets.pop(i)

    for j in enemies_to_respawn:
        enemies[j] = spawn_enemy()

    # Check player-enemy collisions
    for enemy in enemies:
        dx = player_pos[0] - enemy[0]
        dy = player_pos[1] - enemy[1]
        dz = player_pos[2] - enemy[2]
        distance = math.sqrt(dx * dx + dy * dy + dz * dz)

        if distance < 35:  # Player hit by enemy
            player_life -= 1
            # Move enemy away after hit
            enemy[0] = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
            enemy[1] = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
            break

    # Check game over conditions
    if player_life <= 0 or bullets_missed >= max_bullets_missed:
        game_over = True


def handle_cheat_mode():
    """Cheat mode: auto-aim to the nearest enemy and fire only at that target"""
    global gun_angle, frame_count

    if not cheat_mode or game_over:
        return

    # 1) Find the nearest enemy (by horizontal distance on the floor)
    nearest = None
    nearest_dist = float('inf')
    for enemy in enemies:
        dx = enemy[0] - player_pos[0]
        dy = enemy[1] - player_pos[1]
        dist = math.hypot(dx, dy)
        if dist < nearest_dist:
            nearest_dist = dist
            nearest = enemy

    if nearest is None:
        return

    # 2) Compute the target angle from player to that enemy (degrees in [0,360))
    target_angle = math.degrees(math.atan2(nearest[1] - player_pos[1], nearest[0] - player_pos[0]))
    if target_angle < 0:
        target_angle += 360

    # 3) Rotate the gun gradually toward the target (keeps the auto-rotation feel)
    diff = target_angle - gun_angle
    if diff > 180:
        diff -= 360
    if diff < -180:
        diff += 360

    step = cheat_rotation_speed
    if diff > step:
        gun_angle += step
    elif diff < -step:
        gun_angle -= step
    else:
        gun_angle = target_angle

    # normalize gun angle
    if gun_angle >= 360:
        gun_angle -= 360
    if gun_angle < 0:
        gun_angle += 360

    # 4) Fire only when aiming closely at the chosen target
    frame_count += 1
    aim_threshold_deg = 5  # how precise the aim must be
    if abs(diff) < aim_threshold_deg and frame_count % 10 == 0:
        fire_bullet()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(0, 0, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    global player_pos, gun_angle, cheat_mode, cheat_vision

    if game_over and key != b'r':
        return  # Only allow restart when game is over

    # Move forward (W key)
    if key == b'w':
        angle_rad = math.radians(gun_angle)
        new_x = player_pos[0] + player_speed * math.cos(angle_rad)
        new_y = player_pos[1] + player_speed * math.sin(angle_rad)

        # Check boundaries
        if abs(new_x) < GRID_LENGTH - 30 and abs(new_y) < GRID_LENGTH - 30:
            player_pos[0] = new_x
            player_pos[1] = new_y

    # Move backward (S key)
    if key == b's':
        angle_rad = math.radians(gun_angle)
        new_x = player_pos[0] - player_speed * math.cos(angle_rad)
        new_y = player_pos[1] - player_speed * math.sin(angle_rad)

        # Check boundaries
        if abs(new_x) < GRID_LENGTH - 30 and abs(new_y) < GRID_LENGTH - 30:
            player_pos[0] = new_x
            player_pos[1] = new_y

    # Rotate gun left (A key)
    if key == b'a':
        gun_angle += 5  # Rotate left
        if gun_angle >= 360:
            gun_angle -= 360

    # Rotate gun right (D key)
    if key == b'd':
        gun_angle -= 5  # Rotate right
        if gun_angle < 0:
            gun_angle += 360

    # Toggle cheat mode (C key)
    if key == b'c':
        cheat_mode = not cheat_mode

    # Toggle cheat vision (V key)
    if key == b'v':
        if cheat_mode:  # Only works in cheat mode
            cheat_vision = not cheat_vision

    # Reset the game if R key is pressed
    if key == b'r':
        if game_over:
            initialize_game()


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global camera_pos, camera_angle, camera_height_offset

    # Move camera up (UP arrow key)
    if key == GLUT_KEY_UP:
        camera_height_offset += 20

    # Move camera down (DOWN arrow key)
    if key == GLUT_KEY_DOWN:
        camera_height_offset -= 20
        if camera_height_offset < -400:  # Prevent camera from going too low
            camera_height_offset = -400

    # Rotate camera left (LEFT arrow key)
    if key == GLUT_KEY_LEFT:
        camera_angle += 5

    # Rotate camera right (RIGHT arrow key)
    if key == GLUT_KEY_RIGHT:
        camera_angle -= 5

    # Update camera position based on angle and height
    if not camera_follow_gun:
        # Third-person camera that rotates around the center
        radius = 500
        angle_rad = math.radians(camera_angle)
        camera_x = radius * math.cos(angle_rad)
        camera_y = radius * math.sin(angle_rad)
        camera_z = 500 + camera_height_offset
        camera_pos = (camera_x, camera_y, camera_z)


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    global camera_follow_gun, camera_pos

    # Left mouse button fires a bullet
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        fire_bullet()

    # Right mouse button toggles camera tracking mode
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        camera_follow_gun = not camera_follow_gun

        if camera_follow_gun:
            # Switch to first-person mode
            update_first_person_camera()
        else:
            # Switch back to third-person mode
            radius = 500
            angle_rad = math.radians(camera_angle)
            camera_x = radius * math.cos(angle_rad)
            camera_y = radius * math.sin(angle_rad)
            camera_z = 500 + camera_height_offset
            camera_pos = (camera_x, camera_y, camera_z)


def update_first_person_camera():
    """Update camera for first-person: eye at head height, slightly IN FRONT of the face"""
    global camera_pos

    if camera_follow_gun:
        # Head is centered ~32 units above player base; put eyes around there
        eye_height = 32
        # Put the camera just in front of the head so it never clips into the head/torso
        forward_offset = 12
        if cheat_vision and cheat_mode:
            forward_offset = 16  # a bit farther forward when cheat-vision is on

        angle_rad = math.radians(gun_angle)
        camera_x = player_pos[0] + forward_offset * math.cos(angle_rad)
        camera_y = player_pos[1] + forward_offset * math.sin(angle_rad)
        camera_z = player_pos[2] + eye_height

        camera_pos = (camera_x, camera_y, camera_z)


def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(fovY, 1.25, 0.1, 1500)  # Think why aspect ration is 1.25?
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    # Extract camera position and look-at target
    x, y, z = camera_pos

    if camera_follow_gun:
        # First-person camera - look in gun direction with a stable target above ground
        angle_rad = math.radians(gun_angle)
        look_distance = 120
        target_x = player_pos[0] + look_distance * math.cos(angle_rad)
        target_y = player_pos[1] + look_distance * math.sin(angle_rad)
        target_z = player_pos[2] + 30  # slightly above torso to avoid ground lock

        gluLookAt(x, y, z,  # Camera position
                  target_x, target_y, target_z,  # Look-at target
                  0, 0, 1)  # Up vector (z-axis)
    else:
        # Third-person camera - look at center/player
        gluLookAt(x, y, z,  # Camera position
                  player_pos[0], player_pos[1], player_pos[2],  # Look-at target
                  0, 0, 1)  # Up vector (z-axis)


def idle():
    """
    Idle function that runs continuously:
    - Updates game logic and triggers screen redraw for real-time updates.
    """
    # Update game logic
    update_enemies()
    update_bullets()
    check_collisions()
    handle_cheat_mode()

    # Update first-person camera if needed
    if camera_follow_gun:
        update_first_person_camera()

    # Ensure the screen updates with the latest changes
    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, 1000, 800)  # Set viewport size

    setupCamera()  # Configure camera perspective

    # Draw the game world
    draw_grid()  # Draw the floor and walls
    draw_player()  # Draw the player
    draw_enemies()  # Draw all enemies
    draw_bullets()  # Draw all bullets

    # Display game info text at a fixed screen position
    draw_text(10, 770, f"Life: {player_life}")
    draw_text(10, 740, f"Score: {game_score}")
    draw_text(10, 710, f"Bullets Missed: {bullets_missed}/{max_bullets_missed}")

    if cheat_mode:
        draw_text(10, 680, "CHEAT MODE: ON")
        if cheat_vision:
            draw_text(10, 650, "CHEAT VISION: ON")

    if camera_follow_gun:
        draw_text(10, 620, "Camera: First Person")
    else:
        draw_text(10, 620, "Camera: Third Person")

    if game_over:
        draw_text(400, 400, "GAME OVER!")
        draw_text(350, 370, "Press R to Restart")
        if player_life <= 0:
            draw_text(350, 340, "You ran out of life!")
        else:
            draw_text(350, 340, "You missed too many bullets!")

    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()


# Main function to set up OpenGL window and loop
def main():
    # Initialize the game
    initialize_game()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(1000, 800)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"Bullet Frenzy - 3D Game")  # Create the window

    # Enable depth testing for 3D rendering
    glEnable(GL_DEPTH_TEST)

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop


if __name__ == "__main__":
    main()
