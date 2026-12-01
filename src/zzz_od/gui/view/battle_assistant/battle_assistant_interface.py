from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    FluentIcon,
    HyperlinkButton,
    InfoBar,
    MessageBox,
    PushButton,
    SegmentedWidget,
    ToolButton,
)

from one_dragon.base.controller.pc_button import pc_button_utils
from one_dragon.base.operation.context_event_bus import ContextEventItem
from one_dragon.utils.i18_utils import gt
from one_dragon_qt.utils.config_utils import get_prop_adapter
from one_dragon_qt.view.app_run_interface import AppRunInterface
from one_dragon_qt.widgets.base_interface import BaseInterface
from one_dragon_qt.widgets.column import Column
from one_dragon_qt.widgets.setting_card.combo_box_setting_card import (
    ComboBoxSettingCard,
)
from one_dragon_qt.widgets.setting_card.multi_push_setting_card import (
    MultiPushSettingCard,
)
from one_dragon_qt.widgets.setting_card.spin_box_setting_card import (
    DoubleSpinBoxSettingCard,
)
from one_dragon_qt.widgets.setting_card.switch_setting_card import SwitchSettingCard
from zzz_od.application.battle_assistant.auto_battle import auto_battle_const
from zzz_od.application.battle_assistant.auto_battle.auto_battle_app import (
    AutoBattleApp,
)
from zzz_od.application.battle_assistant.auto_battle_config import (
    get_auto_battle_config_file_path,
    get_auto_battle_op_config_list,
)
from zzz_od.application.battle_assistant.dodge_assitant import dodge_assistant_const
from zzz_od.context.zzz_context import ZContext
from zzz_od.gui.view.battle_assistant.battle_state_display import (
    BattleStateDisplay,
    TaskDisplay,
)


class BattleAssistantInterface(AppRunInterface):
    """战斗助手界面，合并自动战斗和闪避助手，整个配置区域使用 QStackedWidget"""

    auto_op_loaded_signal = Signal()

    MODE_AUTO_BATTLE = '自动战斗'
    MODE_DODGE_ASSISTANT = '闪避助手'

    def __init__(self, ctx: ZContext, parent=None):
        # 只调 BaseInterface.__init__，跳过 VerticalScrollInterface / AppRunInterface 的 init
        BaseInterface.__init__(
            self,
            object_name='battle_assistant_interface',
            nav_text_cn='战斗助手',
            nav_icon=FluentIcon.GAME,
            parent=parent,
        )
        self.ctx: ZContext = ctx
        self.app_id: str = auto_battle_const.APP_ID
        self._init = False  # VerticalScrollInterface 的 guard
        self.auto_op_loaded_signal.connect(self._on_auto_op_loaded_signal)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _init_layout(self) -> None:
        if self._init:
            return
        self._init = True

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(11, 11, 11, 11)

        # 内层左右分栏
        content_hbox = QHBoxLayout()
        content_hbox.setContentsMargins(0, 0, 0, 0)
        content_hbox.setSpacing(12)
        outer_layout.addLayout(content_hbox, stretch=1)

        # ---- 左侧 ----
        left_content = self.get_content_widget()
        content_hbox.addWidget(left_content, stretch=1)

        # ---- 右侧：状态面板 ----
        right_widget = QWidget()
        right_widget.setMinimumWidth(350)
        right_widget.setMaximumWidth(400)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.task_display = TaskDisplay(self.ctx)
        right_layout.addWidget(self.task_display)
        self.battle_state_display = BattleStateDisplay(self.ctx)
        right_layout.addWidget(self.battle_state_display)
        content_hbox.addWidget(right_widget, stretch=0)

    # ------------------------------------------------------------------
    # 页面构建
    # ------------------------------------------------------------------

    def get_widget_at_top(self) -> QWidget:
        top = Column()

        # SegmentedWidget 模式切换
        self.mode_segment = SegmentedWidget()
        self.mode_segment.addItem(
            routeKey=self.MODE_AUTO_BATTLE, text=gt(self.MODE_AUTO_BATTLE),
            onClick=lambda: self._apply_mode(self.MODE_AUTO_BATTLE),
        )
        self.mode_segment.addItem(
            routeKey=self.MODE_DODGE_ASSISTANT, text=gt(self.MODE_DODGE_ASSISTANT),
            onClick=lambda: self._apply_mode(self.MODE_DODGE_ASSISTANT),
        )
        top.add_widget(self.mode_segment)

        # 整个配置区域 QStackedWidget（高度跟随当前页面）
        self.mode_stacked = QStackedWidget()
        self.auto_battle_page = self._build_auto_battle_page()
        self.dodge_page = self._build_dodge_page()
        self.mode_stacked.addWidget(self.auto_battle_page)
        self.mode_stacked.addWidget(self.dodge_page)
        self.mode_stacked.currentChanged.connect(self._on_stacked_page_changed)
        top.add_widget(self.mode_stacked)

        # 共用设置（两种模式共享）
        self.gpu_opt = SwitchSettingCard(
            icon=FluentIcon.GAME, title='GPU Compute', content='Can be disabled if the game drops frames',
        )
        top.add_widget(self.gpu_opt)

        self.screenshot_opt = DoubleSpinBoxSettingCard(
            icon=FluentIcon.GAME, title='Screenshot Interval (s)',
            content='Usually 0.02. On a slow PC, set the game to 30 FPS and low graphics first',
            minimum=0.02, maximum=0.1,
        )
        top.add_widget(self.screenshot_opt)

        self.background_mode_opt = SwitchSettingCard(
            icon=FluentIcon.ROBOT,
            title='Background Mode (Exclusive)',
            content='Background mode for this feature only; set it up in Settings → Game Settings',
        )
        self.background_mode_opt.value_changed.connect(self._on_background_mode_changed)
        top.add_widget(self.background_mode_opt)

        self.mode_segment.setCurrentItem(self.MODE_AUTO_BATTLE)

        return top

    def _build_auto_battle_page(self) -> QWidget:
        page = Column()

        # 使用说明
        desc_btn = PushButton(gt('如何让AI打得更好？'))
        desc_btn.clicked.connect(self._on_desc_clicked)

        guide_btn = HyperlinkButton(
            text=gt('查看指南'),
            url='https://one-dragon.com/zzz/zh/feat/feat_game_assistant.html'
        )

        shared_btn = HyperlinkButton(
            text=gt('前往社区'),
            url='https://pd.qq.com/g/onedrag00n'
        )

        help_card = MultiPushSettingCard(
            icon=FluentIcon.HELP,
            title='Instructions',
            content='Read the guide before using or asking questions',
            btn_list=[desc_btn, guide_btn, shared_btn]
        )
        page.add_widget(help_card)

        # 战斗配置
        self.config_opt = ComboBoxSettingCard(
            icon=FluentIcon.GAME, title='Battle Config',
            content='General config auto-picks a matching team config; report any issues',
        )
        self.config_del_btn = ToolButton(FluentIcon.DELETE)
        self.config_del_btn.clicked.connect(self._on_auto_battle_del_clicked)
        self.config_opt.hBoxLayout.addWidget(self.config_del_btn, alignment=Qt.AlignmentFlag.AlignRight)
        self.config_opt.hBoxLayout.addSpacing(16)
        page.add_widget(self.config_opt)

        # 自动战斗独有
        self.auto_ultimate_opt = SwitchSettingCard(
            icon=FluentIcon.GAME, title='Ultimate When Ready', content='Release the Ultimate immediately regardless of timing',
        )
        page.add_widget(self.auto_ultimate_opt)

        self.merged_opt = SwitchSettingCard(
            icon=FluentIcon.GAME, title='Use Merged Config File', content='Disable only to debug template files; keep it on normally',
        )
        page.add_widget(self.merged_opt)

        return page

    def _build_dodge_page(self) -> QWidget:
        page = Column()

        # 闪避方式
        self.dodge_opt = ComboBoxSettingCard(icon=FluentIcon.GAME, title='Dodge Method')
        self.dodge_del_btn = ToolButton(FluentIcon.DELETE)
        self.dodge_opt.hBoxLayout.addWidget(self.dodge_del_btn, alignment=Qt.AlignmentFlag.AlignRight)
        self.dodge_opt.hBoxLayout.addSpacing(16)
        self.dodge_del_btn.clicked.connect(self._on_dodge_del_clicked)
        page.add_widget(self.dodge_opt)

        return page

    # ------------------------------------------------------------------
    # Mode switching
    # ------------------------------------------------------------------

    def _on_stacked_page_changed(self, index: int) -> None:
        """切换页面时，让 QStackedWidget 高度跟随当前页面"""
        for i in range(self.mode_stacked.count()):
            w = self.mode_stacked.widget(i)
            if i == index:
                w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            else:
                w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Ignored)
        self.mode_stacked.adjustSize()

    def _apply_mode(self, mode: str) -> None:
        is_auto = mode == self.MODE_AUTO_BATTLE
        self.app_id = auto_battle_const.APP_ID if is_auto else dodge_assistant_const.APP_ID

        self.mode_stacked.setCurrentWidget(
            self.auto_battle_page if is_auto else self.dodge_page
        )
        self.task_display.setVisible(is_auto)
        self.task_display.set_update_display(is_auto)

    # ------------------------------------------------------------------
    # Config initialisation
    # ------------------------------------------------------------------

    def _init_config_cards(self) -> None:
        # auto battle
        self._update_auto_battle_config_opts()
        self.config_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'auto_battle_config')
        )
        self.auto_ultimate_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'auto_ultimate_enabled')
        )
        self.merged_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'use_merged_file')
        )

        # dodge
        self._update_dodge_way_opts()
        self.dodge_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'dodge_assistant_config')
        )

        # shared
        self.gpu_opt.init_with_adapter(
            get_prop_adapter(self.ctx.model_config, 'flash_classifier_gpu')
        )
        self.screenshot_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'screenshot_interval')
        )
        self.background_mode_opt.init_with_adapter(
            get_prop_adapter(self.ctx.battle_assistant_config, 'background_mode')
        )

    # ------------------------------------------------------------------
    # Auto battle config
    # ------------------------------------------------------------------

    def _update_auto_battle_config_opts(self) -> None:
        self.config_opt.set_options_by_list(get_auto_battle_op_config_list('auto_battle'))

    def _on_auto_battle_del_clicked(self) -> None:
        item = self.config_opt.getValue()
        if item is None:
            return
        path = Path(get_auto_battle_config_file_path('auto_battle', str(item)))
        path.unlink(missing_ok=True)
        self._update_auto_battle_config_opts()

    # ------------------------------------------------------------------
    # Dodge config
    # ------------------------------------------------------------------

    def _update_dodge_way_opts(self) -> None:
        self.dodge_opt.set_options_by_list(get_auto_battle_op_config_list('dodge'))

    def _on_dodge_del_clicked(self) -> None:
        item= self.dodge_opt.getValue()
        if item is None:
            return
        path = Path(get_auto_battle_config_file_path('dodge', str(item)))
        path.unlink(missing_ok=True)
        self._update_dodge_way_opts()

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------

    def _on_desc_clicked(self) -> None:
        content = (
            'To make your Auto Battle experience smoother, here are a few friendly tips:\n\n1. Graphics settings: we recommend limiting the game to 30 FPS and lowering the graphics quality a bit. If your PC is very powerful, 60 FPS is fine too, but please do not enable "Unlimited frame rate".\n\n2. Free up PC performance: Auto Battle relies on AI visual recognition, which needs some computing resources. Close unnecessary background programs while using it; the smoother your PC runs, the better the AI performs.\n\n3. Screenshot interval: so the AI doesn\'t miss any key moment, make sure it takes at least 20 screenshots per second. After all, we can\'t expect the AI to pull off esports-level moves from a single frame.\n\n4. Key bindings: we strongly recommend binding Chain Attack "Left", "Right" and "Cancel" to their own keys instead of sharing keys with Basic Attack, dodge or Ultimate. Notably, almost all Chain Attack mistakes come from sharing the same key. With the default bindings, a Basic Attack can easily trigger the Chain Attack by accident when it appears; separate keys make combat more precise.\n\nFor example, set Chain Left to 1, Chain Right to 3 and Cancel to 2\n\n5. Special situations: the AI is still learning and can\'t yet handle boss phase changes or special-state attacks perfectly. When this happens, you may need to pause Auto Battle and handle it manually.\n\n6. Best display setup: for accurate recognition, set the game resolution to 1920x1080 and turn off HDR. Also make sure the game screen isn\'t covered by other windows so the AI can see everything.\n\nHave fun!'
        )
        w = MessageBox(gt("使用说明"), content, self.window())
        w.cancelButton.hide()
        w.yesButton.setText(gt("确认"))
        w.exec()

    def _on_background_mode_changed(self, value: bool) -> None:
        if value and not pc_button_utils.is_vgamepad_installed():
            self.background_mode_opt.setValue(False, emit_signal=False)
            if self.background_mode_opt.adapter is not None:
                self.background_mode_opt.adapter.set_value(False)
            else:
                self.ctx.battle_assistant_config.background_mode = False
            InfoBar.warning(
                title='Background mode unavailable',
                content='vgamepad / ViGEmBus not detected, please install the virtual gamepad driver first',
                parent=self,
                duration=5000,
            )

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def on_interface_shown(self) -> None:
        AppRunInterface.on_interface_shown(self)
        self._init_config_cards()
        self._on_background_mode_changed(self.ctx.battle_assistant_config.background_mode)
        self.ctx.listen_event(AutoBattleApp.EVENT_OP_LOADED, self._on_auto_op_loaded_event)

    def on_interface_hidden(self) -> None:
        AppRunInterface.on_interface_hidden(self)
        self.battle_state_display.set_update_display(False)
        self.task_display.set_update_display(False)

    def _on_auto_op_loaded_event(self, event: ContextEventItem) -> None:
        self.auto_op_loaded_signal.emit()

    def _on_auto_op_loaded_signal(self) -> None:
        self.battle_state_display.set_update_display(True)
        is_auto = self.mode_stacked.currentWidget() is self.auto_battle_page
        self.task_display.set_update_display(is_auto)
