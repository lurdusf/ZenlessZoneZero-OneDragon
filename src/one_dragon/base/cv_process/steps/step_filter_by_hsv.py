# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext
from one_dragon.utils import cv2_utils


class CvStepFilterByHSV(CvStep):

    def __init__(self):
        super().__init__('HSV 范围过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'hsv_color': {'type': 'tuple_int', 'default': (0, 0, 0), 'range': [(0, 179), (0, 255), (0, 255)], 'label': 'Target Color (HSV)', 'tooltip': 'Center color to match (H, S, V). H ranges 0-179, S and V range 0-255.'},
            'hsv_diff': {'type': 'tuple_int', 'default': (10, 255, 255), 'range': [(0, 90), (0, 255), (0, 255)], 'label': 'Tolerance (HSV)', 'tooltip': 'Tolerance for the three HSV channels. The final range is [center color - tolerance, center color + tolerance].'},
        }

    def get_description(self) -> str:
        return "Filter the image by HSV color. `hsv_color` sets the center color to match, and `hsv_diff` sets the tolerance for the H, S and V channels."

    def _execute(self, context: CvPipelineContext, hsv_color: tuple = (0, 0, 0), hsv_diff: tuple = (10, 255, 255), **kwargs):
        mask = cv2_utils.filter_by_color(context.display_image, mode='hsv', hsv_color=hsv_color, hsv_diff=hsv_diff)
        context.mask_image = mask
        context.display_image = cv2.bitwise_and(context.display_image, context.display_image, mask=mask)