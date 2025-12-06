# app/gui.py
import os
import pandas as pd
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QSpinBox, QTabWidget, QRadioButton, QButtonGroup,
    QTableWidgetItem, QMessageBox, QWidget as QW, QVBoxLayout as QVL,
    QFileDialog, QApplication, QToolBar, QAction, QStatusBar, QSplitter, QFrame,
    QDialog, QFormLayout, QLineEdit, QComboBox
)
from PyQt5.QtGui import QIcon, QPalette, QColor
from PyQt5.QtCore import Qt

from app.table import ProcessInputTable
from app.plot_canvas import MplCanvas
from app.worker import Worker
from core.process import Process

# Constants for icons folder
ICONS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
DEFAULT_EXPORT_FOLDER = os.path.join(os.path.expanduser("~"), "Desktop")


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CPU Dispatcher Simulator")
        self.resize(1200, 760)

        self.last_export_folder = DEFAULT_EXPORT_FOLDER
        self.gantt_canvases = {}  # {alg_name: MplCanvas}

        # Main layout and splitter (collapsible input area)
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        self.splitter = QSplitter(Qt.Vertical)
        main_layout.addWidget(self.splitter)

        # Top: input & controls frame
        top_frame = QFrame()
        top_layout = QVBoxLayout()
        top_frame.setLayout(top_layout)
        self.splitter.addWidget(top_frame)

        # Bottom: metrics & plots frame
        bottom_frame = QFrame()
        bottom_layout = QVBoxLayout()
        bottom_frame.setLayout(bottom_layout)
        self.splitter.addWidget(bottom_frame)

        # --- Input area (collapsible) ---
        self._build_input_area(parent_layout=top_layout)

        # --- Toolbar and controls ---
        self._build_toolbar(parent_layout=top_layout)

        # --- Metrics table and export buttons ---
        self._build_metrics_table(parent_layout=bottom_layout)

        # --- Tabs for Gantt charts ---
        self._build_tabs(parent_layout=bottom_layout)

        # --- Status bar ---
        self.status = QStatusBar()
        main_layout.addWidget(self.status)

        # Internal worker
        self.worker = None
        
        self.showMaximized()

    # ---------------- UI BUILDERS ----------------
    def _build_input_area(self, parent_layout):
        lbl = QLabel("Process Details:")
        parent_layout.addWidget(lbl)

        # Use ProcessInputTable (from app.table)
        self.proc_table = ProcessInputTable(6)
        parent_layout.addWidget(self.proc_table)

        # Add/remove row controls
        hbox = QHBoxLayout()
        add_btn = QPushButton("Add Process")
        add_btn.setToolTip("Add a new process row")
        add_btn.clicked.connect(self._add_row)
        rem_btn = QPushButton("Remove Process")
        rem_btn.setToolTip("Remove last process row")
        rem_btn.clicked.connect(self._remove_row)
        hbox.addWidget(add_btn)
        hbox.addWidget(rem_btn)

        parent_layout.addLayout(hbox)

    def _build_toolbar(self, parent_layout):
        # Ribbon-like toolbar
        # Two-row toolbar
        toolbar_layout = QVBoxLayout()
        parent_layout.addLayout(toolbar_layout)
        
        toolbar_row1 = QHBoxLayout()   # algorithms + quantum + mode + run
        toolbar_row2 = QHBoxLayout()   # export buttons
        
        toolbar_layout.addLayout(toolbar_row1)
        toolbar_layout.addLayout(toolbar_row2)


        # Algorithm checkboxes
        self.alg_checks = {}
        algs = ["FCFS", "SJF", "LPT", "Priority NP", "Priority P", "SRT", "Round Robin"]
        for a in algs:
            cb = QCheckBox(a)
            cb.setChecked(True)
            cb.setToolTip(f"Run {a} algorithm")
            self.alg_checks[a] = cb
            toolbar_row1.addWidget(cb)

        # Controls: quantum, mode, priority
        toolbar_row1.addSpacing(10)
        toolbar_row1.addWidget(QLabel("Round Robin Quantum:"))
        self.quantum_spin = QSpinBox()
        self.quantum_spin.setValue(2)
        self.quantum_spin.setRange(1, 1000)
        self.quantum_spin.setToolTip("Quantum for Round Robin")
        toolbar_row1.addWidget(self.quantum_spin)

        self.rb_all = QRadioButton("Run all selected algorithms")
        self.rb_best = QRadioButton("Compute only best dispatcher")
        self.rb_all.setChecked(True)
        self.rb_group = QButtonGroup()
        self.rb_group.addButton(self.rb_all)
        self.rb_group.addButton(self.rb_best)
        toolbar_row1.addWidget(self.rb_all)
        toolbar_row1.addWidget(self.rb_best)

        self.prio_checkbox = QCheckBox("Higher integer = higher priority")
        self.prio_checkbox.setChecked(True)
        toolbar_row1.addWidget(self.prio_checkbox)

        # Run button
        self.run_btn = QPushButton("Run")
        self.run_btn.setToolTip("Run selected algorithms (Ctrl+R)")
        self.run_btn.clicked.connect(self._on_run)
        self.run_btn.setShortcut("Ctrl+R")
        toolbar_row1.addWidget(self.run_btn)


        # Spacer
        toolbar_row1.addStretch()

        # Export toolbar (ribbon)
        self._build_export_toolbar(toolbar_row2)

    def _build_export_toolbar(self, parent_layout):
        # Export controls with icons & shortcuts
        csv_icon = self._icon("csv.png")
        excel_icon = self._icon("excel.png")
        png_icon = self._icon("png.png")

        # CSV
        self.csv_btn = QPushButton("Export CSV")
        self.csv_btn.setIcon(csv_icon)
        self.csv_btn.setToolTip("Export metrics as CSV (Ctrl+S)")
        self.csv_btn.clicked.connect(self.export_metrics_csv)
        self.csv_btn.setShortcut("Ctrl+S")
        parent_layout.addWidget(self.csv_btn)

        # Excel
        self.excel_btn = QPushButton("Export Excel")
        self.excel_btn.setIcon(excel_icon)
        self.excel_btn.setToolTip("Export metrics as Excel (Ctrl+E)")
        self.excel_btn.clicked.connect(self.export_metrics_excel)
        self.excel_btn.setShortcut("Ctrl+E")
        parent_layout.addWidget(self.excel_btn)

        # PNG (export all Gantt tabs)
        self.png_btn = QPushButton("Export Gantt PNGs")
        self.png_btn.setIcon(png_icon)
        self.png_btn.setToolTip("Export visible Gantt charts as PNG (Ctrl+P)")
        self.png_btn.clicked.connect(self.export_gantt_png)
        self.png_btn.setShortcut("Ctrl+P")
        parent_layout.addWidget(self.png_btn)


        # Styling (dark friendly)
        for btn in (self.csv_btn, self.excel_btn, self.png_btn):
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2d2d2d;
                    color: white;
                    padding: 6px 10px;
                    border: 1px solid #444;
                    border-radius: 6px;
                }
                QPushButton:hover { background-color: #3c3c3c; }
                QPushButton:pressed { background-color: #222; }
            """)

    def _build_metrics_table(self, parent_layout):
        from PyQt5.QtWidgets import QTableWidget
        self.metrics_table = QTableWidget(0, 4)
        self.metrics_table.setHorizontalHeaderLabels(["Algorithm", "Avg TAT", "Avg Waiting", "Avg Response"])
        self.metrics_table.setSortingEnabled(True)
        parent_layout.addWidget(QLabel("Metrics Table:"))
        parent_layout.addWidget(self.metrics_table)

        # Best label and status
        self.best_label = QLabel("Best Algorithm: N/A")
        parent_layout.addWidget(self.best_label)

    def _build_tabs(self, parent_layout):
        self.tabs = QTabWidget()
        parent_layout.addWidget(self.tabs)

    # ---------------- Helpers ----------------
    def _icon(self, name):
        path = os.path.join(ICONS_PATH, name)
        if not os.path.exists(path):
            print(f"[!] Icon NOT found: {path}")
            return QIcon()
        print(f"[+] Loaded icon: {path}")
        return QIcon(path)




    # ---------------- Row management ----------------
    def _add_row(self):
        r = self.proc_table.rowCount()
        self.proc_table.insertRow(r)
        self.proc_table.setItem(r, 0, QTableWidgetItem(f"P{r+1}"))
        for c in range(1, 4):
            itm = QTableWidgetItem("0")
            itm.setTextAlignment(Qt.AlignCenter)
            self.proc_table.setItem(r, c, itm)

    def _remove_row(self):
        if self.proc_table.rowCount() > 0:
            self.proc_table.removeRow(self.proc_table.rowCount() - 1)


    # ---------------- Input validation & process building ----------------
    def _validate_and_get_processes(self):
        procs = []
        for r in range(self.proc_table.rowCount()):
            name_item = self.proc_table.item(r, 0)
            arrival_item = self.proc_table.item(r, 1)
            burst_item = self.proc_table.item(r, 2)
            prio_item = self.proc_table.item(r, 3)
            if not arrival_item or not burst_item or not prio_item:
                continue
            name = name_item.text() if name_item and name_item.text().strip() else f"P{r+1}"
            a_s = arrival_item.text().strip()
            b_s = burst_item.text().strip()
            p_s = prio_item.text().strip()
            if not a_s or not b_s or not p_s:
                continue
            try:
                arrival = int(a_s); burst = int(b_s); priority = int(p_s)
                if arrival < 0 or burst < 0:
                    raise ValueError("Negative not allowed")
            except Exception as e:
                QMessageBox.warning(self, "Input error", f"Invalid input in row {r+1}: {e}")
                return None
            procs.append(Process(name, arrival, burst, priority))
        return procs

    # ---------------- RUN / Worker ----------------
    def _on_run(self):
        procs = self._validate_and_get_processes()
        if procs is None:
            return
        if len(procs) == 0:
            QMessageBox.information(self, "No processes", "Add at least one valid process.")
            return

        selected = [name for name, cb in self.alg_checks.items() if cb.isChecked()]
        if not selected:
            QMessageBox.information(self, "No algorithm", "Select at least one algorithm.")
            return

        compute_best_only = self.rb_best.isChecked()
        quantum = int(self.quantum_spin.value())
        higher_priority = bool(self.prio_checkbox.isChecked())

        # disable UI
        self.run_btn.setEnabled(False)
        self.best_label.setText("Best Algorithm: computing...")
        self.status.showMessage("Running algorithms...")

        # start worker
        self.worker = Worker(procs, selected, quantum, compute_best_only, higher_priority)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    # ---------------- Worker finished handler (optimized) ----------------
    def _on_finished(self, metrics_all, gantt_results, compute_best_only):
        # Re-enable UI
        self.run_btn.setEnabled(True)
        self.status.showMessage("Finished running algorithms", 4000)

        # Temporarily disable sorting to avoid shuffling
        self.metrics_table.setSortingEnabled(False)

        # Clear existing canvases map
        self.gantt_canvases = {}

        # Populate metrics table robustly
        self.metrics_table.setRowCount(0)
        if metrics_all:
            # Insert algorithm names as rows (keeps stable order)
            for alg in metrics_all.keys():
                row = self.metrics_table.rowCount()
                self.metrics_table.insertRow(row)
                self.metrics_table.setItem(row, 0, QTableWidgetItem(alg))

            # Fill metrics data by key
            for row in range(self.metrics_table.rowCount()):
                alg_name = self.metrics_table.item(row, 0).text()
                m = metrics_all.get(alg_name, {})
                self.metrics_table.setItem(row, 1, QTableWidgetItem(f"{m.get('Avg TAT', 0.0):.2f}"))
                self.metrics_table.setItem(row, 2, QTableWidgetItem(f"{m.get('Avg Waiting', 0.0):.2f}"))
                self.metrics_table.setItem(row, 3, QTableWidgetItem(f"{m.get('Avg Response', 0.0):.2f}"))

            self.metrics_table.resizeColumnsToContents()

            # Determine best algorithm and update label
            best_alg = min(metrics_all.items(), key=lambda kv: (kv[1]["Avg Waiting"], kv[1]["Avg TAT"]))[0]
            self.best_label.setText(f"Best Algorithm: {best_alg}")

            # Highlight best row
            for row in range(self.metrics_table.rowCount()):
                alg_name = self.metrics_table.item(row, 0).text()
                for col in range(self.metrics_table.columnCount()):
                    item = self.metrics_table.item(row, col)
                    if not item:
                        continue
                    if alg_name == best_alg:
                        item.setBackground(QColor(0, 150, 0))
                        item.setForeground(QColor(255, 255, 255))
                        font = item.font()
                        font.setBold(True)
                        item.setFont(font)
                    else:
                        # reset style for non-best rows
                        item.setBackground(QColor(0, 0, 0, 0))
                        item.setForeground(QColor(220, 220, 220))
                        font = item.font()
                        font.setBold(False)
                        item.setFont(font)
        else:
            self.best_label.setText("Best Algorithm: N/A")

        # Re-enable sorting and default sort
        self.metrics_table.setSortingEnabled(True)
        try:
            self.metrics_table.sortItems(1, Qt.AscendingOrder)
        except Exception:
            pass

        # Populate Gantt tabs (show either best-only gantt_results or all)
        self.tabs.clear()
        if gantt_results:
            for alg, procs in gantt_results.items():
                tab = QW()
                vbox = QVL()
                canvas = MplCanvas(width=10, height=max(3, 0.6 * max(1, len(procs))))
                try:
                    canvas.plot_gantt(procs)
                except Exception:
                    canvas.clear()
                    canvas.ax.text(0.5, 0.5, "Cannot plot Gantt for this algorithm", ha="center", va="center")
                    canvas.draw()

                # store canvas for export
                self.gantt_canvases[alg] = canvas

                vbox.addWidget(canvas)
                tab.setLayout(vbox)
                self.tabs.addTab(tab, alg)

        # Done
        self.status.showMessage("Results updated", 3000)

    # ---------------- Exports ----------------
    def export_metrics_csv(self):
        if self.metrics_table.rowCount() == 0:
            QMessageBox.warning(self, "Warning", "No metrics to export!")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", self.last_export_folder, "CSV Files (*.csv)")
        if not path:
            return

        data = []
        for row in range(self.metrics_table.rowCount()):
            row_vals = []
            for col in range(self.metrics_table.columnCount()):
                item = self.metrics_table.item(row, col)
                row_vals.append(item.text() if item else "")
            data.append(row_vals)

        df = pd.DataFrame(data, columns=[self.metrics_table.horizontalHeaderItem(c).text()
                                         for c in range(self.metrics_table.columnCount())])
        df.to_csv(path, index=False)
        self.last_export_folder = os.path.dirname(path)
        QMessageBox.information(self, "Success", f"Metrics exported to {path}!")
        self.status.showMessage(f"Exported CSV to {path}", 4000)

    def export_metrics_excel(self):
        try:
            import openpyxl  # ensure engine available
        except Exception:
            pass

        if self.metrics_table.rowCount() == 0:
            QMessageBox.warning(self, "Warning", "No metrics to export!")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Save Excel", self.last_export_folder, "Excel Files (*.xlsx)")
        if not path:
            return

        data = []
        for row in range(self.metrics_table.rowCount()):
            row_vals = []
            for col in range(self.metrics_table.columnCount()):
                item = self.metrics_table.item(row, col)
                row_vals.append(item.text() if item else "")
            data.append(row_vals)

        df = pd.DataFrame(data, columns=[self.metrics_table.horizontalHeaderItem(c).text()
                                         for c in range(self.metrics_table.columnCount())])
        df.to_excel(path, index=False)
        self.last_export_folder = os.path.dirname(path)
        QMessageBox.information(self, "Success", f"Metrics exported to {path}!")
        self.status.showMessage(f"Exported Excel to {path}", 4000)

    def export_gantt_png(self):
        if not self.gantt_canvases:
            QMessageBox.warning(self, "Warning", "No Gantt charts to export!")
            return

        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Save PNGs", self.last_export_folder)
        if not folder:
            return

        for alg, canvas in self.gantt_canvases.items():
            filename = f"Gantt_{alg.replace(' ', '_')}.png"
            filepath = os.path.join(folder, filename)
            try:
                # canvas.fig may be a Figure in our MplCanvas implementation
                if hasattr(canvas, "fig"):
                    canvas.fig.savefig(filepath, dpi=300, bbox_inches="tight")
                else:
                    # fallback: save the canvas' underlying figure
                    canvas.figure.savefig(filepath, dpi=300, bbox_inches="tight")
            except Exception as e:
                print("Failed to save:", e)

        self.last_export_folder = folder
        QMessageBox.information(self, "Success", f"Gantt charts exported to {folder}!")
        self.status.showMessage(f"Exported Gantt PNGs to {folder}", 4000)

