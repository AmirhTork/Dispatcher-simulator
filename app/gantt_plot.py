import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import random

def plot_gantt_with_waiting(processes):
    color_map = {p.name: (random.random(), random.random(), random.random()) for p in processes}
    fig, ax = plt.subplots(figsize=(12, 1.2*len(processes)+2))
    height, gap = 8, 4
    yticks, ylabels = [], []

    for idx, p in enumerate(processes):
        y = idx*(height+gap)
        yticks.append(y + height/2)
        ylabels.append(p.name)
        prev = p.arrival
        for s, f in zip(p.start_times, p.finish_times):
            if s > prev:
                ax.broken_barh([(prev, s-prev)], (y, height), facecolor='lightgray', edgecolor='black', alpha=0.5)
            ax.broken_barh([(s, f-s)], (y, height), facecolor=color_map[p.name], edgecolor='black')
            prev = f
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels)
    ax.set_xlabel("Time")
    ax.set_title("Gantt Chart with Waiting Times (CPU idle = gray)")
    legend_patches = [mpatches.Patch(color=color_map[p.name], label=p.name) for p in processes]
    legend_patches.append(mpatches.Patch(color='lightgray', label='Waiting / CPU idle'))
    ax.legend(handles=legend_patches, bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.show()
