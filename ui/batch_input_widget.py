from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import Qt as QtGui
from qfluentwidgets import PushButton, InfoBar, InfoBarPosition


class BatchInputWidget(QWidget):
    data_changed = Signal()

    def __init__(self):
        super().__init__()
        self.table: QTableWidget
        self.parameters = []
        self.parameter_descriptions = {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        button_layout = QHBoxLayout()

        self.add_row_btn = PushButton("添加行")
        self.add_row_btn.clicked.connect(self.add_row)

        self.delete_row_btn = PushButton("删除选中行")
        self.delete_row_btn.clicked.connect(self.delete_selected_rows)

        self.copy_row_btn = PushButton("复制选中行")
        self.copy_row_btn.clicked.connect(self.copy_selected_row)

        self.clear_all_btn = PushButton("清空所有数据")
        self.clear_all_btn.clicked.connect(self.clear_all_data)

        button_layout.addWidget(self.add_row_btn)
        button_layout.addWidget(self.delete_row_btn)
        button_layout.addWidget(self.copy_row_btn)
        button_layout.addWidget(self.clear_all_btn)
        button_layout.addStretch()

        self.table = QTableWidget()
        self.table.itemChanged.connect(self.on_item_changed)

        # 设置表格基本属性
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setMinimumHeight(120)  # 减少最小高度
        self.table.setShowGrid(True)
        self.table.setWordWrap(True)
        self.table.setVisible(True)  # 确保表格可见

        # 启用编辑功能
        self.table.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked | QTableWidget.EditTrigger.EditKeyPressed)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        layout.addLayout(button_layout)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def set_parameters(self, parameters, parameter_descriptions=None):
        """设置表格的参数列"""
        self.parameters = parameters
        self.parameter_descriptions = parameter_descriptions or {}

        if not parameters:
            self.table.setColumnCount(0)
            self.table.setRowCount(0)
            return

        # 清空表格
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(len(parameters))

        # 设置表头标签 - 第一行
        self.table.setHorizontalHeaderLabels(parameters)

        # 设置表头属性
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )  # 根据内容自动调整列宽
        header.setDefaultSectionSize(150)
        header.setMinimumSectionSize(100)
        header.setVisible(True)

        # 设置垂直表头
        vertical_header = self.table.verticalHeader()
        vertical_header.setVisible(True)
        vertical_header.setDefaultSectionSize(30)

        # 添加描述行作为第一行数据
        if parameter_descriptions:
            self.table.insertRow(0)
            for col, param in enumerate(parameters):
                description = parameter_descriptions.get(param, "")
                item = QTableWidgetItem(description)
                # 设置描述行不可选择和不可编辑
                item.setFlags(item.flags() & ~QtGui.ItemFlag.ItemIsEditable & ~QtGui.ItemFlag.ItemIsSelectable & ~QtGui.ItemFlag.ItemIsEnabled)
                # item.setBackground(
                #     header.palette().color(header.backgroundRole())
                # )  # 使用表头背景色
                item.setForeground(
                    header.palette().color(header.foregroundRole())
                )  # 使用表头前景色
                self.table.setItem(0, col, item)

            # 设置第一行的高度，增加高度以适应长文本
            self.table.setRowHeight(0, 60)

            # 设置描述行的垂直表头为空
            self.table.setVerticalHeaderItem(0, QTableWidgetItem(""))

    def add_row(self, data=None):
        """添加新行"""
        # 如果没有参数，显示提示信息
        if not self.parameters:
            InfoBar.warning(
                title="提示",
                content="请先选择一个模板",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        row_count = self.table.rowCount()
        # 如果有描述行，新行应该从第二行开始插入
        insert_row = 1 if self.parameter_descriptions and row_count == 0 else row_count
        self.table.insertRow(insert_row)

        # 设置行号
        row_number = insert_row if not self.parameter_descriptions else insert_row - 1
        self.table.setVerticalHeaderItem(insert_row, QTableWidgetItem(str(row_number + 1)))

        for col in range(len(self.parameters)):
            item = QTableWidgetItem("")
            if data and isinstance(data, (list, tuple)) and col < len(data):
                item.setText(str(data[col]))
            elif data and isinstance(data, dict):
                param_name = self.parameters[col]
                item.setText(str(data.get(param_name, "")))

            # 设置占位符文本
            param_name = self.parameters[col]
            placeholder = f"请输入{param_name.replace('_', ' ')}"
            item.setToolTip(placeholder)
            self.table.setItem(insert_row, col, item)

        # 自动选中新添加的行的第一个单元格
        if self.table.rowCount() > 0:
            self.table.setCurrentCell(insert_row, 0)

        self.data_changed.emit()

    def delete_selected_rows(self):
        """删除选中的行"""
        selected_rows = set()
        for item in self.table.selectedItems():
            row = item.row()
            # 如果有描述行，跳过第0行（描述行）
            if self.parameter_descriptions and row == 0:
                continue
            selected_rows.add(row)

        if not selected_rows:
            InfoBar.warning(
                title="提示",
                content="请先选择要删除的行",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        for row in sorted(selected_rows, reverse=True):
            self.table.removeRow(row)

        # 重新编号所有行
        self.renumber_rows()

        self.data_changed.emit()

    def copy_selected_row(self):
        """复制选中的行"""
        selected_items = self.table.selectedItems()
        if not selected_items:
            InfoBar.warning(
                title="提示",
                content="请先选择要复制的行",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        # 获取选中的行（排除描述行）
        selected_rows = set()
        for item in selected_items:
            row = item.row()
            if self.parameter_descriptions and row == 0:
                continue
            selected_rows.add(row)

        if not selected_rows:
            InfoBar.warning(
                title="提示",
                content="请选择有效的数据行进行复制",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        # 复制每一行
        for row in sorted(selected_rows):
            row_data = []
            for col in range(len(self.parameters)):
                item = self.table.item(row, col)
                value = item.text() if item else ""
                row_data.append(value)

            # 在选中行后面插入新行
            insert_row = row + 1
            self.table.insertRow(insert_row)

            # 设置行号
            row_number = insert_row if not self.parameter_descriptions else insert_row - 1
            self.table.setVerticalHeaderItem(insert_row, QTableWidgetItem(str(row_number + 1)))

            # 复制数据
            for col, value in enumerate(row_data):
                new_item = QTableWidgetItem(value)
                param_name = self.parameters[col]
                placeholder = f"请输入{param_name.replace('_', ' ')}"
                new_item.setToolTip(placeholder)
                self.table.setItem(insert_row, col, new_item)

        # 重新编号所有行
        self.renumber_rows()

        self.data_changed.emit()

    def renumber_rows(self):
        """重新编号所有数据行"""
        start_row = 1 if self.parameter_descriptions else 0
        for row in range(start_row, self.table.rowCount()):
            row_number = row - start_row + 1
            self.table.setVerticalHeaderItem(row, QTableWidgetItem(str(row_number)))

    def clear_all_data(self):
        """清空所有数据但保留表头"""
        # 只清空数据行，保留列结构
        while self.table.rowCount() > 0:
            self.table.removeRow(0)
        self.data_changed.emit()

        # 如果有描述信息，重新添加描述行
        if self.parameter_descriptions:
            self.table.insertRow(0)
            header = self.table.horizontalHeader()
            for col, param in enumerate(self.parameters):
                description = self.parameter_descriptions.get(param, "")
                item = QTableWidgetItem(description)
                item.setFlags(item.flags() & ~QtGui.ItemFlag.ItemIsEditable & ~QtGui.ItemFlag.ItemIsSelectable & ~QtGui.ItemFlag.ItemIsEnabled)  # 设置为只读且不可选择
                item.setBackground(
                    header.palette().color(header.backgroundRole())
                )  # 使用表头背景色
                item.setForeground(
                    header.palette().color(header.foregroundRole())
                )  # 使用表头前景色
                self.table.setItem(0, col, item)

            # 设置第一行的高度，增加高度以适应长文本
            self.table.setRowHeight(0, 60)

            # 设置描述行的垂直表头为空
            self.table.setVerticalHeaderItem(0, QTableWidgetItem(""))

        self.data_changed.emit()

    def get_all_data(self):
        """获取所有行的数据"""
        data = []
        start_row = 1 if self.parameter_descriptions else 0  # 跳过描述行
        for row in range(start_row, self.table.rowCount()):
            row_data = {}
            for col in range(len(self.parameters)):
                item = self.table.item(row, col)
                value = item.text() if item else ""
                row_data[self.parameters[col]] = value
            data.append(row_data)
        return data

    def on_item_changed(self):
        """当表格项改变时发出信号"""
        self.data_changed.emit()

    def get_row_count(self):
        """获取行数（不包括描述行）"""
        return max(0, self.table.rowCount() - (1 if self.parameter_descriptions else 0))
