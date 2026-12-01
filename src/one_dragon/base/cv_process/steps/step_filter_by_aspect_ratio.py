# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepFilterByAspectRatio(CvStep):

    def __init__(self):
        super().__init__('按长宽比过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'min_ratio': {'type': 'float', 'default': 0.0, 'range': (0.0, 100.0), 'label': 'Min Aspect Ratio', 'tooltip': 'Minimum aspect ratio (width/height) of the bounding rectangle. Contours below this value are filtered out.'},
            'max_ratio': {'type': 'float', 'default': 10.0, 'range': (0.0, 100.0), 'label': 'Max Aspect Ratio', 'tooltip': 'Maximum aspect ratio (width/height) of the bounding rectangle. Contours above this value are filtered out.'},
            'draw_contours': {'type': 'bool', 'default': True, 'label': 'Draw Kept Contours', 'tooltip': 'Whether to draw the contours kept after aspect ratio filtering on the debug image.'},
        }

    def get_description(self) -> str:
        return "Filter contours by aspect ratio, computed as `bounding box width / height`."

    def _execute(self, context: CvPipelineContext, min_ratio: float = 0.0, max_ratio: float = 10.0, draw_contours: bool = True, **kwargs):
        if not context.contours:
            context.analysis_results.append("No contours to filter")
            return

        filtered_contours = []
        for i, contour in enumerate(context.contours):
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = w / h if h > 0 else 0
            if min_ratio <= aspect_ratio <= max_ratio:
                filtered_contours.append(contour)
                context.analysis_results.append(f"Contour {i} aspect ratio: {aspect_ratio:.2f} (kept)")
            else:
                context.analysis_results.append(f"Contour {i} aspect ratio: {aspect_ratio:.2f} (filtered)")

        context.contours = filtered_contours
        if not filtered_contours:
            context.success = False
        context.analysis_results.append(f"{len(filtered_contours)} contours left after aspect ratio filtering")
        if context.debug_mode and draw_contours:
            # 重新绘制轮廓
            display_with_contours = context.display_image.copy()
            cv2.drawContours(display_with_contours, filtered_contours, -1, (0, 255, 0), 2)
            context.display_image = display_with_contours