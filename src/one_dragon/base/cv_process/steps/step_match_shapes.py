# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvMatchShapesStep(CvStep):

    def __init__(self):
        super().__init__('形状匹配')

    def get_params(self) -> Dict[str, Any]:
        return {
            'template_name': {'type': 'enum_template', 'default': '', 'label': 'Template Contour Name', 'tooltip': 'Template contour used for shape comparison.'},
            'max_dissimilarity': {'type': 'float', 'default': 0.5, 'range': (0.0, 10.0), 'label': 'Max Dissimilarity', 'tooltip': 'Upper limit of shape dissimilarity. Smaller values mean more similar shapes. Only contours with dissimilarity below this value are kept.'},
            'draw_contours': {'type': 'bool', 'default': True, 'label': 'Draw Matched Contours', 'tooltip': 'Whether to draw the contours that matched the shape on the debug image.'},
        }

    def get_description(self) -> str:
        return "Match input contours against a stored template contour by shape. The smaller the result, the more similar the shapes."

    def _execute(self, context: CvPipelineContext, template_name: str = '', max_dissimilarity: float = 0.5, draw_contours: bool = True, **kwargs):
        if context.service is None:
            context.analysis_results.append(f"Error: CvService not initialized, cannot load template")
            return

        template_contour = context.service.load_template_contour(template_name)

        if template_contour is None:
            context.analysis_results.append(f"Error: cannot load template {template_name}")
            return

        if not context.contours:
            context.analysis_results.append("No contours to match")
            return

        filtered_contours = []
        for i, contour in enumerate(context.contours):
            dissimilarity = cv2.matchShapes(template_contour, contour, cv2.CONTOURS_MATCH_I1, 0.0)
            if dissimilarity <= max_dissimilarity:
                filtered_contours.append(contour)
                context.analysis_results.append(f"Contour {i} dissimilarity: {dissimilarity:.4f} (kept)")
            else:
                context.analysis_results.append(f"Contour {i} dissimilarity: {dissimilarity:.4f} (filtered)")

        context.contours = filtered_contours
        if not filtered_contours:
            context.success = False
        context.analysis_results.append(f"{len(filtered_contours)} contours left after shape matching")
        if context.debug_mode and draw_contours:
            # 重新绘制轮廓
            display_with_contours = context.display_image.copy()
            cv2.drawContours(display_with_contours, filtered_contours, -1, (0, 255, 0), 2)
            context.display_image = display_with_contours