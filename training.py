"""Training module for single-level Frogger Q-learning"""

import pygame
import sys
import random
import os
from constants import GRID_ROWS
from q_agent import QAgent
from game_state import GameState
from render import draw_game


def run_training_for_level(level, episodes_per_level, render, q_table_file, progress_queue=None, stop_event=None):
    """
    Run training for a single Frogger level.
    
    Args:
        level: The Frogger level to train on (1-based)
        episodes_per_level: Number of training episodes to run
        render: Whether to render graphics (usually False for workers)
        q_table_file: Path to Q-table file for this level
        progress_queue: Optional multiprocessing.Queue for progress updates
        stop_event: Optional multiprocessing.Event to signal graceful shutdown
    
    Returns:
        dict: Final training statistics
    """
    episode_count = 0
    
    try:
        if not render:
            os.environ['SDL_VIDEODRIVER'] = 'dummy'
        
        pygame.init()
        
        if render:
            from constants import SCREEN_WIDTH, SCREEN_HEIGHT
            screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption(f'Frogger Q-Lambda - Level {level}')
            font = pygame.font.SysFont(None, 24)
        else:
            screen = None
            font = None
        
        random.seed(42 + level)
        
        actions = ['up', 'down', 'left', 'right']
        
        agent = QAgent(
            actions=actions,
            alpha=0.6,
            gamma=0.9999,
            lambda_=0.6,
            epsilon=1.0,
            epsilon_decay=0.9995,
            min_epsilon=0.08,
            initial_epsilon=1.0
        )
        
        agent.load_q_table(q_table_file)
        
        furthest_row_ever = GRID_ROWS - 1
        
        SIMULATED_DT = 1.0 / 7.0
        
        agent.reset_epsilon()
        
        if progress_queue:
            progress_queue.put({
                'level': level,
                'episode': 0,
                'reward': 0,
                'epsilon': agent.epsilon,
                'status': 'running'
            })
        
        for ep in range(episodes_per_level):
            if stop_event and stop_event.is_set():
                print(f"[Level {level}] Graceful shutdown requested, saving Q-table...")
                agent.save_q_table(q_table_file)
                if progress_queue:
                    progress_queue.put({
                        'level': level,
                        'episode': episode_count,
                        'reward': 0,
                        'epsilon': agent.epsilon,
                        'status': 'stopped'
                    })
                break
            
            episode_count += 1
            state = GameState(initial_level=level, fixed_level=True)
            total_reward = 0
            current_time = 0
            move_timer = 0
            furthest_row_this_episode = state.frog.grid_y
            
            while True:
                dt = SIMULATED_DT
                current_time += dt
                move_timer += dt
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        agent.save_q_table(q_table_file)
                        pygame.quit()
                        sys.exit()
                
                action_taken = False
                current_state = None
                current_position = None
                action = None
                
                if move_timer >= 0.12:
                    current_state, current_position = state.get_gamestate()
                    
                    if episode_count <= 2 and render:
                        decision_count = int(current_time / 0.12)
                        if decision_count % 10 == 0:
                            print(f"\n=== Level {level}, Episode {episode_count}, Decision #{decision_count}, Frog at ({state.frog.grid_x:.1f}, {state.frog.grid_y}) ===")
                            for row_idx, row in enumerate(current_state):
                                row_str = ''.join(['█' if cell == 1 else '·' for cell in row])
                                print(f"Row {row_idx:2d}: {row_str}")
                            print(f"Lives: {state.frog.lives}, Score: {state.score}, Time: {state.time:.1f}")
                    
                    action, is_exploration, q_values = agent.choose_action(current_state, current_position, state.level)
                    state.frog.request_move(action, current_time)
                    move_timer = 0
                    action_taken = True
                
                previous_lives = state.frog.lives
                state.frog.update(dt, current_time)
                state.update(dt)
                
                if state.frog.grid_y < furthest_row_this_episode:
                    furthest_row_this_episode = state.frog.grid_y
                    if furthest_row_this_episode < furthest_row_ever:
                        furthest_row_ever = furthest_row_this_episode
                
                reward, goal_reached = state.get_reward()
                
                next_state, next_position = state.get_gamestate()
                
                if state.is_terminal() and state.win:
                    reward = 10000
                
                total_reward += reward
                
                if action_taken:
                    agent.update(
                        state=current_state,
                        position=current_position,
                        action=action,
                        reward=reward,
                        next_state=next_state,
                        next_position=next_position,
                        level=state.level,
                        next_level=state.level,
                        done=state.is_terminal()
                    )
                
                if (state.frog.lives < previous_lives) and not state.game_over:
                    agent.reset_traces(state.level)
                if goal_reached:
                    agent.reset_traces(state.level)
                
                if render and screen and font:
                    draw_game(screen, state, render=render, font=font)
                
                if state.is_terminal():
                    goals_reached = sum(1 for slot in state.arrived_slots if slot.occupied)
                    
                    agent.decay_epsilon()
                    
                    if episode_count % 100 == 0:
                        agent.save_q_table(q_table_file)
                        
                        if progress_queue:
                            progress_queue.put({
                                'level': level,
                                'episode': episode_count,
                                'reward': total_reward,
                                'epsilon': agent.epsilon,
                                'furthest_row': furthest_row_ever,
                                'goals': goals_reached,
                                'status': 'running'
                            })
                    
                    break
        
        agent.save_q_table(q_table_file)
        
        if progress_queue:
            progress_queue.put({
                'level': level,
                'episode': episode_count,
                'reward': 0,
                'epsilon': agent.epsilon,
                'furthest_row': furthest_row_ever,
                'q_table_size': sum(len(agent.Q.get(l, {})) for l in agent.Q),
                'status': 'done'
            })
        
        return {
            'level': level,
            'episodes': episode_count,
            'furthest_row': furthest_row_ever,
            'epsilon': agent.epsilon,
            'q_table_size': sum(len(agent.Q.get(l, {})) for l in agent.Q)
        }
    
    except Exception as e:
        if progress_queue:
            progress_queue.put({
                'level': level,
                'episode': episode_count,
                'error': str(e),
                'status': 'error'
            })
        raise
