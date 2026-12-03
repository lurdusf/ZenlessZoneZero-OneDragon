"""HoYoPlay 启动器自动「开始游戏」。

Steam 版 / 独立 HoYoPlay 版直接运行 ZenlessZoneZero.exe 时，游戏会转交给 HoYoPlay 启动器
（HYP.exe / launcher.exe），停在启动器界面等人点「开始游戏」。这里找到该启动器窗口，
用 OCR 确认右下角按钮是「开始游戏」后再点击；按钮是其它内容（例如「更新」）时不点，
避免自动开始大体积下载。
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import psutil
from PIL import ImageGrab

from one_dragon.utils.log_utils import log

if TYPE_CHECKING:
    from zzz_od.context.zzz_context import ZContext

LAUNCHER_PROCESS_NAMES: frozenset[str] = frozenset({'hyp.exe', 'launcher.exe'})
LAUNCHER_TITLE_KEYWORDS: tuple[str, ...] = ('zenless', '绝区零')
START_GAME_WORDS: tuple[str, ...] = ('start game', 'startgame', '开始游戏', '開始遊戲')

# 「开始游戏」按钮所在区域（相对启动器窗口的比例：左、上、右、下）
BUTTON_REGION: tuple[float, float, float, float] = (0.60, 0.78, 1.00, 0.97)

_user32 = ctypes.windll.user32
_DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = ctypes.c_void_p(-4)


@contextmanager
def _physical_pixels():
    """临时让当前线程按物理像素工作，使窗口坐标、截图和点击处于同一坐标系。"""
    previous = None
    try:
        previous = _user32.SetThreadDpiAwarenessContext(_DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2)
    except Exception:  # noqa: BLE001 旧系统没有该 API，按原坐标系继续
        previous = None
    try:
        yield
    finally:
        if previous:
            _user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(previous))


def standalone_launcher_path(game_path: str) -> str | None:
    """Steam 版 / HoYoPlay 独立版的启动器路径。

    这类安装的结构是 `<根目录>/HYP.exe`（或 launcher.exe）+ `<根目录>/games/ZenlessZoneZero Game/ZenlessZoneZero.exe`。
    多游戏共用的 HoYoPlay（根目录名为 HoYoPlay）和其它安装返回 None，保持直接运行游戏 exe 的原有方式。
    """
    game_dir = Path(game_path).parent
    if game_dir.parent.name.lower() != 'games':
        return None
    root = game_dir.parent.parent
    if root.name.lower() == 'hoyoplay':
        return None
    for name in ('HYP.exe', 'launcher.exe'):
        candidate = root / name
        if candidate.is_file():
            return str(candidate)
    return None


def find_launcher_window() -> int | None:
    """返回本游戏 HoYoPlay 启动器的可见主窗口句柄，没有则返回 None。"""
    found: list[int] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def _callback(hwnd: int, _lparam: int) -> bool:
        if not _user32.IsWindowVisible(hwnd) or _user32.IsIconic(hwnd):
            return True
        length = _user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        _user32.GetWindowTextW(hwnd, buffer, length + 1)
        title = buffer.value.lower()
        if not any(keyword in title for keyword in LAUNCHER_TITLE_KEYWORDS):
            return True
        pid = wintypes.DWORD()
        _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        try:
            name = psutil.Process(pid.value).name().lower()
        except (psutil.Error, OSError):
            return True
        if name in LAUNCHER_PROCESS_NAMES:
            found.append(hwnd)
        return True

    _user32.EnumWindows(_callback, 0)
    return found[0] if found else None


def _window_rect(hwnd: int) -> tuple[int, int, int, int]:
    rect = wintypes.RECT()
    _user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right, rect.bottom


def _click_screen(x: int, y: int) -> None:
    _user32.SetCursorPos(x, y)
    time.sleep(0.05)
    _user32.mouse_event(0x0002, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTDOWN
    time.sleep(0.08)
    _user32.mouse_event(0x0004, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTUP


def try_start_game(ctx: ZContext) -> str:
    """启动器停在界面时点击「开始游戏」。

    Returns:
        'no_launcher'：没有找到启动器窗口；
        'clicked'：已点击「开始游戏」；
        'unknown_button:<文本>'：按钮不是「开始游戏」（例如需要更新），未点击。
    """
    hwnd = find_launcher_window()
    if hwnd is None:
        return 'no_launcher'

    with _physical_pixels():
        _user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        _user32.SetForegroundWindow(hwnd)
        time.sleep(0.5)
        left, top, right, bottom = _window_rect(hwnd)
        width, height = right - left, bottom - top
        if width < 200 or height < 150:
            return 'no_launcher'
        rl, rt, rr, rb = BUTTON_REGION
        box = (left + int(width * rl), top + int(height * rt), left + int(width * rr), top + int(height * rb))
        image = np.array(ImageGrab.grab(bbox=box, all_screens=True).convert('RGB'))

        ocr_results = ctx.ocr.run_ocr(image)
        texts = [text for text in ocr_results.keys() if text and text.strip()]
        for text, match_list in ocr_results.items():
            normalized = text.strip().lower()
            if not any(word in normalized for word in START_GAME_WORDS):
                continue
            match = match_list.max
            click_x = box[0] + match.x + match.w // 2
            click_y = box[1] + match.y + match.h // 2
            log.info('HoYoPlay launcher is waiting: clicking "%s" at (%d, %d)', text, click_x, click_y)
            _click_screen(click_x, click_y)
            return 'clicked'

    log.warning('HoYoPlay launcher button is not "Start Game", not clicking: %s', texts)
    return 'unknown_button:' + ' '.join(texts)
