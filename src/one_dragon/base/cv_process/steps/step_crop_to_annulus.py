# coding: utf-8
from typing import Dict, Any
import cv2
import numpy as np
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepCropToAnnulus(CvStep):

    def __init__(self):
        super().__init__('环形裁剪')

    def get_params(self) -> Dict[str, Any]:
        return {
            'center_x_offset': {'type': 'int', 'default': 0, 'label': 'Center X Offset', 'tooltip': 'Horizontal pixel offset from the image center'},
            'center_y_offset': {'type': 'int', 'default': 0, 'label': 'Center Y Offset', 'tooltip': 'Vertical pixel offset from the image center'},
            'outer_radius_reduction': {'type': 'int', 'default': 0, 'label': 'Outer Radius Reduction', 'tooltip': 'Subtract this many pixels from the auto-computed max inscribed circle radius'},
            'inner_radius': {'type': 'int', 'default': 20, 'label': 'Inner Radius (px)', 'tooltip': 'Radius of the annulus inner circle, in pixels'},
            'notch_x': {'type': 'int', 'default': 0, 'label': 'Notch Center X', 'tooltip': 'X coordinate of the notch circle center, relative to the image top-left'},
            'notch_y': {'type': 'int', 'default': 0, 'label': 'Notch Center Y', 'tooltip': 'Y coordinate of the notch circle center, relative to the image top-left'},
            'notch_radius': {'type': 'int', 'default': 0, 'label': 'Notch Radius', 'tooltip': 'Radius of the notch circle; 0 means no notch'},
        }

    def get_description(self) -> str:
        return "Crop a rectangular image into an annulus, optionally cut a notch, and auto-trim the black borders."

    def _execute(self, context: CvPipelineContext,
                 center_x_offset: int = 0, center_y_offset: int = 0,
                 outer_radius_reduction: int = 0, inner_radius: int = 20,
                 notch_x: int = 0, notch_y: int = 0, notch_radius: int = 0,
                 **kwargs):
        h, w = context.display_image.shape[:2]
        if h == 0 or w == 0:
            context.error_str = "Error: image size is empty, cannot do annulus crop"
            context.success = False
            return

        center = ((w // 2) + center_x_offset, (h // 2) + center_y_offset)
        outer_radius = max(0, (min(h, w) // 2) - outer_radius_reduction)
        inner_radius = max(0, inner_radius)  # 确保内圆半径不为负
        notch_radius = max(0, notch_radius)

        # 确保内圆半径不大于外圆半径
        if inner_radius > outer_radius:
            inner_radius = outer_radius

        # 1. 创建遮罩
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.circle(mask, center, outer_radius, 255, -1)
        cv2.circle(mask, center, inner_radius, 0, -1)

        # 2. 创建缺口
        if notch_radius > 0:
            cv2.circle(mask, (notch_x, notch_y), notch_radius, 0, -1)
        
        # 3. 应用遮罩
        masked_image = cv2.bitwise_and(context.display_image, context.display_image, mask=mask)

        # 4. 计算边界框并裁剪，移除黑边
        x1 = max(0, center[0] - outer_radius)
        y1 = max(0, center[1] - outer_radius)
        x2 = min(w, center[0] + outer_radius)
        y2 = min(h, center[1] + outer_radius)

        context.display_image = masked_image[y1:y2, x1:x2]
        context.mask_image = mask[y1:y2, x1:x2]

        context.analysis_results.append(f"Annulus crop done, center: {center} outer radius: {outer_radius}, inner radius: {inner_radius}")
        if notch_radius > 0:
            context.analysis_results.append(f"Notch created, center:({notch_x},{notch_y}) radius:{notch_radius}")
        context.analysis_results.append(f"Area cropped, size: {context.display_image.shape[1]}x{context.display_image.shape[0]}")