# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext
from one_dragon.utils import cv2_utils


class CvStepFilterByRGB(CvStep):

    def __init__(self):
        super().__init__('RGB 范围过滤')

    def get_params(self) -> Dict[str, Any]:
        return {
            'lower_rgb': {'type': 'tuple_int', 'default': (0, 0, 0), 'range': (0, 255), 'label': 'RGB Lower Bound', 'tooltip': 'Lower RGB bound of the filter color (R, G, B). Pixels with all channels below this value are filtered out.'},
            'upper_rgb': {'type': 'tuple_int', 'default': (255, 255, 255), 'range': (0, 255), 'label': 'RGB Upper Bound', 'tooltip': 'Upper RGB bound of the filter color (R, G, B). Pixels with all channels above this value are filtered out.'},
        }

    def get_description(self) -> str:
        return "Filter the image by RGB range to produce a binary mask. `lower_rgb` and `upper_rgb` are the lower and upper RGB bounds."

    def _execute(self, context: CvPipelineContext, lower_rgb: tuple = (0, 0, 0), upper_rgb: tuple = (255, 255, 255), **kwargs):
        mask = cv2_utils.filter_by_color(context.display_image, mode='rgb', lower_rgb=lower_rgb, upper_rgb=upper_rgb)
        context.mask_image = mask
        context.display_image = cv2.bitwise_and(context.display_image, context.display_image, mask=mask)