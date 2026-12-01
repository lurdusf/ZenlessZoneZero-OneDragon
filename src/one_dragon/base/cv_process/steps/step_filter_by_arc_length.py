# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepFilterByArcLength(CvStep):

    def __init__(self):
        super().__init__('按周长过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'closed': {'type': 'bool', 'default': True, 'label': 'Closed Contour', 'tooltip': 'Whether to treat contours as closed curves when computing the perimeter.'},
            'min_length': {'type': 'int', 'default': 0, 'range': (0, 10000), 'label': 'Min Perimeter', 'tooltip': 'Minimum contour perimeter. Contours below this value are filtered out.'},
            'max_length': {'type': 'int', 'default': 1000, 'range': (0, 10000), 'label': 'Max Perimeter', 'tooltip': 'Maximum contour perimeter. Contours above this value are filtered out.'},
            'draw_contours': {'type': 'bool', 'default': True, 'label': 'Draw Kept Contours', 'tooltip': 'Whether to draw the contours kept after perimeter filtering on the debug image.'},
        }

    def get_description(self) -> str:
        return "Filter contours by perimeter. `closed` specifies whether contours are closed. Only contours with a perimeter between `min_length` and `max_length` are kept."

    def _execute(self, context: CvPipelineContext, closed: bool = True, min_length: int = 0, max_length: int = 1000, draw_contours: bool = True, **kwargs):
        if not context.contours:
            context.analysis_results.append("No contours to filter")
            return
        
        filtered_contours = []
        for i, contour in enumerate(context.contours):
            length = cv2.arcLength(contour, closed)
            if min_length <= length <= max_length:
                filtered_contours.append(contour)
                context.analysis_results.append(f"Contour {i} perimeter: {length:.2f} (kept)")
            else:
                context.analysis_results.append(f"Contour {i} perimeter: {length:.2f} (filtered)")

        context.contours = filtered_contours
        if not filtered_contours:
            context.success = False
        context.analysis_results.append(f"{len(filtered_contours)} contours left after perimeter filtering")
        if context.debug_mode and draw_contours:
            # 重新绘制轮廓
            display_with_contours = context.display_image.copy()
            cv2.drawContours(display_with_contours, filtered_contours, -1, (0, 255, 0), 2)
            context.display_image = display_with_contours