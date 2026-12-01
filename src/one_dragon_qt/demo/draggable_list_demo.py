"""
可拖动列表组件演示

演示 DraggableList 组件的使用方法。
展示如何创建可拖动交换位置的列表，支持自定义列表行内容。
采用 Fluent Design 风格设计。
支持主题切换功能。
"""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    FluentIcon,
    FluentWindow,
    InfoBar,
    InfoBarPosition,
    MessageBoxBase,
    PushButton,
    StrongBodyLabel,
    SubtitleLabel,
    Theme,
    qconfig,
    setTheme,
)

from one_dragon_qt.widgets.draggable_list import DraggableList
from one_dragon_qt.widgets.fast_scroll_area import FastScrollArea


class TaskItem:
    """任务项数据类"""

    def __init__(self, id: str, title: str, priority: str):
        self.id = id
        self.title = title
        self.priority = priority

    def __repr__(self):
        return f"TaskItem(id={self.id}, title={self.title}, priority={self.priority})"


class TaskItemWidget(CardWidget):
    """任务项的自定义显示组件"""

    def __init__(self, task: TaskItem, parent=None):
        super().__init__(parent=parent)

        # 设置固定高度
        self.setFixedHeight(60)

        # 创建布局
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # 优先级标签
        self.priority_label = QLabel()
        self._set_priority_style(task.priority)
        self.priority_label.setFixedWidth(60)
        layout.addWidget(self.priority_label)

        # 标题标签
        self.title_label = StrongBodyLabel(task.title)
        self.title_label.setWordWrap(True)
        layout.addWidget(self.title_label, 1)

        # 拖拽提示
        self.drag_hint = CaptionLabel("☰ Drag to reorder")
        self.drag_hint.setStyleSheet("color: gray;")
        layout.addWidget(self.drag_hint)

    def _set_priority_style(self, priority: str):
        """设置优先级标签的样式"""
        priority_map = {
            "高": ("🔴 High", "#d13438"),
            "中": ("🟡 Medium", "#ff8c00"),
            "低": ("🟢 Low", "#107c10"),
        }

        if priority in priority_map:
            text, color = priority_map[priority]
            self.priority_label.setText(text)
            self.priority_label.setStyleSheet(
                f"QLabel {{ "
                f"background-color: {color}; "
                f"color: white; "
                f"padding: 4px 8px; "
                f"border-radius: 4px; "
                f"font-weight: bold; "
                f" }}"
            )
            self.priority_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def update_task(self, task: TaskItem):
        """更新显示的任务信息"""
        self.title_label.setText(task.title)
        self._set_priority_style(task.priority)


class NoEffectDialog(MessageBoxBase):
    """测试对话框 - 验证 DraggableList 在对话框中的表现"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.yesButton.setText("OK")
        self.cancelButton.setText("Cancel")

        self.titleLabel = SubtitleLabel(text="DraggableList Dialog Test")
        self.viewLayout.addWidget(self.titleLabel)

        # 说明标签
        info_label = BodyLabel(
            'This dialog tests how DraggableList behaves inside MessageBoxBase.\n\nℹ️ Technical note:\nTo avoid position offsets inside a MessageBoxBase dialog,\nthis list is created with enable_opacity_effect=False.\n\n✅ Main window list: opacity effect enabled (default), fade animation while dragging\n✅ Dialog list: opacity effect disabled to avoid position offset issues'
        )
        info_label.setWordWrap(True)
        self.viewLayout.addWidget(info_label)

        # 创建可拖动列表（禁用透明度效果）
        self.test_drag_list = DraggableList(enable_opacity_effect=False)
        self.test_drag_list.order_changed.connect(self._on_order_changed)
        self.viewLayout.addWidget(self.test_drag_list)

        # 添加测试任务
        self._add_test_tasks()

        self.viewLayout.addStretch(1)

    def _add_test_tasks(self):
        """添加测试任务"""
        test_tasks = [
            TaskItem("1", "Dialog Task A", "高"),
            TaskItem("2", "Dialog Task B", "中"),
            TaskItem("3", "Dialog Task C", "低"),
        ]

        for task in test_tasks:
            widget = TaskItemWidget(task)
            # 透明度效果由 DraggableList 的 enable_opacity_effect 参数统一控制
            self.test_drag_list.add_item(task, widget)

    def _on_order_changed(self, data_list: list):
        """顺序改变时的回调"""
        print(f"Dialog list order updated: {data_list}")


class DraggableListDemo(FluentWindow):
    """可拖动列表演示窗口"""

    def __init__(self) -> None:
        """初始化演示窗口"""
        super().__init__()
        self.setWindowTitle("DraggableList - Draggable List Demo")
        self.resize(700, 500)  # 缩小高度以显示滚动条

        # 创建子界面
        self.demo_interface = QWidget()
        self.demo_interface.setObjectName("demoInterface")
        self.addSubInterface(
            self.demo_interface,
            FluentIcon.MOVE,
            "Component Demo"
        )

        # 创建布局
        layout = QVBoxLayout(self.demo_interface)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # 创建主题切换按钮
        self.theme_btn = PushButton("🌙 Switch to Dark Theme")
        self.theme_btn.clicked.connect(self._toggle_theme)
        layout.addWidget(self.theme_btn)

        # 创建组件演示区域
        self._create_demo_section(layout)

        layout.addStretch()

        # 根据当前主题更新按钮文本
        self._update_theme_btn()

    def _create_demo_section(self, layout: QVBoxLayout) -> None:
        """创建组件演示区域"""
        # 标题
        title_label = SubtitleLabel("DraggableList Component Demo")
        layout.addWidget(title_label)

        # 说明
        info_label = BodyLabel(
            'Below is how to use the draggable list component.\n\n✨ Features:\n  • Drag to swap list item positions\n  • Custom list row content\n  • Shows the current order in real time\n  • Emits an order-changed signal\n  • Opacity animation while dragging (configurable)\n  • 🆕 Auto scrolling inside scroll areas\n\n⚙️ Options:\n  enable_opacity_effect parameter (set when creating DraggableList):\n  • True (default): opacity effect enabled, items turn semi-transparent while dragged\n  • False: opacity effect disabled, avoids position offsets inside dialogs\n\n⚠️ Recommendations:\n  • Main windows: use the default (True) for the best visuals\n  • Dialogs: set to False to avoid offsets caused by nested QGraphicsEffect\n\n📝 Usage:\n  Hold the left mouse button on an item, drag it to the target position and release to swap.\n  When dragged to the edge of a scroll area, the list scrolls automatically.\n  Click the "Open Dialog Test" button to see how it behaves with the opacity effect disabled.'
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # 创建可拖动列表
        list_title = StrongBodyLabel("Task list (drag to reorder, with scroll area)")
        layout.addWidget(list_title)

        # 创建滚动区域
        scroll_area = FastScrollArea()
        scroll_area.setFixedHeight(250)  # 限制高度以显示滚动条

        # 创建列表容器和列表组件
        list_container = QWidget()
        list_layout = QVBoxLayout(list_container)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.setSpacing(0)

        self.drag_list = DraggableList()
        self.drag_list.order_changed.connect(self._on_order_changed)
        list_layout.addWidget(self.drag_list)
        list_layout.addStretch()

        scroll_area.setWidget(list_container)
        layout.addWidget(scroll_area)

        # 添加示例任务（增加到10个）
        self._add_sample_tasks()

        # 显示当前顺序的标签
        self.result_label = CaptionLabel("Current order: 10 tasks loaded")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        # 添加操作按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.add_btn = PushButton("➕ Add New Task")
        self.add_btn.clicked.connect(self._add_new_task)
        btn_layout.addWidget(self.add_btn)

        self.reset_btn = PushButton("🔄 Reset List")
        self.reset_btn.clicked.connect(self._reset_list)
        btn_layout.addWidget(self.reset_btn)

        self.test_dialog_btn = PushButton("🔍 Open Dialog Test")
        self.test_dialog_btn.clicked.connect(self._open_test_dialog)
        btn_layout.addWidget(self.test_dialog_btn)

        layout.addLayout(btn_layout)

    def _add_sample_tasks(self) -> None:
        """添加示例任务"""
        sample_tasks = [
            TaskItem("1", "Finish requirements analysis document", "高"),
            TaskItem("2", "Design system architecture", "高"),
            TaskItem("3", "Implement core feature modules", "中"),
            TaskItem("4", "Write unit tests", "中"),
            TaskItem("5", "Prepare user manual", "低"),
            TaskItem("6", "Code review and refactoring", "高"),
            TaskItem("7", "Performance optimization", "中"),
            TaskItem("8", "Integration testing", "高"),
            TaskItem("9", "Deploy to production", "高"),
            TaskItem("10", "User training", "低"),
        ]

        for task in sample_tasks:
            widget = TaskItemWidget(task)
            self.drag_list.add_item(task, widget)

    def _on_order_changed(self, data_list: list) -> None:
        """当顺序改变时更新显示"""
        task_count = len(data_list)
        order_text = " → ".join([f"{task.title[:4]}..." for task in data_list[:5]])
        if task_count > 5:
            order_text += f" → ... ({task_count} items total)"

        self.result_label.setText(f"✅ Current order ({task_count} items):\n{order_text}")

        # 显示成功提示
        InfoBar.success(
            title="Order Updated",
            content="List item positions swapped",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP,
            duration=2000,
            parent=self
        )

    def _add_new_task(self) -> None:
        """添加新任务"""
        task_count = self.drag_list.get_item_count()
        new_task = TaskItem(
            str(task_count + 1),
            f"New Task {task_count + 1}",
            "中"
        )
        widget = TaskItemWidget(new_task)
        self.drag_list.add_item(new_task, widget)

        # 更新显示
        self._on_order_changed(self.drag_list.get_data_list())

    def _reset_list(self) -> None:
        """重置列表"""
        self.drag_list.clear()
        self._add_sample_tasks()

        # 更新显示
        self._on_order_changed(self.drag_list.get_data_list())

        InfoBar.info(
            title="List Reset",
            content="Restored the initial task list",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP,
            duration=2000,
            parent=self
        )

    def _toggle_theme(self) -> None:
        """切换主题"""
        current_theme = qconfig.theme
        new_theme = Theme.DARK if current_theme == Theme.LIGHT else Theme.LIGHT
        setTheme(new_theme)
        self._update_theme_btn()

    def _update_theme_btn(self) -> None:
        """更新主题按钮文本"""
        if qconfig.theme == Theme.LIGHT:
            self.theme_btn.setText("🌙 Switch to Dark Theme")
        else:
            self.theme_btn.setText("☀️ Switch to Light Theme")

    def _open_test_dialog(self) -> None:
        """打开测试对话框"""
        dialog = NoEffectDialog(parent=self)
        result = dialog.exec()

        if result:
            InfoBar.success(
                title="Test Complete",
                content="Dialog test completed",
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )


def main() -> None:
    """主函数"""
    app = QApplication(sys.argv)
    window = DraggableListDemo()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
