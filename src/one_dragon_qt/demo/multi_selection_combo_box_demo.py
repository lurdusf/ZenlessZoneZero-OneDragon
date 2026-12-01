"""
多选下拉框组件演示

演示 MultiSelectionComboBox 和 MultiSelectionComboBoxSettingCard 组件的使用方法。
采用 Fluent Design 风格设计。
支持主题切换功能。
"""

import sys
from enum import Enum

from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget

from qfluentwidgets import (
    setTheme, Theme, qconfig, FluentIcon,
    PushButton, FluentWindow,
    SubtitleLabel, BodyLabel, CaptionLabel, StrongBodyLabel
)
from one_dragon_qt.widgets.multi_selection_combo_box import MultiSelectionComboBox
from one_dragon_qt.widgets.setting_card.multi_selection_combo_box_setting_card import MultiSelectionComboBoxSettingCard
from one_dragon.base.config.config_item import ConfigItem


class ModeEnum(Enum):
    """模式枚举示例 - 文本长度不同，方便观察标签宽度计算和换行效果"""
    SHORT = ConfigItem(label="短", value="short", desc="短文本")
    MEDIUM = ConfigItem(label="中等长度文本", value="medium", desc="中等长度")
    LONG = ConfigItem(label="这是一个非常非常长的文本标签", value="long", desc="长文本")
    WORK = ConfigItem(label="工作", value="work", desc="高效办公")
    GAME = ConfigItem(label="游戏", value="game", desc="娱乐和游戏")
    STUDY = ConfigItem(label="学习", value="study", desc="专注学习")
    REST = ConfigItem(label="休息", value="rest", desc="放松休息")
    SPORT = ConfigItem(label="运动健身", value="sport", desc="运动和健身")
    READING = ConfigItem(label="阅读书籍", value="reading", desc="阅读好书")
    SOCIAL = ConfigItem(label="社交互动", value="social", desc="朋友聚会")
    ENTERTAINMENT = ConfigItem(label="娱乐休闲放松", value="entertainment", desc="休闲娱乐")
    CREATION = ConfigItem(label="创作设计", value="creation", desc="设计创作")
    MEDITATION = ConfigItem(label="冥想放松", value="meditation", desc="冥想放松")


class MultiSelectionComboBoxDemo(FluentWindow):
    """多选下拉框演示窗口"""

    def __init__(self) -> None:
        """初始化演示窗口"""
        super().__init__()
        self.setWindowTitle("MultiSelectionComboBox - Fluent Design Style Demo")
        self.resize(600, 500)

        # 创建子界面
        self.demo_interface = QWidget()
        self.demo_interface.setObjectName("demoInterface")
        self.addSubInterface(
            self.demo_interface,
            FluentIcon.GAME,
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
        title_label = SubtitleLabel("MultiSelectionComboBox Component Demo")
        layout.addWidget(title_label)

        # 说明
        info_label = BodyLabel(
            'Two usages are shown below:\n1. Basic component: MultiSelectionComboBox\n2. Setting card: MultiSelectionComboBoxSettingCard (for settings pages)\n\nOption texts have different lengths (short/medium/long) to show tag width calculation and auto wrapping.\nClick the dropdown to select multiple options; selected items are shown as tags.\nClick the ✕ button on a tag to remove that option.'
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # 1. 基础组件（固定宽度）
        basic_title = StrongBodyLabel("1. Basic component (fixed width 400px)")
        layout.addWidget(basic_title)

        self.combo_box = MultiSelectionComboBox(
            fixed_width=400  # 固定宽度
        )
        self.combo_box.set_placeholder_text("Select mode...")

        # 从枚举获取所有 ConfigItem
        items = [mode.value for mode in ModeEnum]
        self.combo_box.add_items(items)
        self.combo_box.selection_changed.connect(self._on_selection_changed)

        layout.addWidget(self.combo_box)

        # 显示当前选中的值
        self.result_label = CaptionLabel("Selected: none")
        layout.addWidget(self.result_label)

        # 2. SettingCard（使用 min/max_width，在 setting card 可用宽度内自适应）
        card_title = StrongBodyLabel("2. Setting card (SettingCard, min=200px, max=auto)")
        layout.addWidget(card_title)

        self.setting_card = MultiSelectionComboBoxSettingCard(
            icon=FluentIcon.GAME,
            title="Mode Selection",
            content="Select run mode",
            options_enum=ModeEnum
        )
        self.setting_card.value_changed.connect(lambda v: print(f"SettingCard selected: {v}"))
        layout.addWidget(self.setting_card)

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

    def _on_selection_changed(self, values: list) -> None:
        """当选择改变时更新显示"""
        if values:
            self.result_label.setText(f"✅ Selected ({len(values)} items): {', '.join(str(v) for v in values)}")
        else:
            self.result_label.setText("❌ Selected: none")


def main() -> None:
    """主函数"""
    app = QApplication(sys.argv)
    window = MultiSelectionComboBoxDemo()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
