# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvFindContoursStep(CvStep):

    def __init__(self):
        self.mode_map = {
            'EXTERNAL': cv2.RETR_EXTERNAL,
            'LIST': cv2.RETR_LIST,
            'CCOMP': cv2.RETR_CCOMP,
            'TREE': cv2.RETR_TREE,
        }
        self.method_map = {
            'NONE': cv2.CHAIN_APPROX_NONE,
            'SIMPLE': cv2.CHAIN_APPROX_SIMPLE,
        }
        super().__init__('查找轮廓')

    def get_description(self) -> str:
        return "Find contours in a binary image. `mode` is the contour retrieval mode, `method` is the contour approximation method. `draw_contours` decides whether to draw the contours on the image."

    def get_params(self) -> Dict[str, Any]:
        return {
            'mode': {'type': 'enum', 'default': 'EXTERNAL', 'options': list(self.mode_map.keys()), 'label': 'Contour Retrieval Mode', 'tooltip': 'EXTERNAL: outermost contours only. LIST: all contours, no hierarchy. TREE: full hierarchy.'},
            'method': {'type': 'enum', 'default': 'SIMPLE', 'options': list(self.method_map.keys()), 'label': 'Contour Approximation Method', 'tooltip': 'SIMPLE: compress horizontal, vertical and diagonal segments, keeping only endpoints. NONE: store all contour points.'},
            'draw_contours': {'type': 'bool', 'default': True, 'label': 'Draw Contours', 'tooltip': 'Whether to draw the found contours with green lines on the debug image.'},
        }

    def _execute(self, context: CvPipelineContext, mode: str = 'EXTERNAL', method: str = 'SIMPLE', draw_contours: bool = True, **_kwargs):
        if context.mask_image is None:
            return

        # 【防卡死措施】：检查输入图像的噪点比例
        height, width = context.mask_image.shape
        total_pixels = height * width
        if total_pixels == 0:
            context.error_str = "Error: input image size is 0"
            context.success = False
            return

        cv2_mode = self.mode_map.get(mode)
        cv2_method = self.method_map.get(method)
        if cv2_mode is None or cv2_method is None:
            return

        contours, _ = cv2.findContours(context.mask_image, cv2_mode, cv2_method)
        context.contours = contours

        if not contours:
            context.success = False

        context.analysis_results.append(f"Found {len(contours)} contours")

        if context.debug_mode and draw_contours:
            # 在一个新图像上绘制轮廓，以免影响下一步的处理
            display_with_contours = context.display_image.copy()
            cv2.drawContours(display_with_contours, contours, -1, (0, 255, 0), 2)
            context.display_image = display_with_contours
