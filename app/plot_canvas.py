# app/plot_canvas.py
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
import random
    
class MplCanvas(FigureCanvas):
    def __init__(self, width=10, height=3, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.fig.tight_layout()

    def clear(self):
        """Clear the axes for a fresh plot."""
        self.ax.cla()

    def plot_gantt(self, processes):
        """
        Draw a Gantt chart on self.ax for the given list of Process objects.
        Assumes each Process has arrival, start_times (list), finish_times (list).
        """
        self.clear()

        if not processes:
            self.ax.text(0.5, 0.5, "No data to plot", ha="center", va="center")
            self.draw()
            return

        # consistent color map (seeded)
        rng = random.Random(0)
        color_map = {p.name: (rng.random(), rng.random(), rng.random()) for p in processes}

        height, gap = 8, 4
        yticks, ylabels = [], []

        for idx, p in enumerate(processes):
            y = idx * (height + gap)
            yticks.append(y + height / 2)
            ylabels.append(p.name)
            prev = p.arrival

            # if no recorded start/finish segments, skip gracefully
            for s, f in zip(p.start_times, p.finish_times):
                # idle segment
                if s > prev:
                    self.ax.broken_barh([(prev, s - prev)], (y, height), facecolor='lightgray', edgecolor='black', alpha=0.5)
                # execution segment
                self.ax.broken_barh([(s, f - s)], (y, height), facecolor=color_map[p.name], edgecolor='black')
                # labels for start/finish
                self.ax.text(s + (f - s) * 0.02, y + height / 2, f"{s}", va='center', ha='left', fontsize=8)
                self.ax.text(f - (f - s) * 0.02, y + height / 2, f"{f}", va='center', ha='right', fontsize=8)
                prev = f

        starts = [p.arrival for p in processes] + [s for p in processes for s in p.start_times]
        finishes = [f for p in processes for f in p.finish_times]
        if starts and finishes:
            try:
                xmin = min(starts)
                xmax = max(finishes)
                xticks = list(range(xmin, xmax + 1))
                self.ax.set_xticks(xticks)
                self.ax.set_xlim(xmin - 0.5, xmax + 0.5)
            except Exception:
                pass

        self.ax.set_yticks(yticks)
        self.ax.set_yticklabels(ylabels)
        self.ax.set_xlabel("Time")
        self.ax.set_title("Gantt Chart (CPU idle = gray)")
        self.ax.grid(axis='x', linestyle='--', linewidth=0.5)

        # legend
        legend_patches = [mpatches.Patch(color=color_map[p.name], label=p.name) for p in processes]
        legend_patches.append(mpatches.Patch(color='lightgray', label='Waiting/CPU idle'))
        self.ax.legend(handles=legend_patches, bbox_to_anchor=(1.05, 1), loc='upper left')

        self.draw()
