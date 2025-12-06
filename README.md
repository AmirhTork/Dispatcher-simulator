# CPU Dispatcher Simulator

**Project Type:** University Project
**Purpose:** CPU Scheduling Algorithms Simulation and Analysis  

---

## Overview

The **CPU Dispatcher Simulator** is a Python-based desktop application that simulates and evaluates multiple CPU scheduling algorithms, providing detailed metrics and Gantt chart visualizations. It allows users to input process details, configure algorithm parameters, and compare algorithm performance under different scenarios. The application is designed with a modern, user-friendly GUI using **PyQt5**.

The simulator supports:

- Classic CPU scheduling algorithms: **FCFS, SJF, LPT, Priority (Preemptive & Non-Preemptive), SRT, Round Robin**  
- Metrics tracking: **Average Turnaround Time (TAT), Average Waiting Time, Average Response Time**  
- Dynamic **Gantt chart generation** for visual process execution  
- Export functionality: CSV, Excel, and PNG for metrics and charts  
- Advanced GUI features: keyboard shortcuts, tooltips, responsive layouts, and full-screen support  

This project demonstrates hands-on experience in **operating systems concepts, Python GUI development, and data visualization**, suitable for research and internship applications.

---

## Features

### 1. Process Input

- Add or remove process rows dynamically.  
- Specify **arrival time**, **burst time**, and **priority** for each process.  
- Input validation ensures all values are non-negative integers.

### 2. Algorithm Selection & Configuration

- Select one or multiple algorithms to run.  
- Configure **Round Robin quantum**.  
- Option to compute **only the best-performing algorithm**.  
- Priority flag: "Higher integer = higher priority".  

### 3. Metrics Table

- Displays **Algorithm**, **Avg TAT**, **Avg Waiting**, and **Avg Response**.  
- Sortable columns with automatic highlighting of the **best algorithm**.  
- Color-coded best algorithm for quick identification.  

### 4. Gantt Charts

- Interactive tabs for each algorithm.  
- Automatically scales height based on number of processes.  
- Export charts to PNG for reports or presentations.  

### 5. Export Options

- Export **metrics table** to CSV or Excel.  
- Export all **Gantt charts** as PNG files.  
- Keyboard shortcuts: `Ctrl+S` for CSV, `Ctrl+E` for Excel, `Ctrl+P` for PNG.  

### 6. User Experience Enhancements

- Full-screen application with collapsible input area.  
- Tooltips for all controls and buttons.  
- Status bar showing real-time process updates.  
- Dark-friendly button styling.  

---

## Installation

1. Clone the repository:  
```git clone https://github.com/AmirhTork/cpu-dispatcher-simulator```

2. Navigate to the project directory:  
```cd cpu-dispatcher-simulator```

3. Create and activate a virtual environment (optional but recommended):  
```python -m venv venv```  
```source venv/bin/activate``` (Linux/macOS)  
```venv```\Scripts\activate (Windows)```

4. Install dependencies:  
```pip install -r requirements.txt```

5. Run the application:  
```python main.py```

**Dependencies include:**  
- Python 3.8+  
- PyQt5  
- pandas  
- matplotlib  
- openpyxl (for Excel export)  

---

## Usage

1. Launch the application.  
2. Add process details using the input table.  
3. Select scheduling algorithms and configure parameters.  
4. Click **Run** or press `Ctrl+R` to simulate.  
5. View the **metrics table** and **Gantt charts**.  
6. Export results using CSV, Excel, or PNG buttons.


---

## Project Structure

- **app/gui.py** – Main GUI code and user interface logic  
- **app/table.py** – Custom table for process input  
- **app/plot_canvas.py** – Matplotlib canvas for Gantt charts  
- **app/worker.py** – Background worker to run algorithms without blocking UI  
- **core/process.py** – Process data structure  
- **assets/icons/** – Button and app icons  
- **assets/screenshots/** – Example screenshots for documentation  

---

## Supported Algorithms

| Algorithm       | Description                                    |
|-----------------|-----------------------------------------------|
| FCFS            | First-Come-First-Serve                        |
| SJF             | Shortest Job First                             |
| LPT             | Longest Processing Time First                  |
| Priority NP     | Non-Preemptive Priority                        |
| Priority P      | Preemptive Priority                            |
| SRT             | Shortest Remaining Time                        |
| Round Robin     | Time-sliced round-robin scheduling            |

---

## Key Learnings

- GUI design with **PyQt5**, including layouts, tabs, and toolbars.  
- Handling long-running computation with **background worker threads** to avoid freezing the UI.  
- Data visualization using **Matplotlib** integrated into PyQt widgets.  
- Exporting data to multiple formats (CSV, Excel, PNG) for academic reporting.  
- Applying CPU scheduling algorithms practically, analyzing and comparing metrics.  

---

## Contributing

Contributions are welcome. Please submit **pull requests** for improvements such as:  

- Additional CPU scheduling algorithms  
- Enhanced metrics visualization  
- Performance optimization and threading improvements  

---

## License

MIT License – see LICENSE file for details.  

---

## Contact

**Amirhossein Tork**  
Email: ahtpub@gmail.com    
GitHub: [github.com/AmirhTork](https://github.com/AmirhTork)
