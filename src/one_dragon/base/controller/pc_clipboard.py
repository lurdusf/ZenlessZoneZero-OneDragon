import time

import pywintypes
import win32clipboard
import win32con
from pynput.keyboard import Controller, Key

from one_dragon.utils.log_utils import log, mask_text


class PcClipboard:

    @staticmethod
    def copy_and_paste(text: str) -> None:
        """
        将给定的文本复制到剪贴板，然后再从剪贴板粘贴出来。

        :param text: 要复制到剪贴板的文本
        :return: 无
        """
        PcClipboard.copy_string(text)
        PcClipboard.paste_text()
        PcClipboard.empty_clipboard()

    @staticmethod
    def empty_clipboard() -> None:
        """
        清空剪贴板的内容。

        :return: 无
        """
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
        finally:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    @staticmethod
    def copy_string(text: str) -> None:
        """
        将给定的文本复制到剪贴板。

        :param text: 要复制到剪贴板的文本
        :return: 无
        """
        try:
            # 脱敏（前后10%的字符不加密）
            log.info(f'Copying text to clipboard: {mask_text(text)}')
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text, win32con.CF_UNICODETEXT)
            log.info('Copied text to clipboard')
        finally:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    @staticmethod
    def paste_text() -> str:
        """
        从剪贴板粘贴文本，并模拟按下 Ctrl+V 组合键。

        :return: 从剪贴板获取的文本，如果获取失败则返回空字符串
        """
        keyboard = Controller()

        try:
            log.info('Pasting text, checking clipboard')
            win32clipboard.OpenClipboard()
            data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            log.info(f'Pasting text, got: {mask_text(data)}')
        except pywintypes.error:
            data = ''
        finally:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

        # 使用 pynput 模拟粘贴操作
        log.info('Pasting text, pressing Ctrl+V')
        log.debug('Pasting text, pressing Ctrl')
        with keyboard.pressed(Key.ctrl):
            time.sleep(0.2)
            log.debug('Pasting text, pressing V')
            keyboard.press('v')
            time.sleep(0.2)
            log.debug('Pasting text, releasing V')
            keyboard.release('v')

        return data
