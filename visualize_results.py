import pygame
import os
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1200, 800
BG_COLOR = (30, 30, 30)
TEXT_COLOR = (255, 255, 255)
ACCENT_COLOR = (0, 200, 255)
PANEL_COLOR = (40, 40, 40)
BAR_COLORS = [
    (0, 200, 255),    # Cyan
    (255, 100, 100),  # Red
    (100, 255, 100),  # Green
    (255, 200, 0),    # Yellow
    (200, 100, 255),  # Purple
    (255, 150, 0),    # Orange
]

# Fonts
FONT_TITLE = pygame.font.SysFont("Segoe UI", 36, bold=True)
FONT_MAIN = pygame.font.SysFont("Segoe UI", 20)
FONT_SMALL = pygame.font.SysFont("Segoe UI", 14)

class BenchmarkRecord:
    def __init__(self, method, n, cores, time):
        self.method = method
        self.n = n
        self.cores = cores
        self.time = time
        self.score = n / time if time > 0 else 0
    
    def __repr__(self):
        return f"{self.method} (N={self.n}, Cores={self.cores}): {self.time:.2f}s"

class VisualizationApp:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Benchmark Results Visualization")
        self.clock = pygame.time.Clock()
        
        self.records = []
        self.load_data()
        
        self.scroll_offset = 0
        self.hover_index = -1
        
    def load_data(self):
        """Load benchmark results from file"""
        self.records = []
        result_file = os.path.join(os.path.dirname(__file__), "benchmark_suite_results.txt")
        
        if not os.path.exists(result_file):
            print(f"No results file found at {result_file}")
            return
        
        with open(result_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line or not line.startswith("Method:"):
                    continue
                
                try:
                    # Parse: Method: {name}, N: {value}, Cores: {count}, Time: {seconds}s
                    parts = line.split(", ")
                    method = parts[0].split(": ")[1]
                    n = int(parts[1].split(": ")[1])
                    cores = int(parts[2].split(": ")[1])
                    time = float(parts[3].split(": ")[1].rstrip("s"))
                    
                    self.records.append(BenchmarkRecord(method, n, cores, time))
                except Exception as e:
                    print(f"Error parsing line: {line} - {e}")
        
        # Sort by method name, then by cores
        self.records.sort(key=lambda r: (r.method, r.cores))
        print(f"Loaded {len(self.records)} benchmark records")
    
    def draw_bar_chart(self):
        """Draw a bar chart of benchmark results"""
        if not self.records:
            no_data = FONT_MAIN.render("No benchmark data found. Run benchmarks first!", True, TEXT_COLOR)
            self.screen.blit(no_data, (WIDTH//2 - no_data.get_width()//2, HEIGHT//2))
            return
        
        # Chart area
        chart_x = 100
        chart_y = 130
        chart_width = WIDTH - 200
        chart_height = HEIGHT - 200
        
        # Draw chart background
        pygame.draw.rect(self.screen, (20, 20, 20), (chart_x, chart_y, chart_width+20, chart_height))
        pygame.draw.rect(self.screen, (80, 80, 80), (chart_x, chart_y, chart_width+20, chart_height), 2)
        
        # Calculate bar dimensions
        num_bars = len(self.records)
        bar_width = max(20, min(60, (chart_width - 40) // num_bars))
        self.bar_width = bar_width
        spacing = 10
        total_width = num_bars * (bar_width + spacing)
        
        # Find max time for scaling
        max_time = max(r.time for r in self.records)
        
        # Draw bars
        start_x = chart_x + 20 - self.scroll_offset
        mouse_pos = pygame.mouse.get_pos()
        self.hover_index = -1
        
        for i, record in enumerate(self.records):
            bar_x = start_x + i * (bar_width + spacing)
            
            # Skip if off-screen
            if bar_x < chart_x or bar_x > chart_x + chart_width:
                continue
            
            # Calculate bar height
            bar_height = (record.time / max_time) * (chart_height - 60)
            bar_y = chart_y + chart_height - bar_height - 30
            
            # Choose color based on core count
            color_idx = min(record.cores - 1, len(BAR_COLORS) - 1)
            bar_color = BAR_COLORS[color_idx % len(BAR_COLORS)]
            
            # Check hover
            bar_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
            if bar_rect.collidepoint(mouse_pos):
                self.hover_index = i
                bar_color = tuple(min(255, c + 50) for c in bar_color)
            
            # Draw bar
            pygame.draw.rect(self.screen, bar_color, bar_rect)
            pygame.draw.rect(self.screen, TEXT_COLOR, bar_rect, 1)
            
            # Draw time label on bar
            time_text = FONT_SMALL.render(f"{record.time:.2f}s", True, TEXT_COLOR)
            self.screen.blit(time_text, (bar_x + bar_width//2 - time_text.get_width()//2, bar_y - 20))
        
        # Draw axis labels
        y_label = FONT_MAIN.render("Time (seconds)", True, TEXT_COLOR)
        self.screen.blit(y_label, (chart_x, chart_y - 40))
        
        # Draw legend
        legend_x = chart_x
        legend_y = chart_y + chart_height + 10
        
        # Get unique core counts
        core_counts = sorted(set(r.cores for r in self.records))
        legend_text = FONT_SMALL.render("Core Count: ", True, TEXT_COLOR)
        self.screen.blit(legend_text, (legend_x, legend_y))
        legend_x += legend_text.get_width() + 10
        
        for cores in core_counts:
            color_idx = min(cores - 1, len(BAR_COLORS) - 1)
            color = BAR_COLORS[color_idx % len(BAR_COLORS)]
            
            pygame.draw.rect(self.screen, color, (legend_x, legend_y, 20, 20))
            pygame.draw.rect(self.screen, TEXT_COLOR, (legend_x, legend_y, 20, 20), 1)
            
            label = FONT_SMALL.render(f"{cores}", True, TEXT_COLOR)
            self.screen.blit(label, (legend_x + 25, legend_y + 2))
            legend_x += 60
        
        # Draw hover tooltip
        if self.hover_index >= 0:
            record = self.records[self.hover_index]
            tooltip_lines = [
                f"Method: {record.method}",
                f"N: {record.n:,}",
                f"Cores: {record.cores}",
                f"Time: {record.time:.4f}s",
                f"Score: {record.score:,.2f} ops/sec"
            ]
            
            # Calculate tooltip size
            tooltip_width = 300
            tooltip_height = len(tooltip_lines) * 25 + 20
            tooltip_x = min(mouse_pos[0] + 15, WIDTH - tooltip_width - 10)
            tooltip_y = min(mouse_pos[1] + 15, HEIGHT - tooltip_height - 10)
            
            # Draw tooltip background
            pygame.draw.rect(self.screen, (50, 50, 50), (tooltip_x, tooltip_y, tooltip_width, tooltip_height))
            pygame.draw.rect(self.screen, ACCENT_COLOR, (tooltip_x, tooltip_y, tooltip_width, tooltip_height), 2)
            
            # Draw tooltip text
            for i, line in enumerate(tooltip_lines):
                text = FONT_SMALL.render(line, True, TEXT_COLOR)
                self.screen.blit(text, (tooltip_x + 10, tooltip_y + 10 + i * 25))
    
    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # Title
        title = FONT_TITLE.render("Benchmark Results", True, ACCENT_COLOR)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        # Instructions
        instructions = FONT_SMALL.render("Hover over bars for details | Arrow keys to scroll | R to refresh | ESC to quit", True, (150, 150, 150))
        self.screen.blit(instructions, (WIDTH//2 - instructions.get_width()//2, 80))
        
        # Draw chart
        self.draw_bar_chart()
        
        pygame.display.flip()
    
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            elif event.key == pygame.K_r:
                self.load_data()
            elif event.key == pygame.K_LEFT:
                self.scroll_offset = max(0, self.scroll_offset - (self.bar_width + 10))
            elif event.key == pygame.K_RIGHT:
                self.scroll_offset += self.bar_width + 10
        
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll_offset = max(0, self.scroll_offset - event.y * 30)
        
        return True
    
    def run(self):
        running = True
        while running:
            self.clock.tick(60)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if not self.handle_input(event):
                    running = False
            
            self.draw()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = VisualizationApp()
    app.run()
