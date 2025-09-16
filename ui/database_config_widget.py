from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QTextCursor
from qfluentwidgets import (PushButton, CardWidget, LineEdit, PrimaryPushButton,
                          InfoBar, InfoBarPosition, SpinBox, FluentIcon, TextEdit)
import pymysql
from datetime import datetime


class DatabaseConfigWidget(QWidget):
    connection_changed = Signal(bool)  # 连接状态改变信号

    def __init__(self):
        super().__init__()
        self.connection = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(15)

        # 数据库连接配置区域
        config_card = CardWidget()
        config_layout = QVBoxLayout()
        config_layout.setContentsMargins(15, 15, 15, 15)
        config_layout.setSpacing(10)

        # 连接配置表单
        form_layout = QVBoxLayout()

        # 主机地址
        host_layout = QHBoxLayout()
        host_layout.addWidget(QLabel("主机地址:"))
        self.host_input = LineEdit()
        self.host_input.setPlaceholderText("例如: localhost")
        self.host_input.setText("localhost")
        host_layout.addWidget(self.host_input)
        form_layout.addLayout(host_layout)

        # 端口
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("端口:"))
        self.port_input = SpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.setValue(3306)
        port_layout.addWidget(self.port_input)
        port_layout.addStretch()
        form_layout.addLayout(port_layout)

        # 用户名
        username_layout = QHBoxLayout()
        username_layout.addWidget(QLabel("用户名:"))
        self.username_input = LineEdit()
        self.username_input.setPlaceholderText("数据库用户名")
        username_layout.addWidget(self.username_input)
        form_layout.addLayout(username_layout)

        # 密码
        password_layout = QHBoxLayout()
        password_layout.addWidget(QLabel("密码:"))
        self.password_input = LineEdit()
        self.password_input.setPlaceholderText("数据库密码")
        self.password_input.setEchoMode(LineEdit.EchoMode.Password)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)

        # 数据库名
        dbname_layout = QHBoxLayout()
        dbname_layout.addWidget(QLabel("数据库名:"))
        self.dbname_input = LineEdit()
        self.dbname_input.setPlaceholderText("数据库名称")
        self.dbname_input.setText("hssysys")
        dbname_layout.addWidget(self.dbname_input)
        form_layout.addLayout(dbname_layout)

        config_layout.addLayout(form_layout)

        # 连接按钮区域
        button_layout = QHBoxLayout()
        self.connect_btn = PrimaryPushButton("连接数据库")
        self.connect_btn.clicked.connect(self.toggle_connection)
        button_layout.addWidget(self.connect_btn)
        button_layout.addStretch()

        self.status_label = QLabel("未连接")
        self.status_label.setStyleSheet("color: gray;")
        button_layout.addWidget(self.status_label)

        config_layout.addLayout(button_layout)
        config_card.setLayout(config_layout)

        # SQL执行区域
        exec_card = CardWidget()
        exec_layout = QVBoxLayout()
        exec_layout.setContentsMargins(15, 15, 15, 15)
        exec_layout.setSpacing(10)

        # SQL执行控件
        sql_control_layout = QHBoxLayout()
        sql_control_layout.addWidget(QLabel("SQL执行:"))

        self.execute_btn = PushButton("执行SQL")
        self.execute_btn.clicked.connect(self.execute_sql)
        self.execute_btn.setEnabled(False)
        sql_control_layout.addWidget(self.execute_btn)

        sql_control_layout.addStretch()

        exec_layout.addLayout(sql_control_layout)

        # SQL输入区域
        self.sql_input = TextEdit()
        self.sql_input.setPlaceholderText("请输入要执行的SQL语句...")
        self.sql_input.setMinimumHeight(100)
        exec_layout.addWidget(self.sql_input)

        # 执行结果表格
        self.result_table = QTableWidget()
        self.result_table.setAlternatingRowColors(True)
        self.result_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.result_table.setMinimumHeight(200)
        self.result_table.setShowGrid(True)
        self.result_table.setVisible(True)

        header = self.result_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setVisible(True)

        vertical_header = self.result_table.verticalHeader()
        vertical_header.setVisible(True)

        exec_layout.addWidget(self.result_table)
        exec_card.setLayout(exec_layout)

        # 执行日志区域
        log_card = CardWidget()
        log_layout = QVBoxLayout()
        log_layout.setContentsMargins(15, 15, 15, 15)
        log_layout.setSpacing(10)

        log_header_layout = QHBoxLayout()
        log_header_layout.addWidget(QLabel("执行日志"))
        log_header_layout.addStretch()

        self.clear_log_btn = PushButton("清空日志")
        self.clear_log_btn.clicked.connect(self.clear_log)
        log_header_layout.addWidget(self.clear_log_btn)

        log_layout.addLayout(log_header_layout)

        self.log_display = TextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setMinimumHeight(100)
        self.log_display.setPlaceholderText("执行日志将显示在这里...")
        log_layout.addWidget(self.log_display)

        log_card.setLayout(log_layout)

        # 添加到主布局
        layout.addWidget(config_card)
        layout.addWidget(exec_card, 2)  # 给执行区域更多空间
        layout.addWidget(log_card, 1)

        self.setLayout(layout)

    def toggle_connection(self):
        """切换数据库连接状态"""
        if self.connection is None:
            self.connect_database()
        else:
            self.disconnect_database()

    def connect_database(self):
        """连接数据库"""
        try:
            host = self.host_input.text().strip()
            port = self.port_input.value()
            username = self.username_input.text().strip()
            password = self.password_input.text()
            dbname = self.dbname_input.text().strip()

            if not all([host, username, password, dbname]):
                InfoBar.warning(
                    title="提示",
                    content="请填写完整的数据库连接信息",
                    orient=InfoBarPosition.TOP,
                    parent=self
                )
                return

            self.connection = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                database=dbname,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )

            self.connect_btn.setText("断开连接")
            self.status_label.setText("已连接")
            self.status_label.setStyleSheet("color: green;")
            self.execute_btn.setEnabled(True)

            self.log_message(f"成功连接到数据库 {host}:{port}/{dbname}")
            self.connection_changed.emit(True)

            InfoBar.success(
                title="成功",
                content="数据库连接成功",
                orient=InfoBarPosition.TOP,
                parent=self
            )

        except Exception as e:
            self.log_message(f"连接失败: {str(e)}")
            InfoBar.error(
                title="错误",
                content=f"数据库连接失败: {str(e)}",
                orient=InfoBarPosition.TOP,
                parent=self
            )

    def disconnect_database(self):
        """断开数据库连接"""
        if self.connection:
            try:
                self.connection.close()
                self.connection = None
                self.connect_btn.setText("连接数据库")
                self.status_label.setText("未连接")
                self.status_label.setStyleSheet("color: gray;")
                self.execute_btn.setEnabled(False)

                self.log_message("数据库连接已断开")
                self.connection_changed.emit(False)

                InfoBar.success(
                    title="成功",
                    content="数据库连接已断开",
                    orient=InfoBarPosition.TOP,
                    parent=self
                )

            except Exception as e:
                self.log_message(f"断开连接时出错: {str(e)}")

    def execute_sql(self, sql_text=None):
        """执行SQL语句"""
        if not self.connection:
            InfoBar.warning(
                title="提示",
                content="请先连接数据库",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        # 获取SQL文本，优先使用传入的参数，其次从输入框获取
        if sql_text is None or sql_text == "" or sql_text is False:
            sql_text = self.sql_input.toPlainText().strip()

        if not sql_text:
            InfoBar.warning(
                title="提示",
                duration=2000,
                content="请输入要执行的SQL语句",
                orient=InfoBarPosition.TOP,
                parent=self
            )
            return

        print(f"DEBUG: 将执行的SQL: '{sql_text[:50]}...'")

        try:
            with self.connection.cursor() as cursor:
                # 记录执行开始时间
                start_time = datetime.now()

                cursor.execute(sql_text)

                # 判断是否为查询语句
                if sql_text.strip().upper().startswith('SELECT'):
                    result = cursor.fetchall()
                    elapsed = (datetime.now() - start_time).total_seconds()

                    self.display_result(result)
                    self.log_message(f"查询成功，返回 {len(result)} 行数据，耗时 {elapsed:.2f} 秒")
                else:
                    # INSERT, UPDATE, DELETE 等操作
                    affected_rows = cursor.rowcount
                    self.connection.commit()
                    elapsed = (datetime.now() - start_time).total_seconds()

                    # 清空结果表格
                    self.result_table.setRowCount(0)
                    self.result_table.setColumnCount(0)

                    self.log_message(f"执行成功，影响 {affected_rows} 行数据，耗时 {elapsed:.2f} 秒")

                    InfoBar.success(
                        title="成功",
                        content=f"SQL执行成功，影响 {affected_rows} 行",
                        orient=InfoBarPosition.TOP,
                        parent=self
                    )

        except Exception as e:
            if self.connection:
                self.connection.rollback()

            self.log_message(f"执行失败: {str(e)}")

            InfoBar.error(
                title="错误",
                content=f"SQL执行失败: {str(e)}",
                orient=InfoBarPosition.TOP,
                parent=self
            )

    def display_result(self, result):
        """显示查询结果"""
        if not result:
            self.result_table.setRowCount(0)
            self.result_table.setColumnCount(0)
            return

        # 设置列名
        columns = list(result[0].keys())
        self.result_table.setColumnCount(len(columns))
        self.result_table.setHorizontalHeaderLabels(columns)

        # 填充数据
        self.result_table.setRowCount(len(result))
        for row_idx, row_data in enumerate(result):
            for col_idx, (key, value) in enumerate(row_data.items()):
                item = QTableWidgetItem(str(value) if value is not None else "NULL")
                self.result_table.setItem(row_idx, col_idx, item)

    def log_message(self, message):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"

        current_text = self.log_display.toPlainText()
        new_text = current_text + log_entry
        self.log_display.setPlainText(new_text)

        # 滚动到底部
        cursor = self.log_display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_display.setTextCursor(cursor)

    def clear_log(self):
        """清空日志"""
        self.log_display.clear()
        self.log_message("日志已清空")

    def get_current_sql(self):
        """获取当前SQL文本（用于外部调用）"""
        # 这个方法可以被子类重写或通过信号连接
        return None
