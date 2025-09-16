import sys
import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QApplication, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from qfluentwidgets import (
    FluentWindow,
    ComboBox,
    TextEdit,
    PushButton,
    setTheme,
    Theme,
    InfoBar,
    InfoBarPosition,
    TitleLabel,
    CardWidget,
    FluentIcon,
)
from core.sql_generator import SQLGenerator
from ui.batch_input_widget import BatchInputWidget
from ui.database_config_widget import DatabaseConfigWidget


class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.sql_generator = SQLGenerator()
        self.current_template = None
        self.template_keys = []  # 保存模板的索引对应关系
        self.init_ui()
        self.init_window()

    def init_window(self):
        """初始化窗口设置"""
        self.setWindowTitle("SQL模板填充工具")
        self.resize(1200, 800)
        
        # 设置窗口图标
        icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        setTheme(Theme.AUTO)

    def init_ui(self):
        """初始化用户界面"""
        # SQL模板填充工具选项卡
        central_widget = QWidget()
        central_widget.setObjectName("mainInterface")
        self.addSubInterface(central_widget, FluentIcon.HOME, "SQL模板填充工具")

        # 数据库配置选项卡
        database_widget = DatabaseConfigWidget()
        database_widget.setObjectName("databaseInterface")
        self.addSubInterface(database_widget, FluentIcon.SETTING, "数据库配置")

        # 连接数据库执行SQL的信号
        database_widget.connection_changed.connect(self.on_database_connection_changed)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 10, 20, 20)
        main_layout.setSpacing(15)

        title_label = TitleLabel("SQL模板填充工具")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFixedHeight(40)
        main_layout.addWidget(title_label)

        control_layout = QHBoxLayout()
        control_layout.setSpacing(10)

        control_layout.addWidget(QLabel("选择模板:"))

        self.template_combo = ComboBox()
        self.template_combo.currentIndexChanged.connect(self.on_template_changed)
        control_layout.addWidget(self.template_combo)

        control_layout.addStretch()

        self.record_count_label = QLabel("记录条数: 0")
        control_layout.addWidget(self.record_count_label)

        main_layout.addLayout(control_layout)

        # 参数输入区域
        input_card = CardWidget()
        input_layout = QVBoxLayout()
        input_layout.setContentsMargins(15, 15, 15, 15)
        input_layout.setSpacing(10)
        input_layout.addWidget(QLabel("参数输入"))

        self.batch_input = BatchInputWidget()
        self.batch_input.data_changed.connect(self.on_data_changed)
        input_layout.addWidget(self.batch_input)

        input_card.setLayout(input_layout)

        # SQL预览区域
        preview_card = CardWidget()
        preview_layout = QVBoxLayout()
        preview_layout.setContentsMargins(15, 15, 15, 15)
        preview_layout.setSpacing(10)

        sql_header_layout = QHBoxLayout()
        sql_header_layout.addWidget(QLabel("SQL预览"))
        sql_header_layout.addStretch()

        self.copy_btn = PushButton("复制SQL")
        self.copy_btn.clicked.connect(self.copy_sql)
        sql_header_layout.addWidget(self.copy_btn)

        self.execute_btn = PushButton("执行SQL")
        self.execute_btn.clicked.connect(self.execute_current_sql)
        self.execute_btn.setEnabled(False)
        sql_header_layout.addWidget(self.execute_btn)

        preview_layout.addLayout(sql_header_layout)

        self.sql_preview = TextEdit()
        self.sql_preview.setReadOnly(True)
        self.sql_preview.setMinimumHeight(150)  # 减少最小高度
        self.sql_preview.setPlainText("请选择模板开始使用...")
        preview_layout.addWidget(self.sql_preview)

        preview_card.setLayout(preview_layout)

        # 添加到主布局，平分剩余空间
        main_layout.addWidget(input_card, 1)  # 拉伸因子为1
        main_layout.addWidget(preview_card, 1)  # 拉伸因子为1

        central_widget.setLayout(main_layout)

        # 保存数据库配置组件的引用
        self.database_widget = database_widget

        # 在所有UI组件创建完成后加载模板
        self.load_templates()

    def load_templates(self):
        """加载模板到下拉框"""
        template_names = self.sql_generator.template_manager.get_template_names()

        self.template_combo.clear()  # 清空现有项目
        self.template_keys = []  # 清空索引数组

        for key, name in template_names.items():
            self.template_combo.addItem(name)
            self.template_keys.append(key)  # 保存索引对应关系

        # 设置默认选择第一个模板
        if self.template_combo.count() > 0:
            self.template_combo.setCurrentIndex(0)
            # 手动初始化第一个模板
            self.init_first_template()

    def init_first_template(self):
        """初始化第一个模板"""
        if self.template_keys:
            first_key = self.template_keys[0]
            self.current_template = first_key
            parameters = self.sql_generator.get_parameters_for_template(first_key)
            descriptions = self.sql_generator.get_parameter_descriptions(first_key)
            self.batch_input.set_parameters(parameters, descriptions)
            self.batch_input.add_row()
            self.update_sql_preview()

    def on_template_changed(self):
        """模板改变时的处理"""
        current_index = self.template_combo.currentIndex()

        if 0 <= current_index < len(self.template_keys):
            template_key = self.template_keys[current_index]
            self.current_template = template_key
            parameters = self.sql_generator.get_parameters_for_template(template_key)
            descriptions = self.sql_generator.get_parameter_descriptions(template_key)

            self.batch_input.set_parameters(parameters, descriptions)
            # 清除现有行并添加一行作为示例
            self.batch_input.clear_all_data()
            self.batch_input.add_row()
            self.update_sql_preview()

    def on_data_changed(self):
        """数据改变时更新预览"""
        self.update_sql_preview()
        self.update_record_count()

    def update_sql_preview(self):
        """更新SQL预览"""
        if not self.current_template:
            self.sql_preview.setPlainText("请选择模板...")
            return

        data = self.batch_input.get_all_data()
        if not data or all(not any(row.values()) for row in data):
            # 显示模板示例
            template_info = self.sql_generator.template_manager.get_template(self.current_template)
            if template_info:
                example_sql = template_info['base_sql'].replace('{values_rows}', template_info['values_template'])
                self.sql_preview.setPlainText(f"-- 模板示例：\n{example_sql}")
            return

        sql = self.sql_generator.generate_sql(self.current_template, data)
        if sql:
            self.sql_preview.setPlainText(sql)
        else:
            self.sql_preview.setPlainText("请填写完整的参数数据...")

    def update_record_count(self):
        """更新记录条数显示"""
        count = self.batch_input.get_row_count()
        self.record_count_label.setText(f"记录条数: {count}")

    def copy_sql(self):
        """复制SQL到剪贴板"""
        sql_text = self.sql_preview.toPlainText()
        if sql_text and not sql_text.startswith("请选择模板") and not sql_text.startswith("请填写"):
            clipboard = QApplication.clipboard()
            # 如果是模板示例，去掉注释前缀
            if sql_text.startswith("-- 模板示例：\n"):
                sql_text = sql_text.replace("-- 模板示例：\n", "")
            clipboard.setText(sql_text)
            InfoBar.success(
                title="成功",
                content="SQL已复制到剪贴板",
                orient=InfoBarPosition.TOP,
                parent=self
            )
        else:
            InfoBar.warning(
                title="提示",
                content="没有可复制的SQL内容",
                orient=InfoBarPosition.TOP,
                parent=self
            )

    def on_database_connection_changed(self, connected):
        """数据库连接状态改变时的处理"""
        self.execute_btn.setEnabled(connected)

    def execute_current_sql(self):
        """执行当前SQL"""
        if not self.database_widget.connection:
            InfoBar.warning(
                title="提示",
                content="请先连接数据库",
                orient=InfoBarPosition.TOP,
                parent=self,
            )
            return

        sql_text = self.sql_preview.toPlainText()
        if (
            not sql_text
            or sql_text.startswith("请选择模板")
            or sql_text.startswith("请填写")
        ):
            InfoBar.warning(
                title="提示",
                content="没有可执行的SQL内容",
                orient=InfoBarPosition.TOP,
                parent=self,
            )
            return

        # 如果是模板示例，去掉注释前缀
        if sql_text.startswith("-- 模板示例：\n"):
            sql_text = sql_text.replace("-- 模板示例：\n", "")

        # 调用数据库组件的执行方法
        self.database_widget.execute_sql(sql_text)
