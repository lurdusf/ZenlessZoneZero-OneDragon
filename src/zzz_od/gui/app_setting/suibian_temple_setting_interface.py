from __future__ import annotations

from PySide6.QtWidgets import QLabel, QWidget
from qfluentwidgets import FluentIcon

from one_dragon.base.config.config_item import ConfigItem
from one_dragon_qt.services.app_setting.app_setting_provider import GroupIdMixin
from one_dragon_qt.utils.config_utils import get_prop_adapter
from one_dragon_qt.widgets.column import Column
from one_dragon_qt.widgets.combo_box import ComboBox
from one_dragon_qt.widgets.setting_card.combo_box_setting_card import (
    ComboBoxSettingCard,
)
from one_dragon_qt.widgets.setting_card.multi_push_setting_card import (
    MultiPushSettingCard,
)
from one_dragon_qt.widgets.setting_card.spin_box_setting_card import SpinBoxSettingCard
from one_dragon_qt.widgets.setting_card.switch_setting_card import SwitchSettingCard
from one_dragon_qt.widgets.vertical_scroll_interface import VerticalScrollInterface
from zzz_od.application.suibian_temple.operations.suibian_temple_adventure_dispatch import (
    SuibianTempleAdventureDispatchDuration,
)
from zzz_od.application.suibian_temple.suibian_temple_config import (
    BangbooPrice,
    SuibianTempleAdventureMission,
    SuibianTempleConfig,
)
from zzz_od.context.zzz_context import ZContext


class SuibianTempleSettingInterface(VerticalScrollInterface, GroupIdMixin):

    def __init__(self, ctx: ZContext, parent=None):
        self.ctx: ZContext = ctx

        VerticalScrollInterface.__init__(
            self,
            object_name='zzz_suibian_temple_setting_interface',
            content_widget=None, parent=parent,
            nav_text_cn='随便观'
        )

        self.config: SuibianTempleConfig | None = None

    def get_content_widget(self) -> QWidget:
        content_widget = Column()

        self.auto_manage_switch = SwitchSettingCard(
            icon=FluentIcon.GAME,
            title='自动托管',
            content='When enabled, uses the in-game auto management for Suibian Temple tasks. Available at Suibian Temple level 35'
        )
        self.auto_manage_switch.value_changed.connect(self._on_auto_manage_toggled)
        content_widget.add_widget(self.auto_manage_switch)

        self.yum_cha_sin_switch = SwitchSettingCard(icon=FluentIcon.GAME, title='饮茶仙')
        content_widget.add_widget(self.yum_cha_sin_switch)

        self.yum_cha_sin_refresh_switch = SwitchSettingCard(icon=FluentIcon.GAME, title='Yum Cha Sin - Refresh Commissions')
        content_widget.add_widget(self.yum_cha_sin_refresh_switch)

        self.adventure_duration_opt = ComboBoxSettingCard(
            icon=FluentIcon.GAME, title='Dispatch - Duration',
            options_list=[
                ConfigItem(label=i, value=i.name)
                for i in SuibianTempleAdventureDispatchDuration
            ]
        )
        content_widget.add_widget(self.adventure_duration_opt)

        adventure_mission_options_list = [
            ConfigItem(label=i, value=i.name) for i in SuibianTempleAdventureMission
        ]
        self.adventure_mission_1_opt = ComboBox()
        self.adventure_mission_1_opt.set_items(adventure_mission_options_list)
        self.adventure_mission_2_opt = ComboBox()
        self.adventure_mission_2_opt.set_items(adventure_mission_options_list)
        self.adventure_mission_3_opt = ComboBox()
        self.adventure_mission_3_opt.set_items(adventure_mission_options_list)
        self.adventure_mission_4_opt = ComboBox()
        self.adventure_mission_4_opt.set_items(adventure_mission_options_list)

        self.adventure_mission_opt = MultiPushSettingCard(
            icon=FluentIcon.GAME, title='Dispatch - Stage Priority',
            content='Dispatch the remaining squads by priority',
            btn_list=[
                self.adventure_mission_1_opt,
                self.adventure_mission_2_opt,
                self.adventure_mission_3_opt,
                self.adventure_mission_4_opt,
            ],
        )
        content_widget.add_widget(self.adventure_mission_opt)

        self.craft_drag_times = SpinBoxSettingCard(
            icon=FluentIcon.GAME,
            title="Workshop - Max Scrolls",
            content="Skip low-tier items at the bottom",
        )
        content_widget.add_widget(self.craft_drag_times)

        self.good_goods_purchase_switch = SwitchSettingCard(
            icon=FluentIcon.SHOPPING_CART,
            title='Goods Shop Purchase',
            content='Automatically buy the selected items in the Goods Shop'
        )
        content_widget.add_widget(self.good_goods_purchase_switch)

        self.boo_box_purchase_switch = SwitchSettingCard(
            icon=FluentIcon.VIDEO, title='Bangboo Nest - Purchase',
            content='Automatically refresh and buy S-rank Bangboo. Available at Suibian Temple level 25.'
        )
        content_widget.add_widget(self.boo_box_purchase_switch)

        boo_box_price_options = [ConfigItem(label=i, value=i.name) for i in BangbooPrice]
        self.boo_box_adventure_price = ComboBox()
        self.boo_box_adventure_price.set_items(boo_box_price_options)
        self.boo_box_craft_price = ComboBox()
        self.boo_box_craft_price.set_items(boo_box_price_options)
        self.boo_box_sell_price = ComboBox()
        self.boo_box_sell_price.set_items(boo_box_price_options)

        self.boo_box_price = MultiPushSettingCard(
            icon=FluentIcon.VIDEO,
            title="Bangboo Nest - Min Purchase Price",
            btn_list=[
                QLabel('Adventure'),
                self.boo_box_adventure_price,
                QLabel('Crafting'),
                self.boo_box_craft_price,
                QLabel('Selling'),
                self.boo_box_sell_price,
            ]
        )
        content_widget.add_widget(self.boo_box_price)

        content_widget.add_stretch(1)
        return content_widget

    def on_interface_shown(self) -> None:
        VerticalScrollInterface.on_interface_shown(self)

        self.config: SuibianTempleConfig = self.ctx.run_context.get_config(
            app_id='suibian_temple',
            instance_idx=self.ctx.current_instance_idx,
            group_id=self.group_id,
        )

        self.auto_manage_switch.init_with_adapter(get_prop_adapter(self.config, 'auto_manage_enabled'))

        self.yum_cha_sin_switch.init_with_adapter(get_prop_adapter(self.config, 'yum_cha_sin'))
        self.yum_cha_sin_refresh_switch.init_with_adapter(get_prop_adapter(self.config, 'yum_cha_sin_period_refresh'))
        self.adventure_duration_opt.init_with_adapter(get_prop_adapter(self.config, 'adventure_duration'))
        self.adventure_mission_1_opt.init_with_adapter(get_prop_adapter(self.config, 'adventure_mission_1'))
        self.adventure_mission_2_opt.init_with_adapter(get_prop_adapter(self.config, 'adventure_mission_2'))
        self.adventure_mission_3_opt.init_with_adapter(get_prop_adapter(self.config, 'adventure_mission_3'))
        self.adventure_mission_4_opt.init_with_adapter(get_prop_adapter(self.config, 'adventure_mission_4'))

        self.craft_drag_times.init_with_adapter(get_prop_adapter(self.config, 'craft_drag_times'))

        self.good_goods_purchase_switch.init_with_adapter(get_prop_adapter(self.config, 'good_goods_purchase_enabled'))

        self.boo_box_purchase_switch.init_with_adapter(get_prop_adapter(self.config, 'boo_box_purchase_enabled'))
        self.boo_box_adventure_price.init_with_adapter(get_prop_adapter(self.config, 'boo_box_adventure_price'))
        self.boo_box_craft_price.init_with_adapter(get_prop_adapter(self.config, 'boo_box_craft_price'))
        self.boo_box_sell_price.init_with_adapter(
            get_prop_adapter(self.config, "boo_box_sell_price")
        )

        self._on_auto_manage_toggled(self.config.auto_manage_enabled)

    def _on_auto_manage_toggled(self, checked: bool) -> None:
        visible = not checked
        self.yum_cha_sin_switch.setVisible(visible)
        self.yum_cha_sin_refresh_switch.setVisible(visible)
        self.adventure_duration_opt.setVisible(visible)
        self.adventure_mission_opt.setVisible(visible)
        self.craft_drag_times.setVisible(visible)
