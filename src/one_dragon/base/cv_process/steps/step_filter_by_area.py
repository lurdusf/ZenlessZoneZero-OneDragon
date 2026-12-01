# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepFilterByArea(CvStep):

    def __init__(self):
        super().__init__('按面积过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'min_area': {'type': 'int', 'default': 0, 'range': (0, 100000), 'label': 'Min Area', 'tooltip': 'Minimum pixel area of a contour. Contours below this value are filtered out.'},
            'max_area': {'type': 'int', 'default': 10000, 'range': (0, 100000), 'label': 'Max Area', 'tooltip': 'Maximum pixel area of a contour. Contours above this value are filtered out.'},
            'draw_contours': {'type': 'bool', 'default': True, 'label': 'Draw Kept Contours', 'tooltip': 'Whether to draw the contours kept after area filtering on the debug image.'},
        }

    def get_description(self) -> str:
        return "Filter contours by area. Only contours with an area between `min_area` and `max_area` are kept."

    def _execute(self, context: CvPipelineContext, min_area: int = 0, max_area: int = 10000, draw_contours: bool = True, **kwargs):
        if not context.contours:
            context.analysis_results.append("No contours to filter")
            return

        filtered_contours = []
        for i, contour in enumerate(context.contours):
            area = cv2.contourArea(contour)
            if min_area <= area <= max_area:
                filtered_contours.append(contour)
                context.analysis_results.append(f"Contour {i} area: {area} (kept)")
            else:
                context.analysis_results.append(f"Contour {i} area: {area} (filtered)")
        
        context.contours = filtered_contours
        if not filtered_contours:
            context.success = False
        context.analysis_results.append(f"{len(filtered_contours)} contours left after area filtering")
        if context.debug_mode and draw_contours:
            # 重新绘制轮廓
            display_with_contours = context.display_image.copy()
            cv2.drawContours(display_with_contours, filtered_contours, -1, (0, 255, 0), 2)
            context.display_image = display_with_contours