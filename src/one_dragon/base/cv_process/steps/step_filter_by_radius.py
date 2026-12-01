# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepFilterByRadius(CvStep):

    def __init__(self):
        super().__init__('按半径过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'min_radius': {'type': 'int', 'default': 0, 'range': (0, 1000), 'label': 'Min Radius', 'tooltip': 'Minimum enclosing circle radius of a contour. Contours below this value are filtered out.'},
            'max_radius': {'type': 'int', 'default': 100, 'range': (0, 1000), 'label': 'Max Radius', 'tooltip': 'Minimum enclosing circle radius of a contour. Contours above this value are filtered out.'},
            'draw_circle': {'type': 'bool', 'default': True, 'label': 'Draw Enclosing Circle', 'tooltip': 'Whether to draw the minimum enclosing circle of kept contours on the debug image.'},
        }

    def get_description(self) -> str:
        return "Filter contours by their minimum enclosing circle radius. `draw_circle` decides whether to draw the circle. Only contours with a radius between `min_radius` and `max_radius` are kept."

    def _execute(self, context: CvPipelineContext, min_radius: int = 0, max_radius: int = 100, draw_circle: bool = True, **kwargs):
        if not context.contours:
            context.analysis_results.append("No contours to filter")
            return

        filtered_contours = []
        circles_to_draw = []
        for i, contour in enumerate(context.contours):
            (x, y), radius = cv2.minEnclosingCircle(contour)
            if min_radius <= radius <= max_radius:
                filtered_contours.append(contour)
                context.analysis_results.append(f"Contour {i} radius: {radius:.2f} (kept)")
                if context.debug_mode and draw_circle:
                    circles_to_draw.append(((int(x), int(y)), int(radius)))
            else:
                context.analysis_results.append(f"Contour {i} radius: {radius:.2f} (filtered)")

        context.contours = filtered_contours
        if not filtered_contours:
            context.success = False
        context.analysis_results.append(f"{len(filtered_contours)} contours left after radius filtering")

        if context.debug_mode:
            # 重新绘制保留的轮廓和圆
            display_with_drawings = context.display_image.copy()
            cv2.drawContours(display_with_drawings, filtered_contours, -1, (0, 255, 0), 2)
            for center, radius in circles_to_draw:
                cv2.circle(display_with_drawings, center, radius, (0, 0, 255), 2)
            context.display_image = display_with_drawings