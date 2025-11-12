"""Concurrent training manager for Frogger Q-learning across multiple levels"""

import multiprocessing as mp
import os
import signal
import sys
import queue
from pathlib import Path
from training import run_training_for_level


def worker_process(level, episodes_per_level, render, q_table_file, progress_queue, stop_event):
    """
    Worker process for training a single level.
    
    Args:
        level: The Frogger level to train on
        episodes_per_level: Number of episodes to train
        render: Whether to render graphics
        q_table_file: Path to Q-table file
        progress_queue: Queue for sending progress updates
        stop_event: Event to signal graceful shutdown
    """
    try:
        final_stats = run_training_for_level(
            level=level,
            episodes_per_level=episodes_per_level,
            render=render,
            q_table_file=q_table_file,
            progress_queue=progress_queue,
            stop_event=stop_event
        )
        
        print(f"[Level {level}] Training completed: {final_stats}")
    
    except KeyboardInterrupt:
        print(f"[Level {level}] Worker interrupted")
    except Exception as e:
        print(f"[Level {level}] Worker error: {e}")
        import traceback
        traceback.print_exc()


def run_concurrent_training(max_levels, episodes_per_level, render=False, max_workers=None, artifacts_dir='artifacts/q_tables'):
    """
    Run concurrent training across multiple Frogger levels using multiprocessing.
    
    Args:
        max_levels: Number of levels to train (1 to max_levels)
        episodes_per_level: Number of episodes per level
        render: Whether to render graphics (not recommended for concurrent)
        max_workers: Maximum number of concurrent workers (default: cpu_count)
        artifacts_dir: Directory to store level-specific Q-tables
    """
    Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
    
    if max_workers is None:
        max_workers = mp.cpu_count()
    
    num_workers = min(max_workers, max_levels)
    
    print(f"Starting concurrent training:")
    print(f"  Levels: {max_levels}")
    print(f"  Episodes per level: {episodes_per_level}")
    print(f"  Workers: {num_workers}")
    print(f"  Artifacts: {artifacts_dir}")
    print(f"  Render: {render}")
    print()
    
    progress_queue = mp.Queue()
    stop_event = mp.Event()
    
    active_workers = {}
    level_status = {lvl: {'status': 'pending', 'episode': 0, 'epsilon': 1.0} for lvl in range(1, max_levels + 1)}
    
    pending_levels = list(range(1, max_levels + 1))
    
    def start_worker(level):
        q_table_file = os.path.join(artifacts_dir, f'q_table_level_{level}.pkl')
        
        worker = mp.Process(
            target=worker_process,
            args=(level, episodes_per_level, render, q_table_file, progress_queue, stop_event),
            name=f'Level-{level}-Worker'
        )
        active_workers[level] = worker
        worker.start()
        level_status[level]['status'] = 'starting'
        print(f"[Manager] Started worker for Level {level}")
    
    initial_workers = min(num_workers, len(pending_levels))
    for _ in range(initial_workers):
        level = pending_levels.pop(0)
        start_worker(level)
    
    print(f"Launched {len(active_workers)}/{max_levels} workers (max concurrent: {num_workers})")
    if pending_levels:
        print(f"Queued levels: {pending_levels}")
    print("Monitoring progress (Ctrl+C to stop gracefully)...\n")
    
    try:
        completed_workers = 0
        completed_levels = set()
        
        while completed_workers < max_levels and not stop_event.is_set():
            try:
                update = progress_queue.get(timeout=1.0)
                
                level = update['level']
                status = update['status']
                
                if level in completed_levels:
                    continue
                
                level_status[level].update(update)
                
                if status == 'running':
                    episode = update.get('episode', 0)
                    reward = update.get('reward', 0)
                    epsilon = update.get('epsilon', 1.0)
                    furthest_row = update.get('furthest_row', 12)
                    goals = update.get('goals', 0)
                    
                    print(f"[Level {level}] Episode {episode}: Reward={reward:.1f}, Goals={goals}/5, Epsilon={epsilon:.4f}, Best Row={furthest_row}")
                
                elif status == 'done':
                    episode = update.get('episode', 0)
                    epsilon = update.get('epsilon', 0)
                    furthest_row = update.get('furthest_row', 12)
                    q_table_size = update.get('q_table_size', 0)
                    
                    print(f"[Level {level}] COMPLETED: {episode} episodes, Epsilon={epsilon:.4f}, Best Row={furthest_row}, Q-table={q_table_size} entries")
                    
                    completed_levels.add(level)
                    completed_workers += 1
                    
                    if level in active_workers:
                        active_workers[level].join(timeout=2)
                        del active_workers[level]
                    
                    if pending_levels:
                        next_level = pending_levels.pop(0)
                        start_worker(next_level)
                
                elif status == 'error':
                    error = update.get('error', 'Unknown error')
                    print(f"[Level {level}] ERROR: {error}")
                    
                    completed_levels.add(level)
                    completed_workers += 1
                    
                    if level in active_workers:
                        active_workers[level].join(timeout=2)
                        del active_workers[level]
                    
                    if pending_levels:
                        next_level = pending_levels.pop(0)
                        start_worker(next_level)
                
                elif status == 'stopped':
                    episode = update.get('episode', 0)
                    print(f"[Level {level}] STOPPED: {episode} episodes completed before shutdown")
                    
                    completed_levels.add(level)
                    completed_workers += 1
                    
                    if level in active_workers:
                        active_workers[level].join(timeout=2)
                        del active_workers[level]
                
            except queue.Empty:
                pass
            
            for level, worker in list(active_workers.items()):
                if not worker.is_alive() and level not in completed_levels:
                    print(f"WARNING: [Level {level}] Worker terminated unexpectedly")
                    level_status[level]['status'] = 'error'
                    
                    completed_levels.add(level)
                    completed_workers += 1
                    
                    worker.join(timeout=2)
                    del active_workers[level]
                    
                    if pending_levels:
                        next_level = pending_levels.pop(0)
                        start_worker(next_level)
    
    except KeyboardInterrupt:
        print("\n\nKeyboard interrupt received - initiating graceful shutdown...")
        print("Workers will save Q-tables and terminate cleanly...")
        
        stop_event.set()
        
        print("Waiting for workers to finish...")
        for level, worker in active_workers.items():
            worker.join(timeout=10)
            if worker.is_alive():
                print(f"WARNING: [Level {level}] Worker did not terminate gracefully, forcing termination")
                worker.terminate()
                worker.join()
    
    print("\nCleaning up workers...")
    for level, worker in active_workers.items():
        if worker.is_alive():
            worker.join(timeout=5)
            if worker.is_alive():
                worker.terminate()
                worker.join()
    
    print("\n" + "="*60)
    print("CONCURRENT TRAINING SUMMARY")
    print("="*60)
    for level in range(1, max_levels + 1):
        status_info = level_status[level]
        print(f"Level {level}: {status_info['status'].upper()} - Episode {status_info.get('episode', 0)}, Epsilon {status_info.get('epsilon', 1.0):.4f}")
    print("="*60)
    print("\nConcurrent training session complete.")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Concurrent Frogger Q-learning trainer')
    parser.add_argument('--levels', type=int, default=5, help='Number of levels to train (default: 5)')
    parser.add_argument('--episodes_per_level', type=int, default=10000, help='Episodes per level (default: 10000)')
    parser.add_argument('--render', action='store_true', help='Render graphics (not recommended for concurrent)')
    parser.add_argument('--max_workers', type=int, default=None, help='Max concurrent workers (default: cpu_count)')
    parser.add_argument('--artifacts_dir', type=str, default='artifacts/q_tables', help='Directory for Q-tables')
    
    args = parser.parse_args()
    
    run_concurrent_training(
        max_levels=args.levels,
        episodes_per_level=args.episodes_per_level,
        render=args.render,
        max_workers=args.max_workers,
        artifacts_dir=args.artifacts_dir
    )
