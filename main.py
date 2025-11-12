import pygame
import sys
import argparse
import random
import os
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, GAMETIME, GRID_ROWS
from q_agent import QAgent
from game_state import GameState
from render import draw_game, draw_game_over_screen
from sprite_assets import clear_sprite_cache
import time

def main(mode, render, max_levels, episodes_per_level, screen, font, start_level=1):
    if mode != 'ai':
        random.seed(42)
    
    if mode == 'train':
        FPS = 10000
    elif mode == 'keyboard':
        FPS = 30
    else:
        FPS = 30

    if mode == 'train':
        actions = ['up', 'down', 'left', 'right']
        
        agent = QAgent(actions=actions, alpha=0.6, gamma=0.9999, lambda_=0.6,
                       epsilon=1.0, epsilon_decay=0.9995, min_epsilon=0.08, initial_epsilon=1.0)
        
        q_table_file = 'q_table.pkl'
        agent.load_q_table(q_table_file)

        episode_count = 0
        furthest_row_ever = GRID_ROWS - 1
        
        SIMULATED_DT = 1.0 / 7.0

        for lvl in range(1, max_levels + 1):
            agent.reset_epsilon()
            for ep in range(episodes_per_level):
                episode_count += 1
                state = GameState(initial_level=lvl, fixed_level=True)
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
                            agent.save_q_table()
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
                                print(f"\n=== Episode {episode_count}, Decision #{decision_count}, Frog at ({state.frog.grid_x:.1f}, {state.frog.grid_y}) ===")
                                for row_idx, row in enumerate(current_state):
                                    row_str = ''.join(['█' if cell == 1 else '·' for cell in row])
                                    print(f"Row {row_idx:2d}: {row_str}")
                                print(f"Lives: {state.frog.lives}, Score: {state.score}, Time: {state.time:.1f}")
                                print(f"Platforms: {len(state.platforms)}, Cars: {len(state.enemies)}")
                        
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
                    
                    if goal_reached:
                        goals_count = sum(1 for slot in state.arrived_slots if slot.occupied)
                        print(f"Goal {goals_count}/5 reached! Reward: {reward:.1f}")
                    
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
                        print(f'Level {lvl}, Episode {episode_count}: Score = {state.score}, Goals = {goals_reached}/5, Total Reward = {total_reward}, Epsilon = {agent.epsilon:.4f}')
                        agent.save_q_table(q_table_file)
                        
                        agent.decay_epsilon()
                        
                        if episode_count % 1000 == 0:
                            print(f"\nPROGRESS REPORT (Episode {episode_count}):")
                            print(f"   Best row reached: Row {furthest_row_ever} (0=goal, {GRID_ROWS-1}=start)")
                            print(f"   Current epsilon: {agent.epsilon:.4f}")
                            print(f"   Q-table size: {sum(len(agent.Q.get(l, {})) for l in agent.Q)} entries\n")
                        
                        break

        print("Training complete.")
        agent.save_q_table(q_table_file)

    elif mode == 'ai':
        clock = pygame.time.Clock()
        actions = ['up', 'down', 'left', 'right']
        
        agent = QAgent(actions=actions, alpha=0.6, gamma=0.9999, lambda_=0.6,
                       epsilon=0.0, epsilon_decay=0.9995, min_epsilon=0.08, initial_epsilon=0.0)
        
        def load_q_table_for_level(level):
            concurrent_q_table = f'artifacts/q_tables/q_table_level_{level}.pkl'
            if os.path.exists(concurrent_q_table):
                agent.load_q_table(concurrent_q_table)
                q_entries = sum(len(agent.Q.get(l, {})) for l in agent.Q)
                levels_in_table = list(agent.Q.keys())
                print(f"Loaded Q-table for level {level}: {concurrent_q_table}")
                print(f"   Q-table contains {q_entries} entries for levels: {levels_in_table}")
                return True
            
            sequential_q_table = 'q_table.pkl'
            if os.path.exists(sequential_q_table):
                agent.load_q_table(sequential_q_table)
                q_entries = sum(len(agent.Q.get(l, {})) for l in agent.Q)
                levels_in_table = list(agent.Q.keys())
                print(f"Loaded Q-table: {sequential_q_table}")
                print(f"   Q-table contains {q_entries} entries for levels: {levels_in_table}")
                return True
            
            print(f"Warning: No Q-table found for level {level}")
            return False
        
        if not load_q_table_for_level(start_level):
            print(f"Error: No Q-table found for level {start_level}! Train the agent first.")
            pygame.quit()
            sys.exit(1)
        
        print(f"\nAI Demo Mode: Starting at level {start_level}, playing through level {max_levels}")
        print(f"   (Only trained levels will be played)\n")

        random.seed(42 + start_level)
        print(f"Using random seed: {42 + start_level} (matches training for level {start_level})\n")

        state = GameState(initial_level=start_level, fixed_level=False)
        state.frog.lives = 3
        episode_number = 1
        total_reward = 0
        current_time = 0
        move_timer = 0
        current_level = start_level
        
        SIMULATED_DT = 1.0 / 7.0
        accumulator = 0.0

        while True:
            real_dt = clock.tick(FPS) / 1000.0
            accumulator += real_dt
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    agent.save_q_table()
                    pygame.quit()
                    sys.exit()

            if state.level != current_level:
                current_level = state.level
                
                if current_level > max_levels:
                    print(f"\nSUCCESS! Completed all {max_levels} trained levels!")
                    print(f"   Final Score: {state.score}")
                    pygame.quit()
                    sys.exit(0)
                
                if not load_q_table_for_level(current_level):
                    print(f"\nNo Q-table for level {current_level}. Stopping AI demo.")
                    pygame.quit()
                    sys.exit(0)
                
                current_time = 0
                move_timer = 0
                accumulator = 0.0
                
                state.frog.last_move_time = 0
                state.frog.buffered_direction = None
                
                random.seed(42 + current_level)
                print(f"Advanced to Level {current_level}! (Timing reset to match training)")
            
            while accumulator >= SIMULATED_DT:
                dt = SIMULATED_DT
                current_time += dt
                move_timer += dt
                
                if move_timer >= 0.12:
                    current_state, current_position = state.get_gamestate()
                    action, is_exploration, q_values = agent.choose_action(current_state, current_position, state.level)
                    state.frog.request_move(action, current_time)
                    move_timer = 0

                state.frog.update(dt, current_time)
                state.update(dt)
                
                accumulator -= SIMULATED_DT
            
            next_state, next_position = state.get_gamestate()

            if state.is_terminal():
                if state.win:
                    reward, goal_reached = 10000, False
                else:
                    reward, goal_reached = 0, False
            else:
                reward, goal_reached = state.get_reward()
            
            if goal_reached:
                goals_count = sum(1 for slot in state.arrived_slots if slot.occupied)
                print(f"Goal {goals_count}/5 reached! Reward: {reward:.1f}")

            total_reward += reward

            if render and screen and font:
                draw_game(screen, state, render=render, font=font)

            if state.is_terminal():
                goals_reached = sum(1 for slot in state.arrived_slots if slot.occupied)
                print(f'\nGAME OVER - Episode {episode_number}')
                print(f'   Final Score: {state.score}')
                print(f'   Goals Reached: {goals_reached}/5')
                print(f'   Total Reward: {total_reward}')
                print(f'   Reached Level: {current_level}')
                print(f'\nAI demo finished. Train more to improve performance!')
                pygame.quit()
                sys.exit(0)

    elif mode == 'keyboard':
        clock = pygame.time.Clock()
        state = GameState(initial_level=1, fixed_level=False)
        state.frog.lives = 3
        episode_number = 1
        total_reward = 0
        current_time = 0
        
        while True:
            dt = clock.tick(FPS) / 1000.0
            current_time += dt
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        state.frog.request_move('up', current_time)
                    elif event.key == pygame.K_DOWN:
                        state.frog.request_move('down', current_time)
                    elif event.key == pygame.K_LEFT:
                        state.frog.request_move('left', current_time)
                    elif event.key == pygame.K_RIGHT:
                        state.frog.request_move('right', current_time)

            state.frog.update(dt, current_time)
            
            previous_lives = state.frog.lives
            state.update(dt)
            next_state, next_position = state.get_gamestate()

            if state.is_terminal():
                if state.win:
                    reward, goal_reached = 10000, False
                else:
                    reward, goal_reached = 0, False
            else:
                reward, goal_reached = state.get_reward()
            
            if goal_reached:
                goals_count = sum(1 for slot in state.arrived_slots if slot.occupied)
                print(f"Goal {goals_count}/5 reached! Reward: {reward:.1f}")

            total_reward += reward
            if render and screen and font:
                draw_game(screen, state, render=render, font=font)

            if state.is_terminal():
                if render and screen and font:
                    draw_game_over_screen(screen, state, font)
                    
                    waiting = True
                    while waiting:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif event.type == pygame.KEYDOWN:
                                waiting = False
                                break
                        pygame.time.wait(50)
                
                print(f'Episode {episode_number}: Score = {state.score}, Total Reward = {total_reward}')
                episode_number += 1
                total_reward = 0
                current_time = 0
                state = GameState(initial_level=1, fixed_level=False)
                state.frog.lives = 3

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Frogger Q-Lambda Agent')
    parser.add_argument('--mode', type=str, choices=['train', 'ai', 'keyboard'], required=True, help='Mode: train, ai, or keyboard')
    parser.add_argument('--render', action='store_true', help='Toggle rendering (default disabled)')
    parser.add_argument('--levels', type=int, default=5, help='Number of levels to train through (default: 5)')
    parser.add_argument('--episodes_per_level', type=int, default=10000, help='Number of episodes per level in training (default: 10,000)')
    parser.add_argument('--concurrent', action='store_true', help='Enable concurrent training mode (train mode only)')
    parser.add_argument('--max_workers', type=int, default=None, help='Max concurrent workers for concurrent mode (default: cpu_count)')
    parser.add_argument('--start_level', type=int, default=1, help='Starting level for AI mode (default: 1)')
    args = parser.parse_args()

    if args.mode == 'train' and args.concurrent:
        from concurrent_train import run_concurrent_training
        
        if not args.render:
            os.environ['SDL_VIDEODRIVER'] = 'dummy'
        
        run_concurrent_training(
            max_levels=args.levels,
            episodes_per_level=args.episodes_per_level,
            render=args.render,
            max_workers=args.max_workers,
            artifacts_dir='artifacts/q_tables'
        )
        sys.exit(0)
    
    if not args.render:
        os.environ['SDL_VIDEODRIVER'] = 'dummy'
    
    pygame.init()
    
    clear_sprite_cache()

    if args.render:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Frogger Q-Lambda')
        font = pygame.font.SysFont(None, 24)
    else:
        screen = None
        font = None

    clock = pygame.time.Clock()
    main(mode=args.mode, render=args.render, max_levels=args.levels, episodes_per_level=args.episodes_per_level, screen=screen, font=font, start_level=args.start_level)
