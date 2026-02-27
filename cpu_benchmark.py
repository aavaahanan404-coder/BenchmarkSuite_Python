import pygame
import multiprocessing
import time
import sys
import os
import benchmark_methods

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1024, 768
BG_COLOR = (30, 30, 30)
TEXT_COLOR = (255, 255, 255)
ACCENT_COLOR = (0, 200, 255)
BTN_HOVER_COLOR = (50, 50, 50)
PANEL_COLOR = (40, 40, 40)

# Fonts
FONT_MAIN = pygame.font.SysFont("Segoe UI", 24)
FONT_TITLE = pygame.font.SysFont("Segoe UI", 40, bold=True)
FONT_SMALL = pygame.font.SysFont("Consolas", 16)

# Benchmark List
BENCHMARKS = [
    ("Prime Numbers", benchmark_methods.PrimeBenchmark, 50000),
    ("Pi Estimation", benchmark_methods.PiBenchmark, 100000),
    ("Bubble Sort", benchmark_methods.SortBenchmark, 200),
    ("Matrix Multi", benchmark_methods.MatrixBenchmark, 100),
    ("Fibonacci", benchmark_methods.FibonacciBenchmark, 50000),
    ("SHA256 Hash", benchmark_methods.HashingBenchmark, 50000),
    ("FFT Transform", benchmark_methods.FFTBenchmark, 2000),
    ("N-Queens", benchmark_methods.NQueensBenchmark, 500), # N solutions
    ("Mandelbrot", benchmark_methods.MandelbrotBenchmark, 10000), # N pixels
    ("Game of Life", benchmark_methods.LifeBenchmark, 500), # N generations
    ("Ray Casting", benchmark_methods.RayCastingBenchmark, 1000), # N frames
    ("Image Conv", benchmark_methods.ConvolutionBenchmark, 500), # N passes
    ("A* Pathfinding", benchmark_methods.PathfindingBenchmark, 200), # N solves
    ("Sudoku Solver", benchmark_methods.SudokuBenchmark, 1000), # N solves
    ("Compression", benchmark_methods.CompressionBenchmark, 10000), # N operations
    ("RSA KeyGen", benchmark_methods.RSABenchmark, 1000), # N keys
]

# Worker Function for Multiprocessing
def run_benchmark_worker(bench_class, n, chunk_size, queue):
    """
    Worker process to run a benchmark instance.
    Reports progress to queue.
    """
    bench = bench_class(n)
    bench.start()
    while not bench.completed:
        done = bench.run_chunk(chunk_size)
        queue.put((os.getpid(), bench.get_progress(), bench.completed))
        if done:
            break
    return bench.result

class Button:
    def __init__(self, x, y, w, h, text, action=None, param=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action = action
        self.param = param
        self.hover = False

    def draw(self, screen):
        color = BTN_HOVER_COLOR if self.hover else PANEL_COLOR
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, ACCENT_COLOR, self.rect, 2)
        
        txt_surf = FONT_MAIN.render(self.text, True, TEXT_COLOR)
        screen.blit(txt_surf, (self.rect.centerx - txt_surf.get_width()//2, self.rect.centery - txt_surf.get_height()//2))

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.hover and self.action:
                return self.action(self.param)
        return None

class Slider:
    def __init__(self, x, y, w, h, min_val, max_val, initial_val, label=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.label = label
        self.dragging = False
        self.hover = False
        
        # Handle dimensions
        self.track_height = 6
        self.handle_radius = 12
        
    def get_handle_x(self):
        """Calculate handle X position based on current value"""
        ratio = (self.value - self.min_val) / max(1, self.max_val - self.min_val)
        return self.rect.x + int(ratio * self.rect.width)
    
    def set_value_from_x(self, x):
        """Set value based on X position"""
        ratio = max(0, min(1, (x - self.rect.x) / self.rect.width))
        self.value = int(self.min_val + ratio * (self.max_val - self.min_val))
    
    def draw(self, screen):
        # Draw label
        if self.label:
            label_surf = FONT_MAIN.render(self.label, True, TEXT_COLOR)
            screen.blit(label_surf, (self.rect.x, self.rect.y - 30))
        
        # Draw track
        track_y = self.rect.centery - self.track_height // 2
        track_rect = pygame.Rect(self.rect.x, track_y, self.rect.width, self.track_height)
        pygame.draw.rect(screen, (60, 60, 60), track_rect, border_radius=3)
        
        # Draw filled portion
        handle_x = self.get_handle_x()
        filled_width = handle_x - self.rect.x
        if filled_width > 0:
            filled_rect = pygame.Rect(self.rect.x, track_y, filled_width, self.track_height)
            pygame.draw.rect(screen, ACCENT_COLOR, filled_rect, border_radius=3)
        
        # Draw handle
        handle_color = (255, 255, 255) if self.hover or self.dragging else (200, 200, 200)
        pygame.draw.circle(screen, handle_color, (handle_x, self.rect.centery), self.handle_radius)
        pygame.draw.circle(screen, ACCENT_COLOR, (handle_x, self.rect.centery), self.handle_radius, 2)
        
        # Draw value text
        value_text = FONT_MAIN.render(str(self.value), True, TEXT_COLOR)
        screen.blit(value_text, (self.rect.right + 15, self.rect.centery - value_text.get_height()//2))
        
        # Draw min/max labels
        min_text = FONT_SMALL.render(str(self.min_val), True, (150, 150, 150))
        max_text = FONT_SMALL.render(str(self.max_val), True, (150, 150, 150))
        screen.blit(min_text, (self.rect.x, self.rect.bottom + 5))
        screen.blit(max_text, (self.rect.right - max_text.get_width(), self.rect.bottom + 5))
    
    def handle_event(self, event):
        handle_x = self.get_handle_x()
        handle_rect = pygame.Rect(handle_x - self.handle_radius, 
                                   self.rect.centery - self.handle_radius,
                                   self.handle_radius * 2, 
                                   self.handle_radius * 2)
        
        if event.type == pygame.MOUSEMOTION:
            self.hover = handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos)
            if self.dragging:
                self.set_value_from_x(event.pos[0])
                return True
                
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                if handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos):
                    self.dragging = True
                    self.set_value_from_x(event.pos[0])
                    return True
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
                
        return False

class App:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Ultimate CPU Benchmark")
        self.clock = pygame.time.Clock()
        
        self.state = "MENU"
        self.selected_bench_idx = 0
        self.n_value = "50000"
        self.max_cores = multiprocessing.cpu_count()
        self.selected_cores = 1  # Number of cores to use
        
        # Bench Execution
        self.current_bench_instance = None
        self.bench_start_time = 0
        self.bench_end_time = 0
        self.pool = None
        self.queue = None
        self.workers_progress = {} # PID -> Progress
        
        # Menu Elements
        self.buttons = []
        self.core_slider = None
        self.setup_menu()

    def setup_menu(self):
        self.buttons = []
        # Create grid of buttons for benchmarks
        start_x, start_y = 50, 150
        cols = 4
        w, h = 200, 60
        gap_x, gap_y = 20, 20
        
        for i, (name, cls, def_n) in enumerate(BENCHMARKS):
            r = i // cols
            c = i % cols
            btn = Button(start_x + c*(w+gap_x), start_y + r*(h+gap_y), w, h, name, self.select_bench, i)
            self.buttons.append(btn)
            
        # Core selection slider
        self.core_slider = Slider(50, 600, 400, 40, 1, self.max_cores, self.selected_cores, 
                                   label=f"CPU Cores (Max: {self.max_cores})")
        
        # Run button
        self.buttons.append(Button(WIDTH-250, 670, 200, 50, "Run Benchmark", self.start_benchmark))

    def select_bench(self, idx):
        self.selected_bench_idx = idx
        name, cls, def_n = BENCHMARKS[idx]
        self.n_value = str(def_n)
        # Update selected cores from slider
        self.selected_cores = self.core_slider.value

    def start_benchmark(self, _):
        # Update selected cores from slider
        self.selected_cores = self.core_slider.value
        
        self.state = "RUNNING"
        self.bench_start_time = time.time()
        self.bench_end_time = 0
        self.workers_progress = {}
        
        name, cls, def_n = BENCHMARKS[self.selected_bench_idx]
        n = int(self.n_value)
        
        # Single Core (Visual Mode)
        if self.selected_cores == 1:
            self.current_bench_instance = cls(n)
            self.current_bench_instance.start()
        
        # Multi Core
        else:
            num_workers = self.selected_cores
            self.queue = multiprocessing.Manager().Queue()
            self.pool = multiprocessing.Pool(processes=num_workers)
            
            # Divide work
            # Simple division: each worker does N/workers ? 
            # OR each worker does N (Total throughput = N*workers)
            # Standard bench usually means "Solve workload N" split across cores.
            # But verifying correctness is harder.
            # Let's say N is total work.
            chunk_n = n // num_workers
            if chunk_n == 0: chunk_n = 1
            
            # Correction for remainder
            tasks = []
            for i in range(num_workers):
                tasks.append(chunk_n)
            # Add remainder to last
            tasks[-1] += (n - sum(tasks))
            
            self.result_async = []
            for t_n in tasks:
                # We use a larger internal chunk size for workers to reduce IPC overhead
                r = self.pool.apply_async(run_benchmark_worker, (cls, t_n, max(1, t_n//100), self.queue))
                self.result_async.append(r)
                
    def handle_input(self, event):
        if self.state == "MENU":
            # Handle slider first
            if self.core_slider:
                self.core_slider.handle_event(event)
            
            for btn in self.buttons:
                btn.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.n_value = self.n_value[:-1]
                elif event.unicode.isnumeric():
                    self.n_value += event.unicode
                    
        elif self.state == "RESULTS":
             if event.type == pygame.KEYDOWN:
                 if event.key == pygame.K_SPACE:
                     self.state = "MENU"

    def update(self):
        if self.state == "RUNNING":
            if self.selected_cores == 1:
                if not self.current_bench_instance.completed:
                    # Run a chunk. Adjust chunk size dynamically? 
                    # Fixed for now. 1/100th of N or similar.
                    # We want 60fps, so we need to do work for ~16ms.
                    # Hard to predict.
                    chunk = max(1, int(self.n_value) // 200) 
                    self.current_bench_instance.run_chunk(chunk)
                else:
                    self.finish_benchmark()
            else:
                # Poll queue
                while not self.queue.empty():
                    pid, progress, done = self.queue.get()
                    self.workers_progress[pid] = progress
                
                # Check completion
                if all(r.ready() for r in self.result_async):
                    self.pool.close()
                    self.pool.join()
                    self.finish_benchmark()

    def finish_benchmark(self):
        self.bench_end_time = time.time()
        self.state = "RESULTS"
        
        # Log
        duration = self.bench_end_time - self.bench_start_time
        name = BENCHMARKS[self.selected_bench_idx][0]
        cores = self.selected_cores
        
        # Use absolute path for results file
        result_file = os.path.join(os.path.dirname(__file__), "benchmark_suite_results.txt")
        with open(result_file, "a") as f:
            f.write(f"Method: {name}, N: {self.n_value}, Cores: {cores}, Time: {duration:.4f}s\n")

    def draw_visualization(self):
        # Draw specific visual data based on active benchmark
        if not self.current_bench_instance: return
        
        data = self.current_bench_instance.get_data()
        b_idx = self.selected_bench_idx
        
        # Generic Progress Bar
        progress = self.current_bench_instance.get_progress()
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, HEIGHT-20, WIDTH, 20))
        pygame.draw.rect(self.screen, ACCENT_COLOR, (0, HEIGHT-20, WIDTH * progress, 20))
        
        # Specific Visuals
        viz_rect = pygame.Rect(50, 100, WIDTH-100, HEIGHT-200)
        pygame.draw.rect(self.screen, (20,20,20), viz_rect)
        pygame.draw.rect(self.screen, (100,100,100), viz_rect, 2)
        
        cx, cy = viz_rect.centerx, viz_rect.centery
        
        if b_idx == 0: # Prime - Grid
            grid = data.get("grid", [])
            for i, (num, is_p) in enumerate(grid):
                col = (0, 255, 0) if is_p else (255, 0, 0)
                pygame.draw.rect(self.screen, col, (viz_rect.x + (i%20)*15 + 10, viz_rect.y + (i//20)*15 + 10, 12, 12))
                
        elif b_idx == 1: # Pi - Points
            points = data.get("points", [])
            # Center and scale
            scale = min(viz_rect.width, viz_rect.height) // 2 - 20
            pygame.draw.circle(self.screen, (100,100,100), (cx, cy), scale, 1)
            for x, y, inside in points:
                px = int(cx + x*scale)
                py = int(cy + y*scale)
                col = (0, 255, 0) if inside else (255, 0, 0)
                self.screen.set_at((px, py), col)
                
        elif b_idx == 2: # Sort - Bars
            arr = data.get("arr", [])
            n_len = len(arr)
            if n_len > 0:
                cw = max(1, viz_rect.width // n_len)
                max_val = max(arr)
                for i, val in enumerate(arr):
                    h = (val / max_val) * (viz_rect.height - 20)
                    pygame.draw.rect(self.screen, ACCENT_COLOR, (viz_rect.x + i*cw, viz_rect.bottom - h - 10, cw, h))
        
        elif b_idx == 3: # Matrix - Heatmap
            grid = data.get("grid", [])
            rows = len(grid)
            if rows > 0:
                cols = len(grid[0])
                cw = min(30, viz_rect.width // cols)
                ch = min(30, viz_rect.height // rows)
                for r in range(rows):
                    for c in range(cols):
                        val = grid[r][c]
                        col = (50, 50, 50) if val == -1 else (0, min(255, val*5 + 50), 0)
                        pygame.draw.rect(self.screen, col, (viz_rect.x + c*cw, viz_rect.y + r*ch, cw-1, ch-1))

        elif b_idx == 4: # Fibonacci - Series
            # Draw line graph
            series = data.get("series", [])
            if len(series) > 1:
                max_val = max(series)
                step_x = viz_rect.width / max(1, len(series)-1)
                for i in range(len(series)-1):
                    y1 = viz_rect.bottom - (series[i] / max_val * (viz_rect.height-20))
                    y2 = viz_rect.bottom - (series[i+1] / max_val * (viz_rect.height-20))
                    pygame.draw.line(self.screen, ACCENT_COLOR, (viz_rect.x + i*step_x, y1), (viz_rect.x + (i+1)*step_x, y2), 2)

        elif b_idx == 6: # FFT - Bars
             bars = data.get("bars", [])
             if bars:
                 max_val = max(bars) if max(bars) > 0 else 1
                 w = viz_rect.width // len(bars)
                 for i, val in enumerate(bars):
                     h = (val / max_val) * (viz_rect.height - 20)
                     pygame.draw.rect(self.screen, (200, 0, 255), (viz_rect.x + i*w, viz_rect.bottom - h - 10, w-1, h))

        elif b_idx == 8: # Mandelbrot
            row = data.get("row", [])
            y = data.get("y", 0)
            if row:
                # We can't persist previous rows easily without a surface.
                # Just draw current row as a line for now to show activity basically
                # Ideally we need a persistent surface for Mandelbrot
                pass
            
            # Simple workaround: Draw a "Scanner" line
            pygame.draw.line(self.screen, (0, 255, 0), (viz_rect.x, viz_rect.y + y), (viz_rect.right, viz_rect.y + y), 2)
            msg = FONT_SMALL.render(f"Scanning Line: {y}", True, TEXT_COLOR)
            self.screen.blit(msg, (viz_rect.x + 10, viz_rect.y + 10))

        elif b_idx == 10: # Ray Casting
            scanlines = data.get("scanlines", [])
            if scanlines:
                w = viz_rect.width // len(scanlines)
                for i, h in enumerate(scanlines):
                    col = (0, 0, 255)
                    pygame.draw.rect(self.screen, col, (viz_rect.x + i*w, viz_rect.centery - h//2, w, h))
                    
        elif b_idx == 11: # Conv - Image
             # Show simple grid of pixels
             img = data.get("image", [])
             rows = len(img)
             if rows > 0:
                 cols = len(img[0])
                 scale = 10
                 for r in range(rows):
                     for c in range(cols):
                         val = img[r][c]
                         col = (val, val, val)
                         pygame.draw.rect(self.screen, col, (viz_rect.x + c*scale, viz_rect.y + r*scale, scale, scale))

        elif b_idx == 12: # Path
             path = data.get("path", [])
             # Draw grid? Too expensive? Just draw path points
             if path:
                 for r, c in path:
                     pygame.draw.rect(self.screen, (255, 255, 0), (viz_rect.x + c*20, viz_rect.y + r*20, 18, 18))

        elif b_idx == 13: # Sudoku
             grid = data.get("grid", [])
             if grid:
                 for i in range(9):
                     for j in range(9):
                         val = grid[i][j]
                         if val != 0:
                             txt = FONT_SMALL.render(str(val), True, TEXT_COLOR)
                             self.screen.blit(txt, (viz_rect.x + j*40 + 15, viz_rect.y + i*40 + 10))
                         pygame.draw.rect(self.screen, (100,100,100), (viz_rect.x + j*40, viz_rect.y + i*40, 40, 40), 1)

        # Fallback for others (Text status)
        else:
             txt = FONT_MAIN.render("Processing... Check Progress Bar", True, TEXT_COLOR)
             self.screen.blit(txt, (cx - txt.get_width()//2, cy))


    def draw(self):
        self.screen.fill(BG_COLOR)
        
        if self.state == "MENU":
            title = FONT_TITLE.render("Select Benchmark", True, ACCENT_COLOR)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
            
            for btn in self.buttons:
                btn.draw(self.screen)
            
            # Draw slider
            if self.core_slider:
                self.core_slider.draw(self.screen)
            
            # Draw selected info
            sel_text = FONT_MAIN.render(f"Selected: {BENCHMARKS[self.selected_bench_idx][0]}", True, TEXT_COLOR)
            self.screen.blit(sel_text, (WIDTH-250, 600))
            
            n_text = FONT_MAIN.render(f"Step Count (N): {self.n_value}", True, TEXT_COLOR)
            self.screen.blit(n_text, (50, 660))
            
            hint = FONT_SMALL.render("Type to change N | Drag slider to select cores | Click to select benchmark", True, (150, 150, 150))
            self.screen.blit(hint, (50, 710))
            
        elif self.state == "RUNNING":
            title = FONT_TITLE.render(f"Running {BENCHMARKS[self.selected_bench_idx][0]}", True, ACCENT_COLOR)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
            
            if self.selected_cores == 1:
                self.draw_visualization()
            else:
                # Multi Core Progress Bars
                y_start = 150
                for pid, prog in self.workers_progress.items():
                    pygame.draw.rect(self.screen, PANEL_COLOR, (100, y_start, WIDTH-200, 30))
                    pygame.draw.rect(self.screen, (0, 255, 0), (100, y_start, (WIDTH-200)*prog, 30))
                    txt = FONT_SMALL.render(f"Core PID {pid}: {int(prog*100)}%", True, TEXT_COLOR)
                    self.screen.blit(txt, (110, y_start+5))
                    y_start += 40
            
        elif self.state == "RESULTS":
            title = FONT_TITLE.render("Results", True, ACCENT_COLOR)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
            
            duration = self.bench_end_time - self.bench_start_time
            score = (float(self.n_value) / duration) if duration > 0 else 0
            
            lbl_time = FONT_MAIN.render(f"Time Taken: {duration:.4f} seconds", True, TEXT_COLOR)
            lbl_score = FONT_MAIN.render(f"Score (Ops/Sec): {score:.2f}", True, (0, 255, 0))
            
            self.screen.blit(lbl_time, (WIDTH//2 - lbl_time.get_width()//2, 300))
            self.screen.blit(lbl_score, (WIDTH//2 - lbl_score.get_width()//2, 350))
            
            hint = FONT_MAIN.render("Press SPACE to Return to Menu", True, (200, 200, 200))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 500))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            self.clock.tick(60)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                self.handle_input(event)
            
            self.update()
            self.draw()
            
        if self.pool:
            self.pool.terminate()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    multiprocessing.freeze_support() # Windows support
    app = App()
    app.run()
