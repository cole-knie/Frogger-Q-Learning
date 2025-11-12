'''
Atari-style pixel art sprite generation for Frogger
Classic retro sprites with clean pixel art
'''
import pygame
from constants import (
    CELL_SIZE,
    BLACK, WHITE,
    FROG_GREEN, FROG_YELLOW, FROG_DARK_GREEN,
    CAR_RED, CAR_PINK, CAR_PURPLE, CAR_WHITE,
    TURTLE_SHELL_RED, TURTLE_SHELL_DARK, TURTLE_BODY_GREEN,
    LOG_BROWN, LOG_LIGHT_BROWN, LOG_DARK_BROWN,
    GOAL_PURPLE, GOAL_CYAN, ARRIVED_FROG_GREEN, ARRIVED_FROG_DARK,
    LAKE_BLUE
)

# Sprite cache
_sprite_cache = {}

def clear_sprite_cache():
    """Clear the sprite cache to force regeneration of sprites"""
    global _sprite_cache
    _sprite_cache = {}

def draw_pixel_block(surface, color, x, y, width, height):
    """Draw a pixel block at given position"""
    pygame.draw.rect(surface, color, (x, y, width, height))

def draw_water_overlay(surface, x_offset, y_offset, px, y_min, y_max):
    """Draw water overlay following turtle's rounded body shape
    
    Args:
        surface: pygame surface to draw on
        x_offset: horizontal offset for drawing
        y_offset: vertical offset for drawing
        px: pixel unit size (CELL_SIZE // 10)
        y_min: top visible row (0-9)
        y_max: bottom visible row (0-9)
    """
    # Water color palette - graduated shades from dark to light
    WATER_DARK = (40, 80, 160)      # Deeper water
    WATER_MID = (60, 100, 180)       # Middle depth
    WATER_LIGHT = (80, 120, 200)     # Near surface
    WATER_HIGHLIGHT = (100, 140, 220)  # Highlights/foam
    
    # Define water width profile for each row to follow turtle's rounded body shape
    # Turtle anatomy: head ~2px wide (cols 4-5), shell ~6px wide (cols 2-7), tail ~2px wide (cols 4-5)
    def get_water_width_for_row(row):
        """Calculate water width for a specific row based on turtle anatomy
        Returns narrower water at head/tail, wider at shell to follow turtle contours
        """
        if row <= 2:
            # Head region: turtle is ~2px, water extends ~2px on each side
            return px * 6
        elif row <= 7:
            # Shell region: turtle is ~6px, water extends ~2px on each side
            return px * 10
        else:
            # Tail region: turtle is ~2px, water extends ~2px on each side
            return px * 6
    
    def get_curved_edge_offset(row, side):
        """Generate irregular curved pattern for water edges
        Args:
            row: the row number (0-9)
            side: 'left' or 'right'
        Returns: offset in pixels to add variation to edge (positive=expand, negative=contract)
        """
        if side == 'left':
            pattern = (row * 2) % 5
        else:
            pattern = (row * 3) % 5
        
        if pattern == 0:
            return px
        elif pattern == 1:
            return -px
        elif pattern == 2:
            return px * 2
        else:
            return 0
    
    def apply_edge_offsets(row, base_x_start, base_width):
        """Apply curved edge offsets to water dimensions
        Args:
            row: row number
            base_x_start: starting x position
            base_width: base water width
        Returns: (adjusted_x_start, adjusted_width, left_extend_x, left_extend_w, right_extend_x, right_extend_w)
        """
        left_offset = get_curved_edge_offset(row, 'left')
        right_offset = get_curved_edge_offset(row, 'right')
        
        adj_x = base_x_start
        adj_w = base_width
        left_ext_x, left_ext_w = 0, 0
        right_ext_x, right_ext_w = 0, 0
        
        # Left edge: negative contracts, positive extends
        if left_offset < 0:
            adj_x -= left_offset  # Move right (offset is negative)
            adj_w += left_offset  # Reduce width (offset is negative)
        elif left_offset > 0:
            left_ext_x = base_x_start - left_offset
            left_ext_w = left_offset
        
        # Right edge: negative contracts, positive extends
        if right_offset < 0:
            adj_w += right_offset  # Reduce width (offset is negative)
        elif right_offset > 0:
            right_ext_x = base_x_start + base_width
            right_ext_w = right_offset
        
        # Ensure width doesn't go negative
        adj_w = max(px, adj_w)
        
        return adj_x, adj_w, left_ext_x, left_ext_w, right_ext_x, right_ext_w
    
    # === TOP WATER COVERAGE (rows 0 to y_min-1) ===
    if y_min > 0:
        for row in range(y_min):
            row_y = y_offset + (row * px)
            
            # Calculate gradient: darker at top, lighter near waterline
            progress = row / max(1, y_min - 1)
            
            if progress < 0.3:
                base_color = WATER_DARK
            elif progress < 0.6:
                base_color = WATER_MID
            else:
                base_color = WATER_LIGHT
            
            # Get water width for this specific row (follows turtle contour)
            base_water_width = get_water_width_for_row(row)
            base_water_x_start = x_offset + (CELL_SIZE // 2) - (base_water_width // 2)
            
            # Apply edge offsets for curved/organic look (supports inward/outward variation)
            water_x_start, water_width, left_ext_x, left_ext_w, right_ext_x, right_ext_w = apply_edge_offsets(
                row, base_water_x_start, base_water_width
            )
            
            # Draw base water layer with tapered width (includes inward/outward edge adjustments)
            draw_pixel_block(surface, base_color, water_x_start, row_y, water_width, px)
            
            # Draw outward edge extensions if any
            if left_ext_w > 0:
                draw_pixel_block(surface, base_color, left_ext_x, row_y, left_ext_w, px)
            if right_ext_w > 0:
                draw_pixel_block(surface, base_color, right_ext_x, row_y, right_ext_w, px)
            
            # Add horizontal light streaks for texture (every 2-3 rows)
            if row % 3 == 0:
                for streak_x in range(0, water_width, px * 4):
                    if water_x_start + streak_x + px * 2 <= water_x_start + water_width:
                        draw_pixel_block(surface, WATER_HIGHLIGHT, water_x_start + streak_x, row_y, px * 2, px)
            
            # Add mid-tone streaks for variation
            if row % 2 == 1:
                for streak_x in range(px * 2, water_width, px * 5):
                    if water_x_start + streak_x + px <= water_x_start + water_width:
                        draw_pixel_block(surface, WATER_MID, water_x_start + streak_x, row_y, px, px)
        
        # Add wavy waterline at row y_min-1
        if y_min > 0:
            waterline_y = y_offset + ((y_min - 1) * px)
            waterline_width = get_water_width_for_row(y_min - 1)
            waterline_x_start = x_offset + (CELL_SIZE // 2) - (waterline_width // 2)
            
            for x in range(0, waterline_width, px):
                if (x // px) % 2 == 0:
                    draw_pixel_block(surface, WATER_LIGHT, waterline_x_start + x, waterline_y + px, px, px)
                if (x // px) % 3 == 0:
                    draw_pixel_block(surface, WATER_HIGHLIGHT, waterline_x_start + x, waterline_y, px, px)
    
    # === BOTTOM WATER COVERAGE (rows y_max to 9) ===
    if y_max < 10:
        for row in range(y_max, 10):
            row_y = y_offset + (row * px)
            
            # Calculate gradient: lighter near waterline, darker at bottom
            progress = (row - y_max) / max(1, 9 - y_max)
            
            if progress < 0.4:
                base_color = WATER_LIGHT
            elif progress < 0.7:
                base_color = WATER_MID
            else:
                base_color = WATER_DARK
            
            # Get water width for this specific row (follows turtle contour)
            base_water_width = get_water_width_for_row(row)
            base_water_x_start = x_offset + (CELL_SIZE // 2) - (base_water_width // 2)
            
            # Apply edge offsets for curved/organic look (supports inward/outward variation)
            water_x_start, water_width, left_ext_x, left_ext_w, right_ext_x, right_ext_w = apply_edge_offsets(
                row, base_water_x_start, base_water_width
            )
            
            # Draw base water layer with tapered width (includes inward/outward edge adjustments)
            draw_pixel_block(surface, base_color, water_x_start, row_y, water_width, px)
            
            # Draw outward edge extensions if any
            if left_ext_w > 0:
                draw_pixel_block(surface, base_color, left_ext_x, row_y, left_ext_w, px)
            if right_ext_w > 0:
                draw_pixel_block(surface, base_color, right_ext_x, row_y, right_ext_w, px)
            
            # Add horizontal light streaks for texture (every 2-3 rows)
            if row % 3 == 1:
                for streak_x in range(px, water_width, px * 4):
                    if water_x_start + streak_x + px * 2 <= water_x_start + water_width:
                        draw_pixel_block(surface, WATER_HIGHLIGHT, water_x_start + streak_x, row_y, px * 2, px)
            
            # Add mid-tone streaks for variation
            if row % 2 == 0:
                for streak_x in range(0, water_width, px * 5):
                    if water_x_start + streak_x + px <= water_x_start + water_width:
                        draw_pixel_block(surface, WATER_MID, water_x_start + streak_x, row_y, px, px)
        
        # Add wavy waterline at row y_max
        if y_max < 10:
            waterline_y = y_offset + (y_max * px)
            waterline_width = get_water_width_for_row(y_max)
            waterline_x_start = x_offset + (CELL_SIZE // 2) - (waterline_width // 2)
            
            for x in range(0, waterline_width, px):
                if (x // px) % 2 == 1:
                    draw_pixel_block(surface, WATER_LIGHT, waterline_x_start + x, waterline_y - px, px, px)
                if (x // px) % 3 == 1:
                    draw_pixel_block(surface, WATER_HIGHLIGHT, waterline_x_start + x, waterline_y, px, px)

def draw_water_overlay_horizontal(surface, x_offset, y_offset, px, x_min, x_max):
    """Draw water overlay for HORIZONTAL turtle following turtle's rounded body shape
    
    Args:
        surface: pygame surface to draw on
        x_offset: horizontal offset for drawing
        y_offset: vertical offset for drawing
        px: pixel unit size (CELL_SIZE // 10)
        x_min: left visible column (0-9)
        x_max: right visible column (0-9)
    """
    # Water color palette - graduated shades from dark to light
    WATER_DARK = (40, 80, 160)      # Deeper water
    WATER_MID = (60, 100, 180)       # Middle depth
    WATER_LIGHT = (80, 120, 200)     # Near surface
    WATER_HIGHLIGHT = (100, 140, 220)  # Highlights/foam
    
    # Define water height profile for each column to follow horizontal turtle's rounded body shape
    # Horizontal turtle anatomy (RIGHT-facing): tail at cols 0-1, shell at cols 2-7, head at cols 7-9
    def get_water_height_for_col(col):
        """Calculate water height for a specific column based on horizontal turtle anatomy
        Returns narrower water at head/tail, taller at shell to follow turtle contours
        """
        if col <= 2:
            # Tail region: turtle is ~2px tall, water extends ~2px on each side
            return px * 6
        elif col <= 6:
            # Shell region: turtle is ~6px tall, water extends ~2px on each side
            return px * 10
        else:
            # Head region: turtle is ~2px tall, water extends ~2px on each side
            return px * 6
    
    def get_curved_edge_offset(col, side):
        """Generate irregular curved pattern for water edges
        Args:
            col: the column number (0-9)
            side: 'top' or 'bottom'
        Returns: offset in pixels to add variation to edge (positive=expand, negative=contract)
        """
        if side == 'top':
            pattern = (col * 2) % 5
        else:
            pattern = (col * 3) % 5
        
        if pattern == 0:
            return px
        elif pattern == 1:
            return -px
        elif pattern == 2:
            return px * 2
        else:
            return 0
    
    def apply_edge_offsets(col, base_y_start, base_height):
        """Apply curved edge offsets to water dimensions
        Args:
            col: column number
            base_y_start: starting y position
            base_height: base water height
        Returns: (adjusted_y_start, adjusted_height, top_extend_y, top_extend_h, bottom_extend_y, bottom_extend_h)
        """
        top_offset = get_curved_edge_offset(col, 'top')
        bottom_offset = get_curved_edge_offset(col, 'bottom')
        
        adj_y = base_y_start
        adj_h = base_height
        top_ext_y, top_ext_h = 0, 0
        bottom_ext_y, bottom_ext_h = 0, 0
        
        # Top edge: negative contracts, positive extends
        if top_offset < 0:
            adj_y -= top_offset  # Move down (offset is negative)
            adj_h += top_offset  # Reduce height (offset is negative)
        elif top_offset > 0:
            top_ext_y = base_y_start - top_offset
            top_ext_h = top_offset
        
        # Bottom edge: negative contracts, positive extends
        if bottom_offset < 0:
            adj_h += bottom_offset  # Reduce height (offset is negative)
        elif bottom_offset > 0:
            bottom_ext_y = base_y_start + base_height
            bottom_ext_h = bottom_offset
        
        # Ensure height doesn't go negative
        adj_h = max(px, adj_h)
        
        return adj_y, adj_h, top_ext_y, top_ext_h, bottom_ext_y, bottom_ext_h
    
    # === LEFT WATER COVERAGE (columns 0 to x_min-1) ===
    if x_min > 0:
        for col in range(x_min):
            col_x = x_offset + (col * px)
            
            # Calculate gradient: darker at left, lighter near waterline
            progress = col / max(1, x_min - 1)
            
            if progress < 0.3:
                base_color = WATER_DARK
            elif progress < 0.6:
                base_color = WATER_MID
            else:
                base_color = WATER_LIGHT
            
            # Get water height for this specific column (follows turtle contour)
            base_water_height = get_water_height_for_col(col)
            base_water_y_start = y_offset + (CELL_SIZE // 2) - (base_water_height // 2)
            
            # Apply edge offsets for curved/organic look (supports inward/outward variation)
            water_y_start, water_height, top_ext_y, top_ext_h, bottom_ext_y, bottom_ext_h = apply_edge_offsets(
                col, base_water_y_start, base_water_height
            )
            
            # Draw base water layer with tapered height (includes inward/outward edge adjustments)
            draw_pixel_block(surface, base_color, col_x, water_y_start, px, water_height)
            
            # Draw outward edge extensions if any
            if top_ext_h > 0:
                draw_pixel_block(surface, base_color, col_x, top_ext_y, px, top_ext_h)
            if bottom_ext_h > 0:
                draw_pixel_block(surface, base_color, col_x, bottom_ext_y, px, bottom_ext_h)
            
            # Add vertical light streaks for texture (every 2-3 columns)
            if col % 3 == 0:
                for streak_y in range(0, water_height, px * 4):
                    if water_y_start + streak_y + px * 2 <= water_y_start + water_height:
                        draw_pixel_block(surface, WATER_HIGHLIGHT, col_x, water_y_start + streak_y, px, px * 2)
            
            # Add mid-tone streaks for variation
            if col % 2 == 1:
                for streak_y in range(px * 2, water_height, px * 5):
                    if water_y_start + streak_y + px <= water_y_start + water_height:
                        draw_pixel_block(surface, WATER_MID, col_x, water_y_start + streak_y, px, px)
        
        # Add wavy waterline at column x_min-1
        if x_min > 0:
            waterline_x = x_offset + ((x_min - 1) * px)
            waterline_height = get_water_height_for_col(x_min - 1)
            waterline_y_start = y_offset + (CELL_SIZE // 2) - (waterline_height // 2)
            
            for y in range(0, waterline_height, px):
                if (y // px) % 2 == 0:
                    draw_pixel_block(surface, WATER_LIGHT, waterline_x + px, waterline_y_start + y, px, px)
                if (y // px) % 3 == 0:
                    draw_pixel_block(surface, WATER_HIGHLIGHT, waterline_x, waterline_y_start + y, px, px)
    
    # === RIGHT WATER COVERAGE (columns x_max to 9) ===
    if x_max < 10:
        for col in range(x_max, 10):
            col_x = x_offset + (col * px)
            
            # Calculate gradient: lighter near waterline, darker at right
            progress = (col - x_max) / max(1, 9 - x_max)
            
            if progress < 0.4:
                base_color = WATER_LIGHT
            elif progress < 0.7:
                base_color = WATER_MID
            else:
                base_color = WATER_DARK
            
            # Get water height for this specific column (follows turtle contour)
            base_water_height = get_water_height_for_col(col)
            base_water_y_start = y_offset + (CELL_SIZE // 2) - (base_water_height // 2)
            
            # Apply edge offsets for curved/organic look (supports inward/outward variation)
            water_y_start, water_height, top_ext_y, top_ext_h, bottom_ext_y, bottom_ext_h = apply_edge_offsets(
                col, base_water_y_start, base_water_height
            )
            
            # Draw base water layer with tapered height (includes inward/outward edge adjustments)
            draw_pixel_block(surface, base_color, col_x, water_y_start, px, water_height)
            
            # Draw outward edge extensions if any
            if top_ext_h > 0:
                draw_pixel_block(surface, base_color, col_x, top_ext_y, px, top_ext_h)
            if bottom_ext_h > 0:
                draw_pixel_block(surface, base_color, col_x, bottom_ext_y, px, bottom_ext_h)
            
            # Add vertical light streaks for texture (every 2-3 columns)
            if col % 3 == 1:
                for streak_y in range(px, water_height, px * 4):
                    if water_y_start + streak_y + px * 2 <= water_y_start + water_height:
                        draw_pixel_block(surface, WATER_HIGHLIGHT, col_x, water_y_start + streak_y, px, px * 2)
            
            # Add mid-tone streaks for variation
            if col % 2 == 0:
                for streak_y in range(0, water_height, px * 5):
                    if water_y_start + streak_y + px <= water_y_start + water_height:
                        draw_pixel_block(surface, WATER_MID, col_x, water_y_start + streak_y, px, px)
        
        # Add wavy waterline at column x_max
        if x_max < 10:
            waterline_x = x_offset + (x_max * px)
            waterline_height = get_water_height_for_col(x_max)
            waterline_y_start = y_offset + (CELL_SIZE // 2) - (waterline_height // 2)
            
            for y in range(0, waterline_height, px):
                if (y // px) % 2 == 1:
                    draw_pixel_block(surface, WATER_LIGHT, waterline_x - px, waterline_y_start + y, px, px)
                if (y // px) % 3 == 1:
                    draw_pixel_block(surface, WATER_HIGHLIGHT, waterline_x, waterline_y_start + y, px, px)

def create_frog_sprite():
    """Create detailed playable frog sprite (relaxed frog design in vibrant green)"""
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE))
    surf.fill((0, 0, 0))
    surf.set_colorkey((0, 0, 0))
    
    px = CELL_SIZE // 10
    
    # Lighter green color palette for playable frog (different from goal frog)
    FROG_GREEN = (80, 230, 80)  # Main lighter green
    FROG_DARK = (50, 150, 50)  # Dark green for shadows
    FROG_LIGHT = (130, 255, 130)  # Light green for highlights
    FROG_MID = (100, 245, 100)  # Mid-tone green
    BELLY_LIGHT = (255, 255, 200)  # Yellow-white belly
    BELLY_MID = (240, 240, 180)  # Mid belly tone
    EYELID_COLOR = (60, 190, 60)  # Eyelid green
    
    # === WIDER RELAXED SITTING POSE ===
    
    # Body (wider, lower, relaxed posture)
    draw_pixel_block(surf, FROG_GREEN, px*2, px*4, px*6, px*4)  # Main body (wider)
    draw_pixel_block(surf, FROG_GREEN, px*3, px*3, px*4, px*1)  # Upper body
    draw_pixel_block(surf, FROG_GREEN, px*4, px*2, px*2, px*1)  # Top head
    
    # Body highlights for roundness
    draw_pixel_block(surf, FROG_LIGHT, px*3, px*3, px*1, px*1)  # Left shoulder highlight
    draw_pixel_block(surf, FROG_LIGHT, px*6, px*3, px*1, px*1)  # Right shoulder highlight
    draw_pixel_block(surf, FROG_LIGHT, px*4, px*2, px*2, px*1)  # Head top highlight
    
    # Body shadows for depth
    draw_pixel_block(surf, FROG_DARK, px*2, px*7, px*6, px*1)  # Bottom shadow
    draw_pixel_block(surf, FROG_DARK, px*2, px*4, px*1, px*1)  # Left side shadow
    draw_pixel_block(surf, FROG_DARK, px*7, px*4, px*1, px*1)  # Right side shadow
    
    # === CONTENT/SLEEPY EYES WITH EYELIDS ===
    
    # Left eye (content, half-closed)
    draw_pixel_block(surf, FROG_YELLOW, px*2, px*3, px*2, px*2)  # Eye base
    draw_pixel_block(surf, EYELID_COLOR, px*2, px*3, px*2, px*1)  # Upper eyelid (half-closed)
    draw_pixel_block(surf, BLACK, px*3, px*4, px*1, px*1)  # Pupil (smaller, relaxed)
    draw_pixel_block(surf, WHITE, px*2, px*3, px*1, px*1)  # Tiny highlight
    draw_pixel_block(surf, FROG_DARK, px*2, px*4, px*2, px*1)  # Lower lid line
    
    # Right eye (content, half-closed) - MIRROR
    draw_pixel_block(surf, FROG_YELLOW, px*6, px*3, px*2, px*2)  # Eye base
    draw_pixel_block(surf, EYELID_COLOR, px*6, px*3, px*2, px*1)  # Upper eyelid (half-closed)
    draw_pixel_block(surf, BLACK, px*6, px*4, px*1, px*1)  # Pupil (smaller, relaxed)
    draw_pixel_block(surf, WHITE, px*7, px*3, px*1, px*1)  # Tiny highlight (mirror)
    draw_pixel_block(surf, FROG_DARK, px*6, px*4, px*2, px*1)  # Lower lid line
    
    # === SOFT BELLY SHADING WITH GRADIENT ===
    
    # Multi-layer belly gradient (lighter in center, darker at edges)
    draw_pixel_block(surf, BELLY_LIGHT, px*4, px*5, px*2, px*2)  # Center (brightest)
    draw_pixel_block(surf, BELLY_MID, px*3, px*5, px*1, px*2)  # Left gradient
    draw_pixel_block(surf, BELLY_MID, px*6, px*5, px*1, px*2)  # Right gradient (mirror)
    draw_pixel_block(surf, WHITE, px*4, px*5, px*2, px*1)  # Top highlight strip
    draw_pixel_block(surf, BELLY_MID, px*4, px*6, px*2, px*1)  # Lower belly shade
    
    # === DETAILED CONTENT SMILE ===
    
    # Smile (wider, more content)
    draw_pixel_block(surf, FROG_DARK, px*3, px*6, px*4, px*1)  # Smile line
    draw_pixel_block(surf, FROG_DARK, px*2, px*6, px*1, px*1)  # Left corner
    draw_pixel_block(surf, FROG_DARK, px*7, px*6, px*1, px*1)  # Right corner (mirror)
    draw_pixel_block(surf, FROG_DARK, px*3, px*7, px*1, px*1)  # Left smile curve
    draw_pixel_block(surf, FROG_DARK, px*6, px*7, px*1, px*1)  # Right smile curve (mirror)
    
    # === FOLDED LIMBS SHOWING RELAXATION ===
    
    # Left front leg (folded, relaxed to side)
    draw_pixel_block(surf, FROG_GREEN, px*1, px*5, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, FROG_MID, px*1, px*5, px*1, px*1)  # Leg highlight
    draw_pixel_block(surf, FROG_GREEN, px*0, px*6, px*2, px*2)  # Foot (folded)
    draw_pixel_block(surf, FROG_DARK, px*1, px*6, px*1, px*1)  # Fold shadow
    
    # Right front leg (folded, relaxed to side) - MIRROR
    draw_pixel_block(surf, FROG_GREEN, px*7, px*5, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, FROG_MID, px*8, px*5, px*1, px*1)  # Leg highlight (mirror)
    draw_pixel_block(surf, FROG_GREEN, px*8, px*6, px*2, px*2)  # Foot (folded)
    draw_pixel_block(surf, FROG_DARK, px*8, px*6, px*1, px*1)  # Fold shadow (mirror)
    
    # Left back leg (tucked under, visible)
    draw_pixel_block(surf, FROG_GREEN, px*2, px*6, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, FROG_MID, px*2, px*6, px*1, px*1)  # Highlight
    draw_pixel_block(surf, FROG_GREEN, px*1, px*7, px*2, px*2)  # Foot
    draw_pixel_block(surf, FROG_DARK, px*2, px*7, px*1, px*1)  # Tuck shadow
    
    # Right back leg (tucked under, visible) - MIRROR
    draw_pixel_block(surf, FROG_GREEN, px*6, px*6, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, FROG_MID, px*7, px*6, px*1, px*1)  # Highlight (mirror)
    draw_pixel_block(surf, FROG_GREEN, px*7, px*7, px*2, px*2)  # Foot
    draw_pixel_block(surf, FROG_DARK, px*7, px*7, px*1, px*1)  # Tuck shadow (mirror)
    
    # === GROUND SHADOW ===
    
    # Shadow underneath frog
    draw_pixel_block(surf, FROG_DARK, px*3, px*8, px*4, px*1)  # Main shadow
    draw_pixel_block(surf, FROG_DARK, px*2, px*8, px*1, px*1)  # Left shadow edge
    draw_pixel_block(surf, FROG_DARK, px*7, px*8, px*1, px*1)  # Right shadow edge (mirror)
    
    # === FINAL DETAILS ===
    
    # Nostrils
    draw_pixel_block(surf, FROG_DARK, px*4, px*5, px*1, px*1)  # Left nostril
    draw_pixel_block(surf, FROG_DARK, px*5, px*5, px*1, px*1)  # Right nostril (mirror)
    
    return surf

def create_car_sprite(width, color_index=0):
    """Create single continuous car sprite with ENHANCED DETAILS"""
    surf = pygame.Surface((CELL_SIZE * width, CELL_SIZE))
    surf.fill((0, 0, 0))
    surf.set_colorkey((0, 0, 0))
    
    colors = [CAR_RED, CAR_PINK, CAR_PURPLE, CAR_WHITE]
    car_color = colors[color_index % len(colors)]
    
    # Enhanced color palette for depth and detail
    dark_color = tuple(max(0, c - 60) for c in car_color)
    darker_color = tuple(max(0, c - 90) for c in car_color)
    darkest_color = tuple(max(0, c - 120) for c in car_color)
    light_color = tuple(min(255, c + 40) for c in car_color)
    highlight_color = tuple(min(255, c + 80) for c in car_color)
    chrome = (200, 200, 220)
    chrome_bright = (240, 240, 255)
    
    px = CELL_SIZE // 10
    total_width = CELL_SIZE * width
    
    # === MAIN BODY (continuous across width) ===
    
    # Base body with gradient shading
    draw_pixel_block(surf, car_color, px*1, px*3, total_width - px*2, px*5)
    
    # Top hood/roof gradient (lighter top for 3D)
    draw_pixel_block(surf, light_color, px*2, px*3, total_width - px*4, px*1)
    draw_pixel_block(surf, highlight_color, px*3, px*3, total_width - px*6, px*1)  # Bright strip
    
    # Side panels (darker for 3D depth)
    draw_pixel_block(surf, dark_color, px*1, px*4, px*1, px*4)  # Left side panel
    draw_pixel_block(surf, dark_color, total_width - px*2, px*4, px*1, px*4)  # Right side panel
    draw_pixel_block(surf, darker_color, px*1, px*5, px*1, px*2)  # Left deeper shadow
    draw_pixel_block(surf, darker_color, total_width - px*2, px*5, px*1, px*2)  # Right deeper shadow
    
    # === ROOF AND WINDOWS ===
    
    roof_start = total_width // 4
    roof_width = total_width // 2
    
    # Roof structure with two-tone gradient
    draw_pixel_block(surf, car_color, roof_start, px*2, roof_width, px*2)
    draw_pixel_block(surf, light_color, roof_start + px*2, px*2, roof_width - px*4, px*1)  # Roof top
    
    # Windshield (front) with enhanced reflections
    draw_pixel_block(surf, (120, 180, 240), roof_start, px*2, px*6, px*2)
    draw_pixel_block(surf, (180, 220, 255), roof_start + px*1, px*2, px*3, px*1)  # Sky reflection
    draw_pixel_block(surf, WHITE, roof_start, px*2, px*1, px*1)  # Bright glare spot
    draw_pixel_block(surf, darkest_color, roof_start, px*3, px*6, px*1)  # Bottom edge
    
    # Side windows with mullions (window separators)
    window_spacing = roof_width // 4
    for i in range(2):
        window_x = roof_start + px*8 + (i * window_spacing)
        if window_x + px*5 < roof_start + roof_width:
            # Window glass
            draw_pixel_block(surf, (120, 180, 240), window_x, px*3, px*5, px*2)
            draw_pixel_block(surf, (100, 150, 200), window_x, px*4, px*5, px*1)  # Bottom shade
            draw_pixel_block(surf, (180, 220, 255), window_x + px*1, px*3, px*2, px*1)  # Top reflection
            # Mullion (separator)
            draw_pixel_block(surf, darkest_color, window_x + px*5, px*3, px*1, px*2)
    
    # Rear window
    rear_window_x = roof_start + roof_width - px*6
    if rear_window_x > roof_start + px*10:
        draw_pixel_block(surf, (100, 150, 200), rear_window_x, px*2, px*5, px*2)
        draw_pixel_block(surf, (80, 130, 180), rear_window_x, px*3, px*5, px*1)  # Darker
    
    # === DOOR SEAMS AND HANDLES ===
    
    # Door seams (vertical lines)
    door1_x = total_width // 3
    door2_x = (total_width * 2) // 3
    draw_pixel_block(surf, darker_color, door1_x, px*4, px*1, px*3)
    draw_pixel_block(surf, darker_color, door2_x, px*4, px*1, px*3)
    
    # Door handles (chrome)
    draw_pixel_block(surf, chrome, door1_x - px*2, px*5, px*2, px*1)
    draw_pixel_block(surf, chrome_bright, door1_x - px*2, px*5, px*1, px*1)
    draw_pixel_block(surf, chrome, door2_x + px*1, px*5, px*2, px*1)
    draw_pixel_block(surf, chrome_bright, door2_x + px*2, px*5, px*1, px*1)
    
    # === HEADLIGHTS (front) ===
    
    draw_pixel_block(surf, FROG_YELLOW, px*1, px*4, px*2, px*2)
    draw_pixel_block(surf, WHITE, px*1, px*4, px*1, px*1)  # Bright center
    draw_pixel_block(surf, (255, 255, 150), px*2, px*5, px*1, px*1)  # Glow
    draw_pixel_block(surf, BLACK, px*0, px*4, px*1, px*2)  # Housing outline
    draw_pixel_block(surf, darkest_color, px*1, px*6, px*2, px*1)  # Bottom rim
    
    # === TAILLIGHTS (rear) ===
    
    draw_pixel_block(surf, CAR_RED, total_width - px*3, px*4, px*2, px*2)
    draw_pixel_block(surf, (255, 100, 100), total_width - px*2, px*4, px*1, px*1)  # Bright spot
    draw_pixel_block(surf, (200, 0, 0), total_width - px*3, px*5, px*2, px*1)  # Darker lower
    draw_pixel_block(surf, BLACK, total_width - px*1, px*4, px*1, px*2)  # Housing outline
    
    # === WHEELS WITH DETAILED TIRES AND RIMS ===
    
    # Front wheel
    draw_pixel_block(surf, BLACK, px*2, px*7, px*3, px*3)  # Tire
    draw_pixel_block(surf, (60, 60, 60), px*2, px*7, px*3, px*1)  # Tire top tread
    draw_pixel_block(surf, (40, 40, 40), px*2, px*9, px*3, px*1)  # Tire bottom tread
    draw_pixel_block(surf, (140, 140, 140), px*3, px*8, px*2, px*1)  # Rim center
    draw_pixel_block(surf, chrome_bright, px*3, px*8, px*1, px*1)  # Rim highlight
    draw_pixel_block(surf, (100, 100, 100), px*4, px*8, px*1, px*1)  # Hub cap
    # Wheel well (shadow above tire)
    draw_pixel_block(surf, darkest_color, px*2, px*6, px*3, px*1)
    
    # Back wheel
    draw_pixel_block(surf, BLACK, total_width - px*5, px*7, px*3, px*3)  # Tire
    draw_pixel_block(surf, (60, 60, 60), total_width - px*5, px*7, px*3, px*1)  # Tire top tread
    draw_pixel_block(surf, (40, 40, 40), total_width - px*5, px*9, px*3, px*1)  # Tire bottom tread
    draw_pixel_block(surf, (140, 140, 140), total_width - px*4, px*8, px*2, px*1)  # Rim center
    draw_pixel_block(surf, chrome_bright, total_width - px*4, px*8, px*1, px*1)  # Rim highlight
    draw_pixel_block(surf, (100, 100, 100), total_width - px*3, px*8, px*1, px*1)  # Hub cap
    # Wheel well (shadow above tire)
    draw_pixel_block(surf, darkest_color, total_width - px*5, px*6, px*3, px*1)
    
    # === BUMPERS WITH CHROME AND REFLECTIONS ===
    
    # Front bumper (chrome)
    draw_pixel_block(surf, chrome, px*0, px*6, px*2, px*2)
    draw_pixel_block(surf, chrome_bright, px*0, px*6, px*1, px*1)  # Chrome reflection
    draw_pixel_block(surf, (160, 160, 180), px*1, px*7, px*1, px*1)  # Chrome shade
    
    # Rear bumper (chrome)
    draw_pixel_block(surf, chrome, total_width - px*2, px*6, px*2, px*2)
    draw_pixel_block(surf, chrome_bright, total_width - px*1, px*6, px*1, px*1)  # Chrome reflection
    draw_pixel_block(surf, (160, 160, 180), total_width - px*2, px*7, px*1, px*1)  # Chrome shade
    
    # Bottom bumper/undercarriage
    draw_pixel_block(surf, darker_color, px*1, px*8, total_width - px*2, px*1)
    draw_pixel_block(surf, darkest_color, px*3, px*9, total_width - px*6, px*1)  # Shadow underneath
    
    # === TAILPIPE (rear exhaust) ===
    
    draw_pixel_block(surf, (80, 80, 80), total_width - px*4, px*8, px*2, px*1)
    draw_pixel_block(surf, (40, 40, 40), total_width - px*4, px*8, px*1, px*1)  # Pipe opening
    draw_pixel_block(surf, chrome, total_width - px*3, px*8, px*1, px*1)  # Chrome tip
    
    return surf

def create_log_sprite(width):
    """Create single continuous log sprite with ENHANCED BARK TEXTURE AND DETAILS"""
    surf = pygame.Surface((CELL_SIZE * width, CELL_SIZE))
    surf.fill((0, 0, 0))
    surf.set_colorkey((0, 0, 0))
    
    px = CELL_SIZE // 10
    total_width = CELL_SIZE * width
    
    # Enhanced color palette for wood details
    WOOD_HIGHLIGHT = (200, 140, 90)
    WOOD_MEDIUM = (160, 100, 60)
    KNOT_DARK = (70, 35, 10)
    KNOT_CENTER = (50, 25, 5)
    
    # === MAIN LOG BODY (continuous across width) ===
    
    # Base log body
    draw_pixel_block(surf, LOG_BROWN, px*1, px*2, total_width - px*2, px*6)
    
    # === 3D ROUNDNESS WITH STAGGERED HIGHLIGHTS ===
    
    # Top edge (darker for shadow)
    draw_pixel_block(surf, LOG_DARK_BROWN, px*1, px*2, total_width - px*2, px*1)
    
    # Top highlight strip (staggered for roundness)
    draw_pixel_block(surf, LOG_LIGHT_BROWN, px*2, px*3, total_width - px*4, px*1)
    draw_pixel_block(surf, WOOD_HIGHLIGHT, px*3, px*3, total_width - px*6, px*1)  # Brighter center
    
    # Mid highlight (rounded top)
    for i in range(0, total_width, px*4):
        if i + px*3 < total_width:
            draw_pixel_block(surf, WOOD_HIGHLIGHT, px*2 + i, px*4, px*2, px*1)
    
    # Bottom shadow (darker for 3D)
    draw_pixel_block(surf, LOG_DARK_BROWN, px*1, px*7, total_width - px*2, px*1)
    draw_pixel_block(surf, KNOT_DARK, px*2, px*6, total_width - px*4, px*1)  # Upper bottom shadow
    
    # === SEGMENTED BARK BANDS (horizontal lines showing wood segments) ===
    
    # Bark segment lines across length
    segment_spacing = CELL_SIZE * 2
    for i in range(0, total_width, segment_spacing):
        if i > 0 and i < total_width - px*2:
            draw_pixel_block(surf, LOG_DARK_BROWN, i, px*3, px*1, px*4)  # Vertical segment line
            draw_pixel_block(surf, KNOT_DARK, i, px*4, px*1, px*2)  # Darker center
    
    # Horizontal bark texture bands
    draw_pixel_block(surf, WOOD_MEDIUM, px*2, px*4, total_width - px*4, px*1)
    draw_pixel_block(surf, WOOD_MEDIUM, px*2, px*6, total_width - px*4, px*1)
    
    # === WOOD GRAIN TEXTURE (vertical lines) ===
    
    # Vertical grain lines (scattered throughout)
    grain_spacing = px * 3
    for i in range(px*3, total_width - px*3, grain_spacing):
        # Stagger grain lines for natural look
        grain_y = px*3 if (i // grain_spacing) % 2 == 0 else px*4
        grain_height = px*3 if (i // grain_spacing) % 2 == 0 else px*2
        draw_pixel_block(surf, WOOD_MEDIUM, i, grain_y, px*1, grain_height)
    
    # === KNOT CLUSTERS (dark circular patterns) ===
    
    # Knot 1 (left-center region)
    knot1_x = total_width // 4
    if knot1_x > px*5 and knot1_x < total_width - px*5:
        draw_pixel_block(surf, KNOT_DARK, knot1_x, px*4, px*2, px*2)  # Knot body
        draw_pixel_block(surf, KNOT_CENTER, knot1_x, px*4, px*1, px*1)  # Dark center
        draw_pixel_block(surf, LOG_DARK_BROWN, knot1_x - px*1, px*4, px*1, px*1)  # Left ring
        draw_pixel_block(surf, LOG_DARK_BROWN, knot1_x + px*2, px*4, px*1, px*1)  # Right ring
        draw_pixel_block(surf, LOG_DARK_BROWN, knot1_x, px*3, px*1, px*1)  # Top ring
        draw_pixel_block(surf, LOG_DARK_BROWN, knot1_x, px*6, px*1, px*1)  # Bottom ring
    
    # Knot 2 (right-center region)
    knot2_x = (total_width * 3) // 4
    if knot2_x > px*5 and knot2_x < total_width - px*5:
        draw_pixel_block(surf, KNOT_DARK, knot2_x, px*5, px*2, px*2)  # Knot body (lower)
        draw_pixel_block(surf, KNOT_CENTER, knot2_x + px*1, px*5, px*1, px*1)  # Dark center
        draw_pixel_block(surf, LOG_DARK_BROWN, knot2_x - px*1, px*5, px*1, px*1)  # Left ring
        draw_pixel_block(surf, LOG_DARK_BROWN, knot2_x + px*2, px*6, px*1, px*1)  # Right ring
        draw_pixel_block(surf, LOG_DARK_BROWN, knot2_x + px*1, px*4, px*1, px*1)  # Top ring
    
    # === END GRAIN WITH CONCENTRIC RINGS ===
    
    # Left end cap (darker end grain with rings)
    draw_pixel_block(surf, LOG_DARK_BROWN, px*1, px*3, px*1, px*4)  # End face
    draw_pixel_block(surf, KNOT_DARK, px*1, px*4, px*1, px*2)  # Center darker
    # Concentric growth rings
    draw_pixel_block(surf, KNOT_CENTER, px*0, px*4, px*1, px*2)  # Outer ring
    draw_pixel_block(surf, LOG_DARK_BROWN, px*0, px*5, px*1, px*1)  # Middle ring
    
    # Right end cap (darker end grain with rings)
    draw_pixel_block(surf, LOG_DARK_BROWN, total_width - px*2, px*3, px*1, px*4)  # End face
    draw_pixel_block(surf, KNOT_DARK, total_width - px*2, px*4, px*1, px*2)  # Center darker
    # Concentric growth rings
    draw_pixel_block(surf, KNOT_CENTER, total_width - px*1, px*4, px*1, px*2)  # Outer ring
    draw_pixel_block(surf, LOG_DARK_BROWN, total_width - px*1, px*5, px*1, px*1)  # Middle ring
    
    # === ADDITIONAL DETAIL: Side edge definition ===
    
    # Left edge
    draw_pixel_block(surf, KNOT_DARK, px*0, px*3, px*1, px*1)  # Top corner
    draw_pixel_block(surf, KNOT_DARK, px*0, px*7, px*1, px*1)  # Bottom corner
    
    # Right edge
    draw_pixel_block(surf, KNOT_DARK, total_width - px*1, px*3, px*1, px*1)  # Top corner
    draw_pixel_block(surf, KNOT_DARK, total_width - px*1, px*7, px*1, px*1)  # Bottom corner
    
    return surf

def draw_full_turtle(surface, x_offset, y_offset, px, frame, direction='right', x_min=0, x_max=10):
    """Draw a complete turtle HORIZONTALLY to the given surface at the specified offset.
    
    This helper draws the turtle with optional clipping (x_min to x_max columns visible).
    The frame parameter controls animation (0=extended, 1=retracted).
    Direction 'right' = head on RIGHT swimming right, 'left' = head on LEFT swimming left
    x_min/x_max: visible column range (0-10), used for dive clipping
    """
    # Draw to temporary surface if clipping is needed
    temp_surf = None
    if x_min > 0 or x_max < 10:
        temp_surf = pygame.Surface((CELL_SIZE, CELL_SIZE))
        temp_surf.fill((0, 0, 0))
        temp_surf.set_colorkey((0, 0, 0))
        draw_surf = temp_surf
        temp_x_offset = 0
        temp_y_offset = 0
    else:
        draw_surf = surface
        temp_x_offset = x_offset
        temp_y_offset = y_offset
    
    # Color palette
    SHELL_HIGHLIGHT = (255, 100, 100)
    SHELL_MID = (220, 60, 60)
    FLIPPER_LIGHT = (100, 255, 100)
    FLIPPER_DARK = (0, 150, 0)
    WHITE = (255, 255, 255)
    
    # === SHELL (red, rounded with hexagonal pattern and depth) ===
    # Shell is now in columns 3-6 (horizontally centered)
    
    # Full shell - complete with pattern
    draw_pixel_block(draw_surf, TURTLE_SHELL_RED, temp_x_offset + px*3, temp_y_offset + px*3, px*4, px*4)  # Base shell
    draw_pixel_block(draw_surf, TURTLE_SHELL_RED, temp_x_offset + px*2, temp_y_offset + px*4, px*1, px*2)  # Left extension
    draw_pixel_block(draw_surf, TURTLE_SHELL_RED, temp_x_offset + px*7, temp_y_offset + px*4, px*1, px*2)  # Right extension
    draw_pixel_block(draw_surf, TURTLE_SHELL_RED, temp_x_offset + px*4, temp_y_offset + px*2, px*2, px*1)  # Top extension
    draw_pixel_block(draw_surf, TURTLE_SHELL_RED, temp_x_offset + px*4, temp_y_offset + px*7, px*2, px*1)  # Bottom extension
    
    # Shell top highlight for 3D depth
    draw_pixel_block(draw_surf, SHELL_HIGHLIGHT, temp_x_offset + px*6, temp_y_offset + px*3, px*1, px*2)  # Top-right highlight strip
    draw_pixel_block(draw_surf, SHELL_HIGHLIGHT, temp_x_offset + px*6, temp_y_offset + px*4, px*1, px*1)  # Top-right corner
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*6, temp_y_offset + px*5, px*1, px*1)  # Mid-tone
    
    # Shell bottom shadow for 3D depth
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*3, temp_y_offset + px*3, px*1, px*4)  # Left shadow strip
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*2, temp_y_offset + px*4, px*1, px*2)  # Left edge
    
    # === HEXAGONAL SHELL PATTERN with rim shading ===
    
    # Center hexagon (darker)
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*4, temp_y_offset + px*4, px*2, px*2)  # Center
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*3, temp_y_offset + px*5, px*1, px*1)  # Left point
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*6, temp_y_offset + px*5, px*1, px*1)  # Right point
    draw_pixel_block(draw_surf, (150, 30, 30), temp_x_offset + px*5, temp_y_offset + px*4, px*1, px*1)  # Very dark center
    
    # Surrounding hexagons (pattern)
    # Top-left hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*3, temp_y_offset + px*3, px*1, px*1)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*3, temp_y_offset + px*2, px*1, px*1)
    
    # Top-right hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*6, temp_y_offset + px*3, px*1, px*1)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*6, temp_y_offset + px*2, px*1, px*1)
    
    # Left hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*3, temp_y_offset + px*4, px*1, px*2)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*2, temp_y_offset + px*5, px*1, px*1)
    
    # Right hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*6, temp_y_offset + px*4, px*1, px*2)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*7, temp_y_offset + px*5, px*1, px*1)
    
    # Bottom-left hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*3, temp_y_offset + px*6, px*1, px*1)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*3, temp_y_offset + px*7, px*1, px*1)
    
    # Bottom-right hexagon
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*6, temp_y_offset + px*6, px*1, px*1)
    draw_pixel_block(draw_surf, SHELL_MID, temp_x_offset + px*6, temp_y_offset + px*7, px*1, px*1)
    
    # Rim shading (darker edges around shell)
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*2, temp_y_offset + px*3, px*1, px*1)  # Top-left rim
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*2, temp_y_offset + px*6, px*1, px*1)  # Bottom-left rim
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*7, temp_y_offset + px*3, px*1, px*1)  # Top-right rim
    draw_pixel_block(draw_surf, TURTLE_SHELL_DARK, temp_x_offset + px*7, temp_y_offset + px*6, px*1, px*1)  # Bottom-right rim
    
    # === ARTICULATED HEAD/NECK with detailed features (columns 7-9, pointing right for 'right' direction) ===
    
    if frame == 0:
        # Head extended (more detailed) - pointing in swim direction
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*7, temp_y_offset + px*4, px*3, px*2)  # Neck + head
        draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*8, temp_y_offset + px*4, px*1, px*2)  # Head top (lighter)
        
        # Eyes (both visible)
        draw_pixel_block(draw_surf, BLACK, temp_x_offset + px*8, temp_y_offset + px*4, px*1, px*1)  # Top eye
        draw_pixel_block(draw_surf, BLACK, temp_x_offset + px*8, temp_y_offset + px*5, px*1, px*1)  # Bottom eye
        draw_pixel_block(draw_surf, WHITE, temp_x_offset + px*8, temp_y_offset + px*4, px*1, px*1)  # Top eye highlight (tiny)
        
        # Nostrils (at front of head)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*9, temp_y_offset + px*4, px*1, px*1)  # Top nostril
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*9, temp_y_offset + px*5, px*1, px*1)  # Bottom nostril
        
        # Neck definition (darker sides)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*4, px*1, px*1)  # Top neck shadow
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*5, px*1, px*1)  # Bottom neck shadow
    else:
        # Head retracted (smaller)
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*7, temp_y_offset + px*4, px*1, px*2)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*4, px*1, px*1)  # Shadow
    
    # === FLIPPERS with webbing detail (now on top/bottom instead of left/right) ===
    
    if frame == 0:
        # Back flippers extended with webbing (top/bottom near tail)
        # Top back flipper
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*1, temp_y_offset + px*1, px*2, px*2)
        draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*2, temp_y_offset + px*1, px*1, px*1)  # Highlight
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*1, temp_y_offset + px*2, px*1, px*1)  # Webbing shadow
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*1, temp_y_offset + px*1, px*1, px*1)  # Webbing line
        
        # Bottom back flipper
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*1, temp_y_offset + px*7, px*2, px*2)
        draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*2, temp_y_offset + px*8, px*1, px*1)  # Highlight
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*1, temp_y_offset + px*7, px*1, px*1)  # Webbing shadow
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*1, temp_y_offset + px*8, px*1, px*1)  # Webbing line
        
        # Front flippers extended with webbing (top/bottom near head)
        # Top front flipper
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*7, temp_y_offset + px*1, px*2, px*2)
        draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*8, temp_y_offset + px*1, px*1, px*1)  # Highlight
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*8, temp_y_offset + px*2, px*1, px*1)  # Webbing line
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*2, px*1, px*1)  # Webbing shadow
        
        # Bottom front flipper
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*7, temp_y_offset + px*7, px*2, px*2)
        draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*8, temp_y_offset + px*8, px*1, px*1)  # Highlight
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*8, temp_y_offset + px*7, px*1, px*1)  # Webbing line
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*7, px*1, px*1)  # Webbing shadow
    else:
        # Flippers retracted (smaller, still with webbing hints)
        # Top back
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*2, temp_y_offset + px*2, px*2, px*1)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*3, temp_y_offset + px*2, px*1, px*1)  # Webbing
        
        # Bottom back
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*2, temp_y_offset + px*7, px*2, px*1)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*3, temp_y_offset + px*7, px*1, px*1)  # Webbing
        
        # Top front
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*6, temp_y_offset + px*2, px*2, px*1)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*2, px*1, px*1)  # Webbing
        
        # Bottom front
        draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*6, temp_y_offset + px*7, px*2, px*1)
        draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*7, temp_y_offset + px*7, px*1, px*1)  # Webbing
    
    # === TAIL (columns 0-1, opposite of head) ===
    
    draw_pixel_block(draw_surf, TURTLE_BODY_GREEN, temp_x_offset + px*0, temp_y_offset + px*4, px*2, px*2)
    draw_pixel_block(draw_surf, FLIPPER_LIGHT, temp_x_offset + px*1, temp_y_offset + px*4, px*1, px*1)  # Highlight
    draw_pixel_block(draw_surf, FLIPPER_DARK, temp_x_offset + px*1, temp_y_offset + px*5, px*1, px*1)  # Shadow
    
    # If clipping was enabled, blit only the visible columns from temp surface to main surface
    if x_min > 0 or x_max < 10:
        # Clamp to valid range
        x_min_clamped = max(0, min(x_min, 9))
        x_max_clamped = max(0, min(x_max, 10))
        
        # Skip if window is empty
        if x_min_clamped < x_max_clamped:
            # Calculate source rect (columns to copy from temp surface)
            src_x = x_min_clamped * px
            src_width = (x_max_clamped - x_min_clamped) * px
            src_rect = pygame.Rect(src_x, 0, src_width, CELL_SIZE)
            
            # Calculate destination position on main surface
            dest_x = x_offset + x_min_clamped * px
            dest_y = y_offset
            
            # Blit only the visible columns
            surface.blit(temp_surf, (dest_x, dest_y), src_rect)

def create_turtle_sprite(width, frame=0, dive_state='normal', dive_progress=0.0, direction='right'):
    """Create classic Atari-style HORIZONTAL turtle sprite with 6-state dive animation
    
    dive_state: 'normal', 'going_down_1', 'going_down_2', 'underwater', 'coming_up_1', 'coming_up_2'
    direction: 'right' (head on left) or 'left' (head on right)
    """
    # Color palette
    SHELL_HIGHLIGHT = (255, 100, 100)
    SHELL_MID = (220, 60, 60)
    FLIPPER_LIGHT = (100, 255, 100)
    FLIPPER_DARK = (0, 150, 0)
    WHITE = (255, 255, 255)
    LIGHT_BLUE = (200, 220, 255)
    
    px = CELL_SIZE // 10
    
    # Water extends beyond turtle boundaries - add padding to surface so it's not clipped
    water_extend = px * 2  # Extend 2 pixels on each side
    
    # Create surface wider to accommodate water extension
    base_surf = pygame.Surface((CELL_SIZE * width + water_extend * 2, CELL_SIZE))
    base_surf.fill((0, 0, 0))
    base_surf.set_colorkey((0, 0, 0))
    
    y_offset = 0
    
    # Determine HORIZONTAL clipping based on dive state (water level covering from left/right sides)
    # x_min and x_max define which horizontal columns (0-9) are visible
    # Smooth progression with 2-column increments: 10 -> 8 -> 6 -> 4 -> 0 -> 2 -> 4 -> 6 -> (10)
    if dive_state == 'normal':
        x_min, x_max = 0, 10  # Full turtle visible (10 columns)
    elif dive_state == 'going_down_1':
        x_min, x_max = 1, 9  # Water covering edges (8 columns)
    elif dive_state == 'going_down_2':
        x_min, x_max = 2, 8  # Water level rising (6 columns)
    elif dive_state == 'going_down_3':
        x_min, x_max = 3, 7  # Mostly covered (4 columns)
    elif dive_state == 'underwater':
        x_min, x_max = 10, 0  # Completely hidden (0 columns)
    elif dive_state == 'coming_up_1':
        x_min, x_max = 4, 6  # Just middle showing (2 columns)
    elif dive_state == 'coming_up_2':
        x_min, x_max = 3, 7  # More visible (4 columns)
    elif dive_state == 'coming_up_3':
        x_min, x_max = 2, 8  # Nearly surfaced (6 columns)
    else:
        x_min, x_max = 0, 10
    
    for i in range(width):
        # For multiple turtles, use reduced spacing with wider sprites to fill gaps
        if width == 1:
            x_offset = i * CELL_SIZE + water_extend  # Add padding for water extension
        else:
            # Use reduced spacing between horizontal turtles
            overlap = px * 0  # No overlap for horizontal turtles
            x_offset = i * (CELL_SIZE - overlap) + water_extend  # Add padding for water extension
        
        # If fully underwater, skip turtle body entirely and only draw bubbles later
        if dive_state == 'underwater':
            continue
        
        # Draw turtle with clipping (only draw columns x_min to x_max for dive effect)
        draw_full_turtle(base_surf, x_offset, y_offset, px, frame, direction='right', x_min=x_min, x_max=x_max)
        
    # === WATER EFFECTS (white splashes/bubbles around diving turtles) ===
    # Draw water effects for all turtles (including underwater)
    if dive_state in ['going_down_1', 'going_down_2', 'going_down_3', 'coming_up_1', 'coming_up_2', 'coming_up_3', 'underwater']:
        # Water splash colors
        WATER_WHITE = (255, 255, 255)
        WATER_BLUE = (180, 220, 255)
        
        for i in range(width):
            # Calculate x_offset for each turtle (with padding for water extension)
            if width == 1:
                x_offset = i * CELL_SIZE + water_extend
            else:
                overlap = px * 0  # No overlap for horizontal turtles
                x_offset = i * (CELL_SIZE - overlap) + water_extend
            
            if dive_state == 'going_down_1':
                # Initial splash - small white ripples around top edges
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*2, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*7, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*1, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*8, y_offset + px*2, px*1, px*1)
            
            elif dive_state == 'going_down_2':
                # Bigger splash as turtle goes deeper - more white around edges
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*1, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*8, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*2, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*7, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*0, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*9, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*1, y_offset + px*4, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*8, y_offset + px*4, px*1, px*1)
            
            elif dive_state == 'going_down_3':
                # Almost fully submerged - heavy water splashes all around
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*0, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*9, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*1, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*8, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*2, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*7, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*0, y_offset + px*4, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*9, y_offset + px*4, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*1, y_offset + px*5, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*8, y_offset + px*5, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*6, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*6, px*1, px*1)
            
            elif dive_state == 'underwater':
                # Subtle animated bubbles - small clusters that pulse gently
                # Stays centered and reasonable, not expanding to fill entire cell
                
                # Calculate which animation frame we're on (4 frames total)
                frame = int(dive_progress * 4) % 4
                
                # Frame 0: Center bubble cluster
                if frame == 0:
                    # Small central cluster
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*4, px*2, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*5, px*2, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*5, px*1, px*1)
                    # Rising bubbles
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*2, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*5, y_offset + px*1, px*1, px*1)
                
                # Frame 1: Bubbles shift slightly up and out
                elif frame == 1:
                    # Slightly expanded bubble positions
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*3, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*3, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*5, px*2, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*5, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*5, px*1, px*1)
                    # Rising bubbles
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*1, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*1, px*1, px*1)
                
                # Frame 2: More dispersed bubbles
                elif frame == 2:
                    # Bubbles spreading a bit
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*4, y_offset + px*3, px*2, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*4, y_offset + px*6, px*2, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*2, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*7, y_offset + px*4, px*1, px*1)
                    # Rising bubbles higher
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*0, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*5, y_offset + px*0, px*1, px*1)
                
                # Frame 3: Back to compact cluster (loop ready)
                else:
                    # Tighter cluster again
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*5, y_offset + px*4, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*5, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*5, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*4, y_offset + px*6, px*2, px*1)
                    # Rising bubbles
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*2, px*1, px*1)
                    draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*2, px*1, px*1)
            
            elif dive_state == 'coming_up_1':
                # Surface breaking - white splash at top
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*0, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*0, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*2, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*7, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*1, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*8, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*4, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*5, y_offset + px*1, px*1, px*1)
            
            elif dive_state == 'coming_up_2':
                # Splash settling - smaller ripples
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*2, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*7, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*3, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*6, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*1, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*8, y_offset + px*3, px*1, px*1)
            
            elif dive_state == 'coming_up_3':
                # Final settling - minimal ripples
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*3, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_WHITE, x_offset + px*6, y_offset + px*1, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*2, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*7, y_offset + px*2, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*1, y_offset + px*3, px*1, px*1)
                draw_pixel_block(base_surf, WATER_BLUE, x_offset + px*8, y_offset + px*3, px*1, px*1)
    
    # Flip horizontally for right-facing turtles (base sprite faces left)
    if direction == 'right':
        flipped = pygame.transform.flip(base_surf, True, False)
        flipped.set_colorkey((0, 0, 0))
        return flipped
    
    return base_surf

def create_relaxed_frog_sprite():
    """Create relaxed/sitting green frog for goal slots with ENHANCED RELAXATION DETAILS"""
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE))
    surf.fill((0, 0, 0))
    surf.set_colorkey((0, 0, 0))
    
    px = CELL_SIZE // 10
    
    # Enhanced color palette for relaxed frog
    RELAX_LIGHT = (150, 255, 150)
    RELAX_MID = (120, 240, 120)
    BELLY_LIGHT = (255, 255, 200)
    BELLY_MID = (240, 240, 180)
    EYELID_COLOR = (80, 200, 80)
    
    # === WIDER RELAXED SITTING POSE ===
    
    # Body (wider, lower, more relaxed posture)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*2, px*4, px*6, px*4)  # Main body (wider)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*3, px*3, px*4, px*1)  # Upper body
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*4, px*2, px*2, px*1)  # Top head
    
    # Body highlights for roundness
    draw_pixel_block(surf, RELAX_LIGHT, px*3, px*3, px*1, px*1)  # Left shoulder highlight
    draw_pixel_block(surf, RELAX_LIGHT, px*6, px*3, px*1, px*1)  # Right shoulder highlight
    draw_pixel_block(surf, RELAX_LIGHT, px*4, px*2, px*2, px*1)  # Head top highlight
    
    # Body shadows for depth
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*7, px*6, px*1)  # Bottom shadow
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*4, px*1, px*1)  # Left side shadow
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*7, px*4, px*1, px*1)  # Right side shadow
    
    # === CONTENT/SLEEPY EYES WITH EYELIDS ===
    
    # Left eye (content, half-closed)
    draw_pixel_block(surf, FROG_YELLOW, px*2, px*3, px*2, px*2)  # Eye base
    draw_pixel_block(surf, EYELID_COLOR, px*2, px*3, px*2, px*1)  # Upper eyelid (half-closed)
    draw_pixel_block(surf, BLACK, px*3, px*4, px*1, px*1)  # Pupil (smaller, relaxed)
    draw_pixel_block(surf, WHITE, px*2, px*3, px*1, px*1)  # Tiny highlight
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*4, px*2, px*1)  # Lower lid line
    
    # Right eye (content, half-closed) - MIRROR
    draw_pixel_block(surf, FROG_YELLOW, px*6, px*3, px*2, px*2)  # Eye base
    draw_pixel_block(surf, EYELID_COLOR, px*6, px*3, px*2, px*1)  # Upper eyelid (half-closed)
    draw_pixel_block(surf, BLACK, px*6, px*4, px*1, px*1)  # Pupil (smaller, relaxed)
    draw_pixel_block(surf, WHITE, px*7, px*3, px*1, px*1)  # Tiny highlight (mirror)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*6, px*4, px*2, px*1)  # Lower lid line
    
    # === SOFT BELLY SHADING WITH GRADIENT ===
    
    # Multi-layer belly gradient (lighter in center, darker at edges)
    draw_pixel_block(surf, BELLY_LIGHT, px*4, px*5, px*2, px*2)  # Center (brightest)
    draw_pixel_block(surf, BELLY_MID, px*3, px*5, px*1, px*2)  # Left gradient
    draw_pixel_block(surf, BELLY_MID, px*6, px*5, px*1, px*2)  # Right gradient (mirror)
    draw_pixel_block(surf, WHITE, px*4, px*5, px*2, px*1)  # Top highlight strip
    draw_pixel_block(surf, BELLY_MID, px*4, px*6, px*2, px*1)  # Lower belly shade
    
    # === DETAILED CONTENT SMILE ===
    
    # Smile (wider, more content)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*3, px*6, px*4, px*1)  # Smile line
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*6, px*1, px*1)  # Left corner
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*7, px*6, px*1, px*1)  # Right corner (mirror)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*3, px*7, px*1, px*1)  # Left smile curve
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*6, px*7, px*1, px*1)  # Right smile curve (mirror)
    
    # === FOLDED LIMBS SHOWING RELAXATION ===
    
    # Left front leg (folded, relaxed to side)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*1, px*5, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, RELAX_MID, px*1, px*5, px*1, px*1)  # Leg highlight
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*0, px*6, px*2, px*2)  # Foot (folded)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*1, px*6, px*1, px*1)  # Fold shadow
    
    # Right front leg (folded, relaxed to side) - MIRROR
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*7, px*5, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, RELAX_MID, px*8, px*5, px*1, px*1)  # Leg highlight (mirror)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*8, px*6, px*2, px*2)  # Foot (folded)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*8, px*6, px*1, px*1)  # Fold shadow (mirror)
    
    # Left back leg (tucked under, visible)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*2, px*6, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, RELAX_MID, px*2, px*6, px*1, px*1)  # Highlight
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*1, px*7, px*2, px*2)  # Foot
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*7, px*1, px*1)  # Tuck shadow
    
    # Right back leg (tucked under, visible) - MIRROR
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*6, px*6, px*2, px*2)  # Upper leg
    draw_pixel_block(surf, RELAX_MID, px*7, px*6, px*1, px*1)  # Highlight (mirror)
    draw_pixel_block(surf, ARRIVED_FROG_GREEN, px*7, px*7, px*2, px*2)  # Foot
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*7, px*7, px*1, px*1)  # Tuck shadow (mirror)
    
    # === PERCH SHADOW (tying into lily pad) ===
    
    # Shadow underneath frog (connects to lily pad)
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*3, px*8, px*4, px*1)  # Main shadow
    draw_pixel_block(surf, (40, 120, 40), px*4, px*8, px*2, px*1)  # Darker center shadow
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*2, px*8, px*1, px*1)  # Left shadow edge
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*7, px*8, px*1, px*1)  # Right shadow edge (mirror)
    
    # Additional relaxation details
    # Nostrils
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*4, px*5, px*1, px*1)  # Left nostril
    draw_pixel_block(surf, ARRIVED_FROG_DARK, px*5, px*5, px*1, px*1)  # Right nostril (mirror)
    
    # Rotate 180 degrees so frog faces downward
    rotated = pygame.transform.rotate(surf, 180)
    rotated.set_colorkey((0, 0, 0))
    return rotated

def create_goal_sprite(occupied=False):
    """Create high-res detailed Atari-style goal slot sprite (lily pad) with ENHANCED DETAILS"""
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE))
    surf.fill((0, 0, 0))
    surf.set_colorkey((0, 0, 0))
    
    px = CELL_SIZE // 10
    
    if occupied:
        # Show relaxed frog sitting in the goal
        return create_relaxed_frog_sprite()
    else:
        # === EMPTY LILY PAD with green colors ===
        
        # Green color palette for lily pad (NO PURPLE!)
        PAD_DARK_GREEN = (0, 120, 60)
        PAD_MID_GREEN = (0, 180, 90)
        PAD_LIGHT_GREEN = (100, 220, 150)
        PAD_BRIGHT_GREEN = (150, 255, 200)
        VEIN_DARK_GREEN = (0, 100, 50)
        WATER_SHIMMER = (200, 255, 255)
        WATER_BLUE = (100, 200, 255)
        
        # === MORE ORGANIC LILY PAD SHAPE (rounded, natural) ===
        
        # Outermost ring (dark green - shadow)
        draw_pixel_block(surf, PAD_DARK_GREEN, px*2, px*2, px*6, px*6)  # Main body
        draw_pixel_block(surf, PAD_DARK_GREEN, px*3, px*1, px*4, px*1)  # Top extension
        draw_pixel_block(surf, PAD_DARK_GREEN, px*3, px*8, px*4, px*1)  # Bottom extension
        draw_pixel_block(surf, PAD_DARK_GREEN, px*1, px*3, px*1, px*4)  # Left extension
        draw_pixel_block(surf, PAD_DARK_GREEN, px*8, px*3, px*1, px*4)  # Right extension
        
        # Outer organic corners (rounded)
        draw_pixel_block(surf, PAD_DARK_GREEN, px*2, px*1, px*1, px*1)  # Top-left
        draw_pixel_block(surf, PAD_DARK_GREEN, px*7, px*1, px*1, px*1)  # Top-right
        draw_pixel_block(surf, PAD_DARK_GREEN, px*2, px*8, px*1, px*1)  # Bottom-left
        draw_pixel_block(surf, PAD_DARK_GREEN, px*7, px*8, px*1, px*1)  # Bottom-right
        
        # === MULTI-RING GREENS (various shades for depth) ===
        
        # Mid-outer ring (mid green - main lily pad color)
        draw_pixel_block(surf, PAD_MID_GREEN, px*3, px*3, px*4, px*4)  # Core
        draw_pixel_block(surf, PAD_MID_GREEN, px*4, px*2, px*2, px*1)  # Top
        draw_pixel_block(surf, PAD_MID_GREEN, px*4, px*7, px*2, px*1)  # Bottom
        draw_pixel_block(surf, PAD_MID_GREEN, px*2, px*4, px*1, px*2)  # Left
        draw_pixel_block(surf, PAD_MID_GREEN, px*7, px*4, px*1, px*2)  # Right
        
        # Lighter green highlights (top-left lighting)
        draw_pixel_block(surf, PAD_BRIGHT_GREEN, px*3, px*2, px*2, px*1)  # Top-left highlight
        draw_pixel_block(surf, PAD_BRIGHT_GREEN, px*2, px*3, px*1, px*1)  # Left highlight
        draw_pixel_block(surf, PAD_LIGHT_GREEN, px*4, px*3, px*2, px*1)  # Mid highlight
        draw_pixel_block(surf, PAD_LIGHT_GREEN, px*3, px*4, px*1, px*1)  # Mid-left
        
        # Darker green shadows (bottom-right)
        draw_pixel_block(surf, PAD_DARK_GREEN, px*6, px*6, px*2, px*1)  # Bottom-right shadow
        draw_pixel_block(surf, PAD_DARK_GREEN, px*7, px*5, px*1, px*1)  # Right shadow
        draw_pixel_block(surf, PAD_DARK_GREEN, px*5, px*7, px*2, px*1)  # Bottom shadow
        
        # === ENHANCED VEIN PATTERNS (more branches, organic) ===
        
        # Main central veins (cross pattern)
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*5, px*2, px*1, px*6)  # Vertical main vein
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*2, px*5, px*6, px*1)  # Horizontal main vein
        
        # Primary branch veins (4 directions from center)
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*4, px*3, px*1, px*2)  # Upper-left branch
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*6, px*3, px*1, px*2)  # Upper-right branch
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*4, px*6, px*1, px*2)  # Lower-left branch
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*6, px*6, px*1, px*2)  # Lower-right branch
        
        # Secondary branch veins (smaller, more detailed)
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*3, px*3, px*1, px*1)  # Top-left minor
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*7, px*3, px*1, px*1)  # Top-right minor
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*3, px*6, px*1, px*1)  # Bottom-left minor
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*7, px*6, px*1, px*1)  # Bottom-right minor
        
        # Tertiary tiny veins (very detailed)
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*3, px*4, px*1, px*1)  # Left fine vein
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*6, px*4, px*1, px*1)  # Right fine vein
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*4, px*4, px*1, px*1)  # Upper center
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*4, px*6, px*1, px*1)  # Lower center
        
        # === CENTER TARGET (darker) ===
        
        draw_pixel_block(surf, BLACK, px*4, px*4, px*2, px*2)  # Dark center target
        draw_pixel_block(surf, PAD_DARK_GREEN, px*4, px*5, px*1, px*1)  # Center depth
        
        # === SPARKLED WATER SHEEN EFFECT ===
        
        # Water shimmer spots (scattered around edges)
        draw_pixel_block(surf, WATER_SHIMMER, px*2, px*2, px*1, px*1)  # Top-left shimmer
        draw_pixel_block(surf, WATER_BLUE, px*3, px*2, px*1, px*1)  # Top shimmer
        draw_pixel_block(surf, WATER_SHIMMER, px*7, px*2, px*1, px*1)  # Top-right shimmer
        draw_pixel_block(surf, WATER_BLUE, px*1, px*4, px*1, px*1)  # Left shimmer
        draw_pixel_block(surf, WATER_SHIMMER, px*8, px*5, px*1, px*1)  # Right shimmer
        draw_pixel_block(surf, WATER_BLUE, px*2, px*7, px*1, px*1)  # Bottom-left shimmer
        draw_pixel_block(surf, WATER_SHIMMER, px*6, px*7, px*1, px*1)  # Bottom-right shimmer
        
        # Additional sparkle highlights (smaller, brighter)
        draw_pixel_block(surf, WHITE, px*3, px*1, px*1, px*1)  # Bright top sparkle
        draw_pixel_block(surf, WHITE, px*1, px*3, px*1, px*1)  # Bright left sparkle
        draw_pixel_block(surf, WATER_SHIMMER, px*7, px*7, px*1, px*1)  # Bottom sparkle
        
        # === LILY PAD NOTCH (characteristic V-cut with depth) ===
        
        # Notch cut (bottom center)
        draw_pixel_block(surf, BLACK, px*5, px*8, px*1, px*2)  # Main notch opening
        draw_pixel_block(surf, BLACK, px*4, px*8, px*1, px*1)  # Left notch edge
        draw_pixel_block(surf, BLACK, px*6, px*8, px*1, px*1)  # Right notch edge
        
        # Notch shading for depth
        draw_pixel_block(surf, PAD_DARK_GREEN, px*4, px*7, px*1, px*1)  # Left notch shadow
        draw_pixel_block(surf, PAD_DARK_GREEN, px*6, px*7, px*1, px*1)  # Right notch shadow
        draw_pixel_block(surf, VEIN_DARK_GREEN, px*5, px*7, px*1, px*1)  # Notch depth line
        
        # === EDGE DEFINITION (organic rim) ===
        
        # Darker edge definition for organic shape
        draw_pixel_block(surf, PAD_DARK_GREEN, px*2, px*1, px*1, px*1)  # Top-left edge
        draw_pixel_block(surf, PAD_DARK_GREEN, px*7, px*1, px*1, px*1)  # Top-right edge
        draw_pixel_block(surf, PAD_DARK_GREEN, px*1, px*2, px*1, px*1)  # Left-top edge
        draw_pixel_block(surf, PAD_DARK_GREEN, px*8, px*2, px*1, px*1)  # Right-top edge
        draw_pixel_block(surf, PAD_DARK_GREEN, px*1, px*7, px*1, px*1)  # Left-bottom edge
        draw_pixel_block(surf, PAD_DARK_GREEN, px*8, px*7, px*1, px*1)  # Right-bottom edge
    
    return surf

def get_sprite(sprite_type, **kwargs):
    """Get cached sprite or create if doesn't exist"""
    cache_key = (sprite_type, tuple(sorted(kwargs.items())))
    
    if cache_key not in _sprite_cache:
        if sprite_type == 'frog':
            direction = kwargs.get('direction', 'up')
            base_sprite = create_frog_sprite()
            
            if direction == 'up':
                _sprite_cache[cache_key] = base_sprite
            elif direction == 'down':
                rotated = pygame.transform.rotate(base_sprite, 180)
                rotated.set_colorkey((0, 0, 0))
                _sprite_cache[cache_key] = rotated
            elif direction == 'left':
                rotated = pygame.transform.rotate(base_sprite, 90)
                rotated.set_colorkey((0, 0, 0))
                _sprite_cache[cache_key] = rotated
            elif direction == 'right':
                rotated = pygame.transform.rotate(base_sprite, -90)
                rotated.set_colorkey((0, 0, 0))
                _sprite_cache[cache_key] = rotated
            else:
                _sprite_cache[cache_key] = base_sprite
        elif sprite_type == 'car':
            _sprite_cache[cache_key] = create_car_sprite(kwargs.get('width', 2), kwargs.get('color_index', 0))
        elif sprite_type == 'log':
            _sprite_cache[cache_key] = create_log_sprite(kwargs.get('width', 3))
        elif sprite_type == 'turtle':
            # Turtles are now drawn horizontally from the start - no rotation needed
            _sprite_cache[cache_key] = create_turtle_sprite(
                kwargs.get('width', 3), 
                kwargs.get('frame', 0),
                kwargs.get('dive_state', 'surface'),
                kwargs.get('dive_progress', 0.0),
                kwargs.get('direction', 'left')
            )
        elif sprite_type == 'goal':
            _sprite_cache[cache_key] = create_goal_sprite(kwargs.get('occupied', False))
    
    return _sprite_cache[cache_key]
