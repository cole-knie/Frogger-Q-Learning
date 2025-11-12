import pygame
from constants import (
    GRID_COLS, GRID_ROWS, CELL_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT,
    BACKGROUND_GREEN, END_ZONE_GREEN, LAKE_BLUE, SAFE_ROW_GREEN, ROAD_GRAY, BLACK, WHITE
)

def draw_grid(surface):
    for x in range(GRID_COLS + 1):
        pygame.draw.line(
            surface,
            BLACK,
            (x * CELL_SIZE, 0),
            (x * CELL_SIZE, SCREEN_HEIGHT)
        )
    for y in range(GRID_ROWS + 1):
        pygame.draw.line(
            surface,
            BLACK,
            (0, y * CELL_SIZE),
            (SCREEN_WIDTH, y * CELL_SIZE)
        )

def draw_info(surface, state, font):
    info_text = f'Lives: {state.frog.lives}   Score: {state.score}   Level: {state.level}   Time: {int(state.time)}'
    text = font.render(info_text, True, WHITE)
    surface.blit(text, (10, SCREEN_HEIGHT - 30))

def draw_game(surface, state, render=True, font=None):
    if not render:
        return

    surface.fill(BACKGROUND_GREEN)
    
    # End zone row (very dark green - almost black)
    pygame.draw.rect(
        surface,
        END_ZONE_GREEN,
        (
            0,
            0 * CELL_SIZE,
            SCREEN_WIDTH,
            1 * CELL_SIZE
        )
    )

    #Lake
    pygame.draw.rect(
        surface,
        LAKE_BLUE,
        (
            0,
            1 * CELL_SIZE,
            SCREEN_WIDTH,
            5 * CELL_SIZE
        )
    )

    #Middle Safe ROw
    pygame.draw.rect(
        surface,
        SAFE_ROW_GREEN,
        (
            0,
            6 * CELL_SIZE,
            SCREEN_WIDTH,
            1 * CELL_SIZE
        )
    )

    #Road
    pygame.draw.rect(
        surface,
        ROAD_GRAY,
        (
            0,
            7 * CELL_SIZE,
            SCREEN_WIDTH,
            5 * CELL_SIZE
        )
    )
    
    # Road markings - dashed center lines for each road row
    dash_color = (200, 200, 0)  # Yellow road markings
    dash_width = CELL_SIZE // 10
    dash_length = CELL_SIZE // 2
    dash_gap = CELL_SIZE // 3
    
    for row_index, road_row in enumerate(range(7, 12)):  # Rows 7-11 are road rows
        y = road_row * CELL_SIZE + CELL_SIZE // 2 - dash_width // 2
        # Offset each row's dashes so they don't all align vertically
        x_offset = (row_index * (dash_length + dash_gap) // 3) % (dash_length + dash_gap)
        x = x_offset
        while x < SCREEN_WIDTH:
            pygame.draw.rect(surface, dash_color, (x, y, dash_length, dash_width))
            x += dash_length + dash_gap

    #Arrived 
    for slot in state.arrived_slots:
        slot.draw(surface)

    #Cars
    for enemy in state.enemies:
        enemy.draw(surface)

    #Logs
    for platform in state.platforms:
        platform.draw(surface)

    #Frog
    state.frog.draw(surface)

    #Grid with game info
    # draw_grid(surface)  # Grid lines removed per user request
    if font:
        draw_info(surface, state, font)

    pygame.display.flip()

def draw_game_over_screen(surface, state, font):
    """Draw an Atari-style game over screen with vibrant colors and details"""
    
    # Determine if win or loss
    is_win = state.win
    
    # Background - create colorful Atari-style gradient/pattern
    if is_win:
        # Victory colors - bright and celebratory
        bg_color_1 = (0, 0, 80)      # Dark blue
        bg_color_2 = (100, 0, 150)   # Purple
        border_color = (255, 215, 0)  # Gold
        main_text_color = (255, 255, 0)  # Yellow
        accent_color = (0, 255, 0)    # Green
    else:
        # Game over colors - dramatic
        bg_color_1 = (80, 0, 0)      # Dark red
        bg_color_2 = (40, 0, 40)     # Dark purple
        border_color = (200, 0, 0)    # Red
        main_text_color = (255, 50, 50)  # Bright red
        accent_color = (255, 100, 0)  # Orange
    
    # Draw gradient background (horizontal stripes)
    stripe_height = 20
    for y in range(0, SCREEN_HEIGHT, stripe_height):
        # Alternate between two colors
        if (y // stripe_height) % 2 == 0:
            color = bg_color_1
        else:
            color = bg_color_2
        pygame.draw.rect(surface, color, (0, y, SCREEN_WIDTH, stripe_height))
    
    # Draw decorative border frame
    border_thickness = 10
    # Outer border
    pygame.draw.rect(surface, border_color, (20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40), border_thickness)
    # Inner border (slightly offset)
    pygame.draw.rect(surface, WHITE, (30, 30, SCREEN_WIDTH - 60, SCREEN_HEIGHT - 60), 3)
    
    # Draw corner decorations (small squares)
    corner_size = 20
    for x in [40, SCREEN_WIDTH - 60]:
        for y in [40, SCREEN_HEIGHT - 60]:
            pygame.draw.rect(surface, accent_color, (x, y, corner_size, corner_size))
            pygame.draw.rect(surface, WHITE, (x + 5, y + 5, corner_size - 10, corner_size - 10))
    
    # Main title with shadow effect
    title_font = pygame.font.SysFont(None, 96)
    if is_win:
        title_text = 'YOU WIN!'
    else:
        title_text = 'GAME OVER'
    
    # Draw shadow (offset)
    shadow = title_font.render(title_text, True, BLACK)
    shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 4, SCREEN_HEIGHT // 2 - 100 + 4))
    surface.blit(shadow, shadow_rect)
    
    # Draw main title
    title = title_font.render(title_text, True, main_text_color)
    title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
    surface.blit(title, title_rect)
    
    # Draw title border/outline (draw text multiple times offset slightly)
    for offset_x in [-2, 2]:
        for offset_y in [-2, 2]:
            if offset_x != 0 or offset_y != 0:
                outline = title_font.render(title_text, True, WHITE)
                outline_rect = outline.get_rect(center=(SCREEN_WIDTH // 2 + offset_x, SCREEN_HEIGHT // 2 - 100 + offset_y))
                surface.blit(outline, outline_rect)
    # Redraw main title on top
    surface.blit(title, title_rect)
    
    # Stats display
    stats_font = pygame.font.SysFont(None, 48)
    stats_y = SCREEN_HEIGHT // 2
    
    # Score
    score_text = f'FINAL SCORE: {state.score}'
    score_surface = stats_font.render(score_text, True, WHITE)
    score_rect = score_surface.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
    # Shadow
    score_shadow = stats_font.render(score_text, True, BLACK)
    surface.blit(score_shadow, (score_rect.x + 2, score_rect.y + 2))
    surface.blit(score_surface, score_rect)
    
    # Level reached
    level_text = f'LEVEL REACHED: {state.level}'
    level_surface = stats_font.render(level_text, True, accent_color)
    level_rect = level_surface.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 60))
    # Shadow
    level_shadow = stats_font.render(level_text, True, BLACK)
    surface.blit(level_shadow, (level_rect.x + 2, level_rect.y + 2))
    surface.blit(level_surface, level_rect)
    
    # Lives remaining
    lives_text = f'LIVES LEFT: {state.frog.lives}'
    lives_surface = stats_font.render(lives_text, True, WHITE)
    lives_rect = lives_surface.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 120))
    # Shadow
    lives_shadow = stats_font.render(lives_text, True, BLACK)
    surface.blit(lives_shadow, (lives_rect.x + 2, lives_rect.y + 2))
    surface.blit(lives_surface, lives_rect)
    
    # Goals reached (if win)
    if is_win:
        goals_text = 'ALL GOALS REACHED!'
        goals_surface = stats_font.render(goals_text, True, (255, 215, 0))  # Gold
        goals_rect = goals_surface.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 180))
        # Shadow
        goals_shadow = stats_font.render(goals_text, True, BLACK)
        surface.blit(goals_shadow, (goals_rect.x + 2, goals_rect.y + 2))
        surface.blit(goals_surface, goals_rect)
    
    # "Press any key" message with blinking effect (simulated with bright color)
    continue_font = pygame.font.SysFont(None, 40)
    continue_text = 'PRESS ANY KEY TO CONTINUE'
    continue_surface = continue_font.render(continue_text, True, (255, 255, 255))
    continue_rect = continue_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
    
    # Draw flashing border around continue text
    flash_rect = pygame.Rect(continue_rect.x - 10, continue_rect.y - 5, continue_rect.width + 20, continue_rect.height + 10)
    pygame.draw.rect(surface, accent_color, flash_rect, 3)
    
    # Shadow
    continue_shadow = continue_font.render(continue_text, True, BLACK)
    surface.blit(continue_shadow, (continue_rect.x + 2, continue_rect.y + 2))
    surface.blit(continue_surface, continue_rect)
    
    pygame.display.flip()
