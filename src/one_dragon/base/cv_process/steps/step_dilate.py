# coding: utf-8
from typing import Dict, Any
import cv2
import numpy as np
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvDilateStep(CvStep):

    def __init__(self):
        super().__init__('膨胀')

    def get_params(self) -> Dict[str, Any]:
        return {
            'kernel_size': {'type': 'int', 'default': 3, 'range': (1, 21), 'label': 'Dilation Kernel Size', 'tooltip': 'Kernel size for dilation, odd number. Larger values give stronger dilation (connecting areas).'},
            'iterations': {'type': 'int', 'default': 1, 'range': (1, 10), 'label': 'Iterations', 'tooltip': 'Number of times dilation is applied.'},
        }

    def get_description(self) -> str:
        return "Dilation can connect broken areas. `kernel_size` is the dilation kernel size; larger means stronger dilation. `iterations` is the number of iterations."

    def _execute(self, context: CvPipelineContext, kernel_size: int = 3, iterations: int = 1, **kwargs):
        if context.mask_image is None:
            return
        kernel = np.ones((kernel_size, kernel_size), np.uint8)
        dilated_mask = cv2.dilate(context.mask_image, kernel, iterations=iterations)
        context.mask_image = dilated_mask
        context.display_image = cv2.bitwise_and(context.display_image, context.display_image, mask=dilated_mask)