'''the overall structure of how this frogger implementation works is inspired by another
implementation of frogger that sadly had too big of a state space due to the large board size
https://github.com/jgubert/frogger/blob/master/frogger.py

Updated with Atari-style pixel art sprites
'''
import pygame
from constants import CELL_SIZE, GRID_COLS, GRID_ROWS
from sprite_assets import get_sprite

class Frog:
    def __init__(self, grid_x, grid_y):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.lives = 1
        self.width = 1
        self.height = 1
        self.direction = 'up'
        self.move_cooldown = 0.12  # seconds between moves
        self.last_move_time = 0
        self.buffered_direction = None

    def move(self, direction):
        new_x = self.grid_x
        new_y = self.grid_y

        if direction == 'up' and self.grid_y > 0:
            new_y -= 1
            self.direction = 'up'
        elif direction == 'down' and self.grid_y < GRID_ROWS - 1:
            new_y += 1
            self.direction = 'down'
        elif direction == 'left' and self.grid_x > 0:
            new_x -= 1
            self.direction = 'left'
        elif direction == 'right' and self.grid_x < GRID_COLS - 1:
            new_x += 1
            self.direction = 'right'

        self.grid_x = new_x
        self.grid_y = new_y

    def draw(self, surface):
        sprite = get_sprite('frog', direction=self.direction)
        surface.blit(sprite, (int(self.grid_x * CELL_SIZE), self.grid_y * CELL_SIZE))

    def get_rect(self):
        return pygame.Rect(
            self.grid_x * CELL_SIZE,
            self.grid_y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE
        )
    
    def update(self, dt, current_time):
        """Update frog state - process buffered moves when cooldown expires"""
        if current_time - self.last_move_time >= self.move_cooldown and self.buffered_direction:
            self.move(self.buffered_direction)
            self.last_move_time = current_time
            self.buffered_direction = None
    
    def request_move(self, direction, current_time):
        """Request a move - executes immediately if cooldown expired, otherwise buffers"""
        if current_time - self.last_move_time >= self.move_cooldown:
            self.move(direction)
            self.last_move_time = current_time
            self.buffered_direction = None  # Clear any buffered move since we just moved
        else:
            self.buffered_direction = direction

class Enemy:
    def __init__(self, grid_x, grid_y, direction, speed, width):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.direction = direction
        self.speed = speed
        self.width = width
        self.height = 1
        # Color variation based on row for visual interest
        self.color_index = grid_y % 4

    def move(self, dt=1.0):
        """Move enemy with delta time support"""
        if self.direction == 'right':
            self.grid_x += self.speed * dt
            if self.grid_x >= GRID_COLS:
                self.grid_x = -self.width
        elif self.direction == 'left':
            self.grid_x -= self.speed * dt
            if self.grid_x < -self.width:
                self.grid_x = GRID_COLS

    def draw(self, surface):
        sprite = get_sprite('car', width=self.width, color_index=self.color_index)
        surface.blit(sprite, (int(self.grid_x * CELL_SIZE), self.grid_y * CELL_SIZE))

    def get_rect(self):
        return pygame.Rect(
            self.grid_x * CELL_SIZE,
            self.grid_y * CELL_SIZE,
            CELL_SIZE * self.width,
            CELL_SIZE
        )

class Platform:
    def __init__(self, grid_x, grid_y, direction, speed, width):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.direction = direction
        self.speed = speed
        self.width = width
        self.height = 1

    def move(self, dt=1.0):
        """Move platform with delta time support"""
        if self.direction == 'right':
            self.grid_x += self.speed * dt
            if self.grid_x >= GRID_COLS:
                self.grid_x = -self.width
        elif self.direction == 'left':
            self.grid_x -= self.speed * dt
            if self.grid_x < -self.width:
                self.grid_x = GRID_COLS

    def draw(self, surface):
        sprite = get_sprite('log', width=self.width)
        surface.blit(sprite, (int(self.grid_x * CELL_SIZE), self.grid_y * CELL_SIZE))

    def get_rect(self):
        return pygame.Rect(
            self.grid_x * CELL_SIZE,
            self.grid_y * CELL_SIZE,
            CELL_SIZE * self.width,
            CELL_SIZE
        )

class Turtle(Platform):
    """Animated turtle platform - Atari style with 2-frame leg animation"""
    _global_animation_counter = 0
    _global_animation_frame = 0
    _animation_speed = 15  # Frames before switching
    _global_dive_state = 'surface'  # Global dive state for all diving turtles
    _global_dive_progress = 0.0  # 0.0 to 1.0 progress through current dive phase
    
    def __init__(self, grid_x, grid_y, direction, speed, width, spawn_index=0, dive_pattern=5):
        super().__init__(grid_x, grid_y, direction, speed, width)
        # Determine if this turtle dives based on spawn index (deterministic using modulo)
        # dive_pattern determines: every Nth turtle dives (e.g., 2 = every 2nd, 4 = every 4th)
        self.is_diving = (spawn_index % dive_pattern) == 0

    @classmethod
    def update_animation(cls):
        """Update global animation counter - called once per frame from GameState.update()"""
        cls._global_animation_counter += 1
        if cls._global_animation_counter >= cls._animation_speed:
            cls._global_animation_frame = 1 - cls._global_animation_frame  # Toggle between 0 and 1
            cls._global_animation_counter = 0
    
    @classmethod
    def update_dive_cycle(cls, game_time):
        """Update global dive cycle - 8 states for smoother animation"""
        from constants import (DIVE_CYCLE_DURATION, DIVE_NORMAL_TIME, DIVE_GOING_DOWN_1_TIME,
                              DIVE_GOING_DOWN_2_TIME, DIVE_GOING_DOWN_3_TIME, DIVE_UNDERWATER_TIME, 
                              DIVE_COMING_UP_1_TIME, DIVE_COMING_UP_2_TIME, DIVE_COMING_UP_3_TIME)
        
        # Calculate position in the dive cycle (loops every DIVE_CYCLE_DURATION seconds)
        cycle_time = game_time % DIVE_CYCLE_DURATION
        
        # 8-state cycle for smoother diving animation
        t1 = DIVE_NORMAL_TIME
        t2 = t1 + DIVE_GOING_DOWN_1_TIME
        t3 = t2 + DIVE_GOING_DOWN_2_TIME
        t4 = t3 + DIVE_GOING_DOWN_3_TIME
        t5 = t4 + DIVE_UNDERWATER_TIME
        t6 = t5 + DIVE_COMING_UP_1_TIME
        t7 = t6 + DIVE_COMING_UP_2_TIME
        
        if cycle_time < t1:
            cls._global_dive_state = 'normal'
            cls._global_dive_progress = cycle_time / DIVE_NORMAL_TIME if DIVE_NORMAL_TIME > 0 else 0.0
        elif cycle_time < t2:
            cls._global_dive_state = 'going_down_1'
            cls._global_dive_progress = (cycle_time - t1) / DIVE_GOING_DOWN_1_TIME if DIVE_GOING_DOWN_1_TIME > 0 else 0.0
        elif cycle_time < t3:
            cls._global_dive_state = 'going_down_2'
            cls._global_dive_progress = (cycle_time - t2) / DIVE_GOING_DOWN_2_TIME if DIVE_GOING_DOWN_2_TIME > 0 else 0.0
        elif cycle_time < t4:
            cls._global_dive_state = 'going_down_3'
            cls._global_dive_progress = (cycle_time - t3) / DIVE_GOING_DOWN_3_TIME if DIVE_GOING_DOWN_3_TIME > 0 else 0.0
        elif cycle_time < t5:
            cls._global_dive_state = 'underwater'
            cls._global_dive_progress = (cycle_time - t4) / DIVE_UNDERWATER_TIME if DIVE_UNDERWATER_TIME > 0 else 0.0
        elif cycle_time < t6:
            cls._global_dive_state = 'coming_up_1'
            cls._global_dive_progress = (cycle_time - t5) / DIVE_COMING_UP_1_TIME if DIVE_COMING_UP_1_TIME > 0 else 0.0
        elif cycle_time < t7:
            cls._global_dive_state = 'coming_up_2'
            cls._global_dive_progress = (cycle_time - t6) / DIVE_COMING_UP_2_TIME if DIVE_COMING_UP_2_TIME > 0 else 0.0
        else:
            cls._global_dive_state = 'coming_up_3'
            cls._global_dive_progress = (cycle_time - t7) / DIVE_COMING_UP_3_TIME if DIVE_COMING_UP_3_TIME > 0 else 0.0
    
    def is_safe(self):
        """Check if this turtle is safe to stand on (not underwater)"""
        if not self.is_diving:
            return True
        return Turtle._global_dive_state != 'underwater'
    
    def get_dive_state(self):
        """Get current dive state (for rendering and state representation)"""
        if not self.is_diving:
            return 'normal', 0.0
        return Turtle._global_dive_state, Turtle._global_dive_progress

    def draw(self, surface):
        dive_state, dive_progress = self.get_dive_state()
        sprite = get_sprite('turtle', width=self.width, frame=Turtle._global_animation_frame,
                          dive_state=dive_state, dive_progress=dive_progress, direction=self.direction)
        surface.blit(sprite, (int(self.grid_x * CELL_SIZE), self.grid_y * CELL_SIZE))

class ArrivedSlot:
    """Goal slots at top of screen"""
    def __init__(self, grid_x, grid_y):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.width = 1
        self.height = 1
        self.occupied = False

    def occupy(self):
        self.occupied = True

    def draw(self, surface):
        sprite = get_sprite('goal', occupied=self.occupied)
        surface.blit(sprite, (self.grid_x * CELL_SIZE, self.grid_y * CELL_SIZE))

    def get_rect(self):
        return pygame.Rect(
            self.grid_x * CELL_SIZE,
            self.grid_y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE
        )
