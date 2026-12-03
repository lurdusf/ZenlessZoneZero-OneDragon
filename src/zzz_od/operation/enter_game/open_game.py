import os
import subprocess
import sys
import time

from one_dragon.base.operation.operation import Operation
from one_dragon.base.operation.operation_edge import node_from
from one_dragon.base.operation.operation_node import operation_node
from one_dragon.base.operation.operation_round_result import OperationRoundResult
from one_dragon.utils.i18_utils import gt
from one_dragon.utils.log_utils import log
from zzz_od.context.zzz_context import ZContext
from zzz_od.operation.enter_game import hoyoplay_launcher
from zzz_od.operation.enter_game.auto_hdr import DisableAutoHDR, EnableAutoHDR


class OpenGame(Operation):

    def __init__(self, ctx: ZContext):
        self.ctx: ZContext = ctx
        Operation.__init__(self, ctx, op_name=gt('打开游戏'),
                           need_check_game_win=False)

    @operation_node(name='打开游戏', is_start_node=True, screenshot_before_round=False)
    def open_game(self) -> OperationRoundResult:
        """禁用自动 HDR + 启动游戏 exe。"""
        hdr_op = DisableAutoHDR(self.ctx)
        hdr_op.execute()

        if self.ctx.game_account_config.game_path == '':
            return self.round_fail('未配置游戏路径，请前往 [ 账户管理 ] -> [ 游戏路径 ] 手动设置')
        full_path = self.ctx.game_account_config.game_path
        dir_path = os.path.dirname(full_path)
        exe_name = os.path.basename(full_path)

        # Steam 版 / HoYoPlay 独立版（安装根目录有 launcher.exe）：直接运行游戏 exe 会在标题画面后自行退出，
        # 必须从启动器「开始游戏」启动。这里改为打开启动器，由「等待游戏打开」节点自动点击「开始游戏」。
        launcher_path = hoyoplay_launcher.standalone_launcher_path(full_path)
        if launcher_path is not None:
            if hoyoplay_launcher.find_launcher_window() is None:
                log.info('Opening the HoYoPlay launcher (Steam / standalone install): %s', launcher_path)
                subprocess.Popen(
                    f'cmd /c "start "" /d "{os.path.dirname(launcher_path)}" "{os.path.basename(launcher_path)}" & exit"',
                    creationflags=subprocess.CREATE_BREAKAWAY_FROM_JOB if not getattr(sys, 'frozen', False) else 0,
                )
            else:
                log.info('HoYoPlay launcher is already open, starting the game from it')
            return self.round_success(wait=5)

        log.info('Trying to launch the game automatically, path: %s', full_path)
        command = f'cmd /c "start "" /d "{dir_path}" "{exe_name}"'
        if self.ctx.game_config.launch_argument:
            screen_size = self.ctx.game_config.screen_size
            screen_width = screen_size.split('x')[0]
            screen_height = screen_size.split('x')[1]
            full_screen = self.ctx.game_config.full_screen
            popup_window = "-popupwindow" if self.ctx.game_config.popup_window else ""
            monitor = self.ctx.game_config.monitor
            arguement = (f'{self.ctx.game_config.launch_argument_advance}'
                         f' -screen-width {screen_width} -screen-height {screen_height}'
                         f' -screen-fullscreen {full_screen} {popup_window} -monitor {monitor}')
            command = f'{command} {arguement}'
        command = f'{command} & exit"'
        log.info('Command line %s', command)

        if not getattr(sys, 'frozen', False):
            # CREATE_BREAKAWAY_FROM_JOB:启动器用进程组管理时,使子进程逃离 jobobject,
            # 避免 OneDragon-Launcher.exe 退出后游戏被杀死。
            subprocess.Popen(
                command,
                creationflags=subprocess.CREATE_BREAKAWAY_FROM_JOB
            )
        else:
            subprocess.Popen(command)

        return self.round_success(wait=5)

    @node_from(from_name='打开游戏')
    @operation_node(name='等待游戏打开', node_max_retry_times=90, screenshot_before_round=False)
    def wait_game(self) -> OperationRoundResult:
        """等游戏窗口就绪 → 激活窗口 + 恢复 HDR。

        Steam 版 / HoYoPlay 独立版会停在 HoYoPlay 启动器界面，这里识别到后自动点「开始游戏」。
        """
        self.ctx.controller.init_game_win()
        if self.ctx.controller.is_game_window_ready:
            self.ctx.controller.active_window()
            hdr_op = EnableAutoHDR(self.ctx)
            hdr_op.execute()
            return self.round_success()

        now = time.time()
        if now - self._last_launcher_check >= 3:
            self._last_launcher_check = now
            # 点过后给游戏 20 秒启动时间，再看启动器是否还停在原处
            if now - self._last_launcher_click >= 20:
                state = hoyoplay_launcher.try_start_game(self.ctx)
                if state == 'clicked':
                    self._last_launcher_click = now
                elif state.startswith('unknown_button:'):
                    return self.round_fail(
                        f'HoYoPlay launcher needs attention (button: {state.split(":", 1)[1]})')
        return self.round_retry(wait=1)

    def handle_init(self) -> None:
        self._last_launcher_check: float = 0
        self._last_launcher_click: float = 0
