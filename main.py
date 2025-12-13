
import pygame
import sys
import random
import os

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BACKGROUND_COLOR = (135, 206, 235)  # Sky Blue
HOLE_COLOR = (139, 69, 19)  # Brown
TEXT_COLOR = (255, 255, 255) # White
FONT_SIZE = 36
LARGE_FONT_SIZE = 72
BUTTON_COLOR = (70, 130, 180) # Steel Blue
BUTTON_TEXT_COLOR = (255, 255, 255)

# --- Game Setup ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Whack-a-Mole")
font = pygame.font.Font(None, FONT_SIZE)
clock = pygame.time.Clock()

# --- Load Assets ---
def load_animal_images():
    """Load and scale all animal images from the assets/animals directory, preserving aspect ratio."""
    images = []
    path = "assets/animals"
    if not os.path.exists(path):
        print(f"Error: Directory '{path}' not found.")
        return []

    for filename in os.listdir(path):
        if filename.endswith(('.png', '.jpg', '.jpeg')):
            try:
                original_img = pygame.image.load(os.path.join(path, filename)).convert_alpha()

                # Preserve aspect ratio
                original_rect = original_img.get_rect()
                if original_rect.width > original_rect.height:
                    new_width = hole_size
                    new_height = int(original_rect.height * (new_width / original_rect.width))
                else:
                    new_height = hole_size
                    new_width = int(original_rect.width * (new_height / original_rect.height))

                scaled_img = pygame.transform.smoothscale(original_img, (new_width, new_height))

                # Create a new square surface with a transparent background
                padded_surface = pygame.Surface((hole_size, hole_size), pygame.SRCALPHA)
                padded_surface.fill((0, 0, 0, 0)) # Fill with transparent color

                # Blit the scaled image onto the center of the padded surface
                blit_rect = scaled_img.get_rect(center=(hole_size // 2, hole_size // 2))
                padded_surface.blit(scaled_img, blit_rect)

                images.append(padded_surface)
            except pygame.error as e:
                print(f"Could not load image '{filename}': {e}")

    if not images:
        print("No animal images loaded. Please check the 'assets/animals' directory.")
        # Create a placeholder if no images are found
        placeholder = pygame.Surface((hole_size, hole_size))
        placeholder.fill((255, 0, 255))
        images.append(placeholder)

    return images

# --- Game Objects ---
# Create 3x3 grid of holes
holes = []
grid_x_start = 150
grid_y_start = 200
hole_size = 100
hole_margin = 50
for row in range(3):
    for col in range(3):
        x = grid_x_start + col * (hole_size + hole_margin)
        y = grid_y_start + row * (hole_size + hole_margin)
        rect = pygame.Rect(x, y, hole_size, hole_size)
        holes.append(rect)


class Animal:
    """Represents an animal that can appear from a hole."""
    def __init__(self, image_list):
        self.image_list = image_list
        self.image = None # Current image of the animal
        self.rect = pygame.Rect(0, 0, hole_size, hole_size)
        self.visible = False
        self.timer = 0
        self.hole = None
        self.show_duration = 0 # Will be randomized
        self.max_score = 100

    def show(self, hole_rect):
        """Show a random animal in a specific hole with a random duration."""
        self.image = random.choice(self.image_list)
        self.hole = hole_rect
        self.rect.center = self.hole.center
        self.visible = True
        self.show_duration = random.uniform(0.5, 1.5)
        self.timer = self.show_duration

    def get_score(self):
        """Calculate score based on how quickly the animal was hit."""
        time_spent_visible = self.show_duration - self.timer
        score = self.max_score - int(time_spent_visible * 50)
        return max(10, score) # Minimum score of 10

    def hide(self):
        """Hide the animal."""
        self.visible = False
        self.hole = None

    def update(self, dt):
        """Update the animal's state."""
        if self.visible:
            self.timer -= dt
            if self.timer <= 0:
                self.hide()

    def draw(self, surface):
        """Draw the animal if it's visible."""
        if self.visible:
            surface.blit(self.image, self.rect)


# --- Game Loop ---
def game_loop(difficulty):
    """Main game function."""
    running = True
    score = 0
    time_left = 15

    animal_images = load_animal_images()

    # Difficulty settings
    if difficulty == "easy":
        max_animals = 1
    elif difficulty == "medium":
        max_animals = 2
    else: # hard
        max_animals = 3

    animals = [Animal(animal_images) for _ in range(max_animals)]

    # Timer to control when a new animal appears
    appear_interval = 1.5  # seconds
    appear_timer = appear_interval

    while running:
        # --- Delta Time ---
        dt = clock.tick(60) / 1000.0  # seconds

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                for animal in animals:
                    if animal.visible and animal.rect.collidepoint(event.pos):
                        score += animal.get_score()
                        animal.hide()
                        break # Prevent multiple hits on the same click

        # --- Game Logic ---
        # Update timer
        time_left -= dt
        if time_left <= 0:
            time_left = 0
            running = False # End the game

        # Update animals
        for animal in animals:
            animal.update(dt)

        # Timer to make a new animal appear
        appear_timer -= dt
        if appear_timer <= 0:
            appear_timer = random.uniform(0.5, 1.5) # Randomize next appearance

            # Find an inactive animal to show
            inactive_animals = [animal for animal in animals if not animal.visible]
            if inactive_animals:
                # Find an unoccupied hole
                occupied_holes = [animal.hole for animal in animals if animal.visible]
                available_holes = [hole for hole in holes if hole not in occupied_holes]
                if available_holes:
                    animal_to_show = random.choice(inactive_animals)
                    hole_to_use = random.choice(available_holes)
                    animal_to_show.show(hole_to_use)


        # --- Drawing ---
        # Background
        screen.fill(BACKGROUND_COLOR)

        # Holes
        for hole in holes:
            pygame.draw.ellipse(screen, HOLE_COLOR, hole)

        # Animals
        for animal in animals:
            animal.draw(screen)

        # Score and Timer Display
        score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
        screen.blit(score_text, (10, 10))

        timer_text = font.render(f"Time: {int(time_left)}", True, TEXT_COLOR)
        screen.blit(timer_text, (SCREEN_WIDTH - timer_text.get_width() - 10, 10))

        # --- Update Display ---
        pygame.display.flip()

    game_over_screen(score)


def game_over_screen(final_score):
    """Display the game over screen and handle user choices."""
    buttons = {
        "retry": pygame.Rect(SCREEN_WIDTH/2 - 100, 320, 200, 50),
        "quit": pygame.Rect(SCREEN_WIDTH/2 - 100, 390, 200, 50),
    }

    while True:
        screen.fill(BACKGROUND_COLOR)
        draw_text("Game Over", LARGE_FONT_SIZE, TEXT_COLOR, screen, SCREEN_WIDTH/2, 100)
        draw_text(f"Final Score: {final_score}", FONT_SIZE + 10, TEXT_COLOR, screen, SCREEN_WIDTH/2, 200)

        # Draw buttons
        pygame.draw.rect(screen, BUTTON_COLOR, buttons["retry"])
        draw_text("Retry", FONT_SIZE, BUTTON_TEXT_COLOR, screen, buttons["retry"].centerx, buttons["retry"].centery)
        pygame.draw.rect(screen, BUTTON_COLOR, buttons["quit"])
        draw_text("Quit", FONT_SIZE, BUTTON_TEXT_COLOR, screen, buttons["quit"].centerx, buttons["quit"].centery)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if buttons["retry"].collidepoint(event.pos):
                    return # Go back to main menu
                if buttons["quit"].collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()


def draw_text(text, font_size, color, surface, x, y):
    """Helper function to draw text on the screen."""
    font = pygame.font.Font(None, font_size)
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    text_rect.center = (x, y)
    surface.blit(text_obj, text_rect)


def main_menu():
    """Display the main menu and handle difficulty selection."""
    buttons = {
        "easy": pygame.Rect(SCREEN_WIDTH/2 - 100, 250, 200, 50),
        "medium": pygame.Rect(SCREEN_WIDTH/2 - 100, 320, 200, 50),
        "hard": pygame.Rect(SCREEN_WIDTH/2 - 100, 390, 200, 50),
    }

    while True:
        screen.fill(BACKGROUND_COLOR)
        draw_text("Whack-a-Mole", LARGE_FONT_SIZE, TEXT_COLOR, screen, SCREEN_WIDTH/2, 100)
        draw_text("Select Difficulty", FONT_SIZE + 10, TEXT_COLOR, screen, SCREEN_WIDTH/2, 180)

        # Draw buttons
        for difficulty, rect in buttons.items():
            pygame.draw.rect(screen, BUTTON_COLOR, rect)
            draw_text(difficulty.capitalize(), FONT_SIZE, BUTTON_TEXT_COLOR, screen, rect.centerx, rect.centery)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for difficulty, rect in buttons.items():
                    if rect.collidepoint(event.pos):
                        game_loop(difficulty)


if __name__ == "__main__":
    main_menu()
