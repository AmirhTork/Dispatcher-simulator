from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem
from PyQt5.QtCore import Qt

class ProcessInputTable(QTableWidget):
    def __init__(self, rows=4, parent=None):
        super().__init__(rows, 4, parent)
        self.setHorizontalHeaderLabels(["Process", "Arrival", "Burst", "Priority"])
        self.setAlternatingRowColors(True)
        self.init_defaults(rows)

    def init_defaults(self, rows):
        for i in range(rows):
            self.setItem(i, 0, QTableWidgetItem(f"P{i+1}"))
            for j in range(1,4):
                item = QTableWidgetItem("0")
                item.setTextAlignment(Qt.AlignCenter)
                self.setItem(i, j, item)

    def get_processes(self):
        procs = []
        for r in range(self.rowCount()):
            try:
                name_item = self.item(r,0)
                name = name_item.text() if name_item else f"P{r+1}"
                arrival = int(self.item(r,1).text())
                burst = int(self.item(r,2).text())
                priority = int(self.item(r,3).text())
                procs.append((name, arrival, burst, priority))
            except Exception:
                continue
        return procs
