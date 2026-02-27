import math
import random
import time
import hashlib
import cmath
import zlib
import bisect

# Base Class
class Benchmark:
    def __init__(self, n):
        self.n = n
        self.progress = 0
        self.completed = False
        self.result = 0
        self.start_time = 0
        self.visual_data = {} # Dictionary to store data for visualization

    def start(self):
        self.start_time = time.time()
        self.progress = 0
        self.completed = False

    def run_chunk(self, chunk_size):
        """
        Run a chunk of the benchmark.
        Returns True if finished, False otherwise.
        """
        pass

    def get_progress(self):
        return self.progress

    def get_data(self):
        return self.visual_data

# 1. Prime Numbers
class PrimeBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.current_num = 2
        self.primes = []
        self.visual_data = {"grid": [], "last_prime": 0} # Grid of (num, is_prime)

    def is_prime(self, num):
        if num < 2: return False
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                return False
        return True

    def run_chunk(self, chunk_size):
        count = 0
        while count < chunk_size and self.current_num <= self.n:
            is_p = self.is_prime(self.current_num)
            if is_p:
                self.primes.append(self.current_num)
                self.visual_data["last_prime"] = self.current_num
            
            # Keep visual grid manageable, just show last 100 checked
            if len(self.visual_data["grid"]) >= 100:
                self.visual_data["grid"].pop(0)
            self.visual_data["grid"].append((self.current_num, is_p))

            self.current_num += 1
            count += 1

        self.progress = (self.current_num - 2) / self.n
        if self.current_num > self.n:
            self.completed = True
            self.result = len(self.primes)
            return True
        return False

# 2. Pi Monte Carlo
class PiBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.points_inside = 0
        self.total_points = 0
        self.visual_data = {"points": []} # List of (x, y, inside)

    def run_chunk(self, chunk_size):
        for _ in range(chunk_size):
            if self.total_points >= self.n:
                break
            x = random.uniform(-1, 1)
            y = random.uniform(-1, 1)
            inside = (x**2 + y**2) <= 1.0
            if inside:
                self.points_inside += 1
            
            self.total_points += 1
            
            # Optimization for VISUALS only: don't store millions of points
            if len(self.visual_data["points"]) < 500: # Keep active buffer small for viz
                self.visual_data["points"].append((x, y, inside))
            else:
                 # Random replace to keep it "alive"
                 if random.random() < 0.1:
                    idx = random.randint(0, 499)
                    self.visual_data["points"][idx] = (x, y, inside)
        
        self.progress = self.total_points / self.n
        if self.total_points >= self.n:
            self.completed = True
            self.result = 4 * self.points_inside / self.n
            return True
        return False

# 3. Sorting (Bubble Sort for visibility/slowness)
class SortBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N for sorting is array size. 
        # Capped to 500 for visualization purposes if user enters huge N, 
        # but execution can be N^2 ops. 
        # Actually to be fair to "CPU Benchmark", if user enters N=10000, bubble sort is too slow.
        # let's scale N slightly differently or just use N.
        self.arr = [random.randint(1, 100) for _ in range(min(n, 200))] # Fixed size for vis, loop for load
        self.outer_loop = 0
        self.inner_loop = 0
        self.target_ops = n * n # Simulated load
        self.current_ops = 0
        self.visual_data = {"arr": list(self.arr), "indices": (0, 0)}

    def run_chunk(self, chunk_size):
        # We simulate heavy work by sorting repeatedly if N is large, 
        # or just sorting a large array.
        # Bubble sort step-by-step
        steps = 0
        while steps < chunk_size and not self.completed:
            # Actual Bubble Sort logic on the visual array
            n_len = len(self.arr)
            if self.outer_loop < n_len:
                if self.inner_loop < n_len - self.outer_loop - 1:
                    if self.arr[self.inner_loop] > self.arr[self.inner_loop + 1]:
                        self.arr[self.inner_loop], self.arr[self.inner_loop + 1] = self.arr[self.inner_loop + 1], self.arr[self.inner_loop]
                    
                    self.visual_data["indices"] = (self.inner_loop, self.inner_loop+1)
                    self.inner_loop += 1
                else:
                    self.inner_loop = 0
                    self.outer_loop += 1
            else:
                # One sort done. If we need more load, reshuffle and restart.
                if self.current_ops < self.target_ops:
                    random.shuffle(self.arr)
                    self.outer_loop = 0
                    self.inner_loop = 0
                else:
                    self.completed = True
            
            self.current_ops += 1
            steps += 1
        
        self.visual_data["arr"] = self.arr
        self.progress = min(1.0, self.current_ops / self.target_ops)
        return self.completed

# 4. Matrix Multiplication
class MatrixBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N x N matrix multiplication. O(N^3)
        # Limit visual size
        self.vis_size = min(n, 20) 
        self.A = [[random.randint(0, 9) for _ in range(self.vis_size)] for _ in range(self.vis_size)]
        self.B = [[random.randint(0, 9) for _ in range(self.vis_size)] for _ in range(self.vis_size)]
        self.C = [[-1 for _ in range(self.vis_size)] for _ in range(self.vis_size)] # -1 means not calc
        self.i = 0
        self.j = 0
        self.k = 0
        # For actual load, if N > 20, we do extra math in background
        self.target_ops = n**3 
        self.current_ops = 0
        self.visual_data = {"grid": self.C}

    def run_chunk(self, chunk_size):
        steps = 0
        while steps < chunk_size and not self.completed:
            # Visual Matrix Logic
            if self.i < self.vis_size:
                if self.j < self.vis_size:
                    val = 0
                    for k in range(self.vis_size):
                        val += self.A[self.i][k] * self.B[k][self.j]
                    self.C[self.i][self.j] = val
                    self.j += 1
                else:
                    self.j = 0
                    self.i += 1
            else:
                # Finished visual part, if N was huge, just spin remainder
                pass
            
            self.current_ops += 1
            steps += 1
            if self.current_ops >= self.target_ops:
                self.completed = True
        
        self.progress = min(1.0, self.current_ops / self.target_ops)
        return self.completed

# 5. Fibonacci
class FibonacciBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.curr_n = 0
        self.visual_data = {"series": []}
    
    def run_chunk(self, chunk_size):
        # Calculate up to N terms
        for _ in range(chunk_size):
            if self.curr_n >= self.n:
                self.completed = True
                break
            
            # Re-calculate fib(curr_n) iteratively each time for load
            # Or just calculating the sequence 
            a, b = 0, 1
            for _ in range(self.curr_n):
                a, b = b, a + b
            
            if len(self.visual_data["series"]) < 50:
                self.visual_data["series"].append(a)
            else:
                 self.visual_data["series"].pop(0)
                 self.visual_data["series"].append(a)
            
            self.curr_n += 1
        
        self.progress = self.curr_n / self.n
        return self.completed

# 6. SHA256 Hashing
class HashingBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.count = 0
        self.visual_data = {"rate": [], "last_hash": ""}
        self.window_start = time.time()
        self.window_count = 0

    def run_chunk(self, chunk_size):
        for _ in range(chunk_size):
            if self.count >= self.n:
                self.completed = True
                break
            
            data = str(random.random()).encode('utf-8')
            h = hashlib.sha256(data).hexdigest()
            
            self.count += 1
            self.window_count += 1
            self.visual_data["last_hash"] = h
            
            if time.time() - self.window_start >= 0.1: # Update rate every 0.1s
                rate = self.window_count / (time.time() - self.window_start)
                self.visual_data["rate"].append(rate)
                if len(self.visual_data["rate"]) > 50:
                    self.visual_data["rate"].pop(0)
                self.window_count = 0
                self.window_start = time.time()

        self.progress = self.count / self.n
        return self.completed

# 7. FFT
class FFTBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N samples
        self.signal = [math.sin(x) + 0.5*math.sin(3*x) for x in range(min(n, 128))]
        self.transformed = []
        self.cycles = 0
        self.target_cycles = max(1, n // 100)
        self.visual_data = {"bars": []}

    def fft(self, x):
        N = len(x)
        if N <= 1: return x
        even = self.fft(x[0::2])
        odd =  self.fft(x[1::2])
        T = [cmath.exp(-2j * math.pi * k / N) * odd[k] for k in range(N // 2)]
        return [even[k] + T[k] for k in range(N // 2)] + \
               [even[k] - T[k] for k in range(N // 2)]

    def run_chunk(self, chunk_size):
        for _ in range(chunk_size // 10): # Heavier op
            if self.cycles >= self.target_cycles:
                self.completed = True
                break
            
            self.transformed = self.fft(self.signal)
            self.visual_data["bars"] = [abs(x) for x in self.transformed[:32]] # Show magnitude
            self.cycles += 1
        
        self.progress = self.cycles / self.target_cycles
        return self.completed

# 8. N-Queens
class NQueensBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N is board size? No, usually N is small (8-12) for queens. 
        # Let's map user N to iterations of solving 8-Queens
        self.size = 8
        self.solutions = 0
        self.target_solutions = n # Find N solutions (repeatedly solving)
        self.board = [-1] * self.size
        self.visual_data = {"board": []}
        self.col = 0
        self.row = 0
        # We need a stateful solver or just re-solve repeatedly
        self.solver_stack = [(0, [-1]*8)] # (col, current_board)

    def run_chunk(self, chunk_size):
        # Backtracking simulation
        steps = 0
        while steps < chunk_size and not self.completed:
            if not self.solver_stack:
                 self.completed = True
                 break

            col, board = self.solver_stack.pop()
            
            if col == self.size:
                self.solutions += 1
                if self.solutions >= self.target_solutions:
                    self.completed = True
                # Continue searching for more solutions
                continue

            # Try all rows in this column
            # Inverse order to behave like stack
            for r in range(self.size - 1, -1, -1):
                # Check safety
                safe = True
                for c in range(col):
                    if board[c] == r or abs(board[c] - r) == abs(c - col):
                        safe = False
                        break
                if safe:
                    new_board = list(board)
                    new_board[col] = r
                    self.solver_stack.append((col + 1, new_board))
                    # Update visual
                    self.visual_data["board"] = new_board
            
            steps += 1
            
        self.progress = self.solutions / self.target_solutions
        return self.completed

# 9. Mandelbrot
class MandelbrotBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # n could be resolution or iterations. 
        # Let's say N is total pixels to calculate in a predefined grid
        self.width = 100
        self.height = 100
        self.max_iter = 50
        self.pixels_done = 0
        self.target_pixels = n
        self.x = 0
        self.y = 0
        self.visual_data = {"row": [], "y": 0}

    def run_chunk(self, chunk_size):
        steps = 0
        current_row_data = []
        while steps < chunk_size and not self.completed:
            # Map pixel to complex plane
            cx = (self.x / self.width) * 3.0 - 2.0
            cy = (self.y / self.height) * 2.0 - 1.0
            c = complex(cx, cy)
            z = 0
            iter_count = 0
            while abs(z) <= 2 and iter_count < self.max_iter:
                z = z*z + c
                iter_count += 1
            
            # 1 or 0 for visual simplicity or iter_count
            current_row_data.append(iter_count)
            
            self.x += 1
            if self.x >= self.width:
                self.x = 0
                self.y += 1
                self.visual_data["row"] = current_row_data
                self.visual_data["y"] = self.y - 1
                current_row_data = [] # Reset for next row
                
                if self.y >= self.height:
                    # If we finished frame but N not reached, restart
                    pass # Infinite loop until N reached
            
            self.pixels_done += 1
            if self.pixels_done >= self.target_pixels:
                self.completed = True
            
            steps += 1
            
        self.progress = self.pixels_done / self.target_pixels
        return self.completed

# 10. Game of Life
class LifeBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.generations = 0
        self.target_gens = n
        self.size = 40
        self.grid = [[random.choice([0, 1]) for _ in range(self.size)] for _ in range(self.size)]
        self.visual_data = {"grid": self.grid}

    def run_chunk(self, chunk_size):
        # We process 'gens' as steps. 
        # One chunk_size could be one generation if we want it visual limit
        # Or multiple generations. Game of Life is O(grid_size)
        
        for _ in range(chunk_size // 100 + 1): # Scale down chunking
            if self.generations >= self.target_gens:
                self.completed = True
                break
            
            new_grid = [[0]*self.size for _ in range(self.size)]
            for r in range(self.size):
                for c in range(self.size):
                    # Count neighbors
                    neighbors = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            if dr == 0 and dc == 0: continue
                            nr, nc = (r + dr) % self.size, (c + dc) % self.size
                            neighbors += self.grid[nr][nc]
                    
                    if self.grid[r][c] == 1:
                        if neighbors < 2 or neighbors > 3:
                            new_grid[r][c] = 0
                        else:
                            new_grid[r][c] = 1
                    else:
                        if neighbors == 3:
                            new_grid[r][c] = 1
            self.grid = new_grid
            self.generations += 1
            self.visual_data["grid"] = self.grid
            
        self.progress = self.generations / self.target_gens
        return self.completed

# 11. Ray Casting (Wolfenstein 3D style simplified)
class RayCastingBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N = number of frames to render
        self.frames = 0
        self.map_width = 8
        self.map_height = 8
        self.world_map = [
            [1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,1],
            [1,0,0,0,0,1,0,1],
            [1,0,0,0,0,0,0,1],
            [1,0,2,0,2,0,0,1],
            [1,0,0,0,0,0,0,1],
            [1,0,0,0,0,1,0,1],
            [1,1,1,1,1,1,1,1]
        ]
        self.pos_x = 3.5
        self.pos_y = 3.5
        self.dir_x = -1.0
        self.dir_y = 0.0
        self.plane_x = 0.0
        self.plane_y = 0.66
        self.visual_data = {"scanlines": []} # list of heights

    def run_chunk(self, chunk_size):
        # Render one frame per call? or multiple rays
        # Let's say chunk is "Rays processed"
        screen_width = 64
        # Calculate full frame for visual data
        scanlines = []
        for x in range(screen_width):
            camera_x = 2 * x / screen_width - 1
            ray_dir_x = self.dir_x + self.plane_x * camera_x
            ray_dir_y = self.dir_y + self.plane_y * camera_x
            
            map_x = int(self.pos_x)
            map_y = int(self.pos_y)
            
            delta_dist_x = abs(1 / ray_dir_x) if ray_dir_x != 0 else 1e30
            delta_dist_y = abs(1 / ray_dir_y) if ray_dir_y != 0 else 1e30
            
            step_x = 0; step_y = 0
            side_dist_x = 0; side_dist_y = 0
            
            if ray_dir_x < 0:
                step_x = -1
                side_dist_x = (self.pos_x - map_x) * delta_dist_x
            else:
                step_x = 1
                side_dist_x = (map_x + 1.0 - self.pos_x) * delta_dist_x
                
            if ray_dir_y < 0:
                step_y = -1
                side_dist_y = (self.pos_y - map_y) * delta_dist_y
            else:
                step_y = 1
                side_dist_y = (map_y + 1.0 - self.pos_y) * delta_dist_y
            
            hit = 0
            side = 0
            while hit == 0:
                if side_dist_x < side_dist_y:
                    side_dist_x += delta_dist_x
                    map_x += step_x
                    side = 0
                else:
                    side_dist_y += delta_dist_y
                    map_y += step_y
                    side = 1
                if self.world_map[map_x][map_y] > 0:
                    hit = 1
            
            if side == 0:
                perp_wall_dist = (map_x - self.pos_x + (1 - step_x) / 2) / ray_dir_x
            else:
                perp_wall_dist = (map_y - self.pos_y + (1 - step_y) / 2) / ray_dir_y
            
            line_height = int(screen_width / (perp_wall_dist + 0.001))
            scanlines.append(line_height)
            
        self.visual_data["scanlines"] = scanlines
        
        # Rotate camera slightly for animation
        old_dir_x = self.dir_x
        rot_speed = 0.1
        self.dir_x = self.dir_x * math.cos(rot_speed) - self.dir_y * math.sin(rot_speed)
        self.dir_y = old_dir_x * math.sin(rot_speed) + self.dir_y * math.cos(rot_speed)
        old_plane_x = self.plane_x
        self.plane_x = self.plane_x * math.cos(rot_speed) - self.plane_y * math.sin(rot_speed)
        self.plane_y = old_plane_x * math.sin(rot_speed) + self.plane_y * math.cos(rot_speed)

        self.frames += 1
        self.progress = self.frames / self.n
        if self.frames >= self.n:
            self.completed = True
        
        return self.completed

# 12. Image Convolution
class ConvolutionBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N = number of pixels to process * passes
        self.size = 32 # Small image for benchmarking loop
        self.image = [[random.randint(0, 255) for _ in range(self.size)] for _ in range(self.size)]
        self.passes = 0
        self.target_passes = n
        self.visual_data = {"image": self.image}
        self.kernel = [
            [1, 2, 1],
            [2, 4, 2],
            [1, 2, 1]
        ] # Gaussian blur roughly / 16

    def run_chunk(self, chunk_size):
        # Perform convolution
        for _ in range(chunk_size // 100 + 1):
             if self.passes >= self.target_passes:
                 self.completed = True
                 break
             
             new_image = [[0]*self.size for _ in range(self.size)]
             for r in range(1, self.size-1):
                for c in range(1, self.size-1):
                    val = 0
                    for kr in range(3):
                        for kc in range(3):
                            val += self.image[r-1+kr][c-1+kc] * self.kernel[kr][kc]
                    new_image[r][c] = val // 16
             
             self.image = new_image
             self.visual_data["image"] = self.image
             self.passes += 1
             
        self.progress = self.passes / self.target_passes
        return self.completed

# 13. A* Pathfinding
class PathfindingBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        # N = number of path solves
        self.solves = 0
        self.target_solves = n
        self.grid_size = 20
        self.visual_data = {"path": []}
        
    def run_chunk(self, chunk_size):
        # Generate random maze and solve
        for _ in range(chunk_size // 10 + 1):
            if self.solves >= self.target_solves:
                self.completed = True
                break
                
            # Random obstacles
            grid = [[0]*self.grid_size for _ in range(self.grid_size)]
            for _ in range(40):
                grid[random.randint(0, self.grid_size-1)][random.randint(0, self.grid_size-1)] = 1
            
            start = (0, 0)
            end = (self.grid_size-1, self.grid_size-1)
            
            # Simple BFS/A*
            q = [(0, start)]
            came_from = {}
            came_from[start] = None
            
            result_path = []
            found = False
            while q:
                # Poor man's priority queue (sort cost)
                q.sort(key=lambda x: x[0])
                current_cost, current = q.pop(0)
                
                if current == end:
                    found = True
                    break
                
                for dr, dc in [(0,1), (1,0), (0,-1), (-1,0)]:
                    nr, nc = current[0]+dr, current[1]+dc
                    if 0<=nr<self.grid_size and 0<=nc<self.grid_size and grid[nr][nc] == 0:
                        if (nr, nc) not in came_from:
                            came_from[(nr, nc)] = current
                            # Add heuristic manhattan
                            priority = current_cost + 1 + abs(end[0]-nr) + abs(end[1]-nc)
                            q.append((priority, (nr, nc)))
            
            if found:
                curr = end
                while curr:
                    result_path.append(curr)
                    curr = came_from[curr]
            
            self.visual_data["path"] = result_path
            self.solves += 1

        self.progress = self.solves / self.target_solves
        return self.completed

# 14. Sudoku Solver
class SudokuBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.solves = 0
        self.target_solves = n
        self.visual_data = {"grid": []}

    def run_chunk(self, chunk_size):
        # We will just solve one hard puzzle repeatedly for load
        board_template = [
            [5,3,0,0,7,0,0,0,0],
            [6,0,0,1,9,5,0,0,0],
            [0,9,8,0,0,0,0,6,0],
            [8,0,0,0,6,0,0,0,3],
            [4,0,0,8,0,3,0,0,1],
            [7,0,0,0,2,0,0,0,6],
            [0,6,0,0,0,0,2,8,0],
            [0,0,0,4,1,9,0,0,5],
            [0,0,0,0,8,0,0,7,9]
        ]
        
        for _ in range(chunk_size // 10 + 1):
             if self.solves >= self.target_solves:
                 self.completed = True
                 break
             
             # Deep copy
             board = [r[:] for r in board_template]
             self.solve(board)
             self.visual_data["grid"] = board
             self.solves += 1
             
        self.progress = self.solves / self.target_solves
        return self.completed
        
    def solve(self, board):
        # Simple backtracking
        find = self.find_empty(board)
        if not find: return True
        row, col = find
        for i in range(1, 10):
            if self.valid(board, i, (row, col)):
                board[row][col] = i
                if self.solve(board): return True
                board[row][col] = 0
        return False
    
    def find_empty(self, board):
        for i in range(len(board)):
            for j in range(len(board[0])):
                if board[i][j] == 0: return (i, j)
        return None
        
    def valid(self, board, num, pos):
        for i in range(len(board[0])):
            if board[pos[0]][i] == num and pos[1] != i: return False
        for i in range(len(board)):
            if board[i][pos[1]] == num and pos[0] != i: return False
        box_x, box_y = pos[1] // 3, pos[0] // 3
        for i in range(box_y*3, box_y*3 + 3):
            for j in range(box_x*3, box_x*3 + 3):
                if board[i][j] == num and (i,j) != pos: return False
        return True

# 15. Compression
class CompressionBenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.count = 0
        self.target_count = n
        self.data_chunk = ("A" * 100 + "B" * 50 + "AB" * 100).encode('utf-8') * 10
        self.visual_data = {"ratio": 0}

    def run_chunk(self, chunk_size):
        for _ in range(chunk_size):
            if self.count >= self.target_count:
                self.completed = True
                break
                
            compressed = zlib.compress(self.data_chunk)
            ratio = len(compressed) / len(self.data_chunk)
            self.visual_data["ratio"] = ratio
            self.count += 1
            
        self.progress = self.count / self.target_count
        return self.completed

# 16. RSA Key Gen (Simulation of primality testing)
class RSABenchmark(Benchmark):
    def __init__(self, n):
        super().__init__(n)
        self.keys_generated = 0
        self.target_keys = n
        self.visual_data = {"last_key_len": 0}

    def is_prime(self, n):
        # Miller-Rabin test would be better, but basic trial is heavier for CPU bench :)
        # Using built-in PrimeBenchmark logic essentially? 
        # Let's use simple Fermat test for speed/mix
        if n == 2: return True
        if n % 2 == 0: return False
        return pow(2, n-1, n) == 1

    def generate_prime(self):
        while True:
            p = random.randint(1000, 5000)
            if self.is_prime(p):
                return p

    def run_chunk(self, chunk_size):
        for _ in range(chunk_size // 100 + 1):
             if self.keys_generated >= self.target_keys:
                 self.completed = True
                 break
                 
             p = self.generate_prime()
             q = self.generate_prime()
             n = p * q
             self.visual_data["last_key_len"] = len(str(n))
             self.keys_generated += 1
             
        self.progress = self.keys_generated / self.target_keys
        return self.completed
