from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout
from qfluentwidgets import FluentIconBase, FluentStyleSheet, SettingCard
from qfluentwidgets.components.settings.setting_card import SettingIconWidget

from one_dragon.utils.i18_utils import gt
from one_dragon_qt.utils.layout_utils import IconSize, Margins


class SettingCardBase(SettingCard):

    def __init__(self, icon: str | QIcon | FluentIconBase, title, content=None,
                 icon_size: IconSize = IconSize(16, 16),
                 margins: Margins = Margins(16, 16, 0, 16),
                 parent=None):
        QFrame.__init__(self, parent=parent)

        # 初始化布局
        self.hBoxLayout = QHBoxLayout(self)
        self.vBoxLayout = QVBoxLayout()

        # 设置固定高度
        self.setFixedHeight(50)

        # 设置水平布局属性
        self.hBoxLayout.setSpacing(0)
        self.hBoxLayout.setContentsMargins(margins.left, 0, margins.right, 0)
        self.hBoxLayout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        # 设置垂直布局属性
        self.vBoxLayout.setSpacing(0)
        self.vBoxLayout.setContentsMargins(0, 0, 0, 0)
        self.vBoxLayout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        # 设置初始参数
        self.titleLabel = QLabel(gt(title), self)
        self.contentLabel = QLabel(gt(content), self)

        # 设置最大宽度限制，防止文字过长撑大窗口
        self.contentLabel.setMaximumWidth(500)

        # 处理内容显示
        self.contentLabel.setVisible(content is not None and len(content) > 0)

        # 如果有图标，初始化图标组件
        if icon:
            self.iconLabel = SettingIconWidget(icon, self)
            self.iconLabel.setFixedSize(icon_size.width, icon_size.height)
            self.hBoxLayout.addWidget(self.iconLabel, 0, Qt.AlignmentFlag.AlignLeft)

        # 添加组件到布局
        self.hBoxLayout.addSpacing(margins.top)
        self.hBoxLayout.addLayout(self.vBoxLayout)
        self.vBoxLayout.addWidget(self.titleLabel, 0, Qt.AlignmentFlag.AlignLeft)
        self.vBoxLayout.addWidget(self.contentLabel, 0, Qt.AlignmentFlag.AlignLeft)
        self.hBoxLayout.addSpacing(margins.bottom)
        self.hBoxLayout.addStretch(1)

        # 设置样式
        self.contentLabel.setObjectName("contentLabel")
        FluentStyleSheet.SETTING_CARD.apply(self)

        # 完整说明文字；显示时按卡片里实际可用的宽度省略，悬停提示显示全文（英文翻译通常比中文长）
        self._full_content: str = self.contentLabel.text()
        self.contentLabel.setMinimumWidth(1)  # 允许布局压窄说明，避免并排卡片把页面撑宽
        self._apply_elided_content()

    def _content_available_width(self) -> int:
        """估算说明文字可用的宽度：卡片宽度减去左侧图标/边距和右侧控件。"""
        lay = self.hBoxLayout
        left = lay.contentsMargins().left()
        right = lay.contentsMargins().right()
        after_text = False
        for i in range(lay.count()):
            item = lay.itemAt(i)
            if item.layout() is self.vBoxLayout:
                after_text = True
                continue
            widget = item.widget()
            if widget is not None:
                if widget.isHidden():
                    continue
                size = widget.sizeHint().width()
            elif item.spacerItem() is not None:
                size = item.minimumSize().width()  # 固定间距；弹性空白最小为 0
            else:
                size = item.sizeHint().width()
            if after_text:
                right += size + lay.spacing()
            else:
                left += size + lay.spacing()
        return self.width() - left - right - 8

    def _apply_elided_content(self) -> None:
        """按可用宽度省略过长的说明文字，并把全文放到悬停提示里。"""
        label = self.contentLabel
        full = self._full_content or ''
        width = min(label.maximumWidth(), self._content_available_width())
        if width < 80:  # 尚未布局或卡片过窄时不省略，避免只剩省略号
            width = label.maximumWidth()
        elided = label.fontMetrics().elidedText(full, Qt.TextElideMode.ElideRight, width)
        if label.text() != elided:
            label.setText(elided)
        label.setToolTip(full if elided != full else '')

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._apply_elided_content()  # 窗口缩放、并排卡片时重新计算省略

    def showEvent(self, event) -> None:
        """样式表字体在显示前才生效，显示时按实际字体重新计算省略"""
        super().showEvent(event)
        self._apply_elided_content()

    def setContent(self, content: str):
        """设置卡片内容"""
        self._full_content = content if content is not None else ''
        self._apply_elided_content()
        self.contentLabel.setVisible(content is not None and len(content) > 0)  # 根据内容设置可见性

    def setIconSize(self, width: int, height: int):
        """设置图标的固定大小"""
        if hasattr(self, "iconLabel"):  # 确保 iconLabel 已初始化
            self.iconLabel.setFixedSize(width, height)
