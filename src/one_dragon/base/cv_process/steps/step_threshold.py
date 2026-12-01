# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepThreshold(CvStep):

    def __init__(self):
        self.method_map = {
            'BINARY': cv2.THRESH_BINARY,
            'OTSU': cv2.THRESH_OTSU,
            'ADAPTIVE_GAUSSIAN': cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            'ADAPTIVE_MEAN': cv2.ADAPTIVE_THRESH_MEAN_C,
        }
        super().__init__('二值化')

    def get_params(self) -> Dict[str, Any]:
        return {
            'method': {'type': 'enum', 'default': 'OTSU', 'options': list(self.method_map.keys()), 'label': 'Threshold Algorithm', 'tooltip': 'Algorithm for converting grayscale to black and white. OTSU and adaptive methods find the threshold automatically.'},
            'threshold_value': {'type': 'int', 'default': 127, 'range': (0, 255), 'label': 'Fixed Threshold', 'tooltip': 'Applies when the algorithm is BINARY. Pixels above this value become white, below become black.'},
            'adaptive_block_size': {'type': 'int', 'default': 11, 'range': (3, 99), 'label': 'Adaptive - Block Size', 'tooltip': 'Neighborhood size for adaptive thresholding, must be odd.'},
            'adaptive_c': {'type': 'int', 'default': 2, 'range': (-50, 50), 'label': 'Adaptive - Constant C', 'tooltip': 'Constant subtracted from the mean or weighted mean, used to fine-tune the adaptive threshold.'},
        }

    def get_description(self) -> str:
        return "Convert a grayscale image to a black-and-white binary image, required for contour analysis. Supports several algorithms for different lighting conditions."

    def _execute(self, context: CvPipelineContext, method: str = 'OTSU', threshold_value: int = 127, adaptive_block_size: int = 11, adaptive_c: int = 2, **kwargs):
        # 确保在灰度图上操作
        if context.mask_image is None or len(context.mask_image.shape) != 2:
            context.analysis_results.append("Error: run the grayscale step first")
            return

        gray_image = context.mask_image

        if adaptive_block_size % 2 == 0:
            adaptive_block_size += 1 # 必须为奇数
            context.analysis_results.append(f"Warning: adaptive block size adjusted to odd number {adaptive_block_size}")

        thresh_image = None
        if method in ['ADAPTIVE_GAUSSIAN', 'ADAPTIVE_MEAN']:
            cv2_method = self.method_map.get(method)
            thresh_image = cv2.adaptiveThreshold(gray_image, 255, cv2_method,
                                                 cv2.THRESH_BINARY, adaptive_block_size, adaptive_c)
            context.analysis_results.append(f"Adaptive threshold applied (method: {method})")
        elif method == 'OTSU':
            _, thresh_image = cv2.threshold(gray_image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            context.analysis_results.append("OTSU threshold applied")
        else: # BINARY
            _, thresh_image = cv2.threshold(gray_image, threshold_value, 255, cv2.THRESH_BINARY)
            context.analysis_results.append(f"Global threshold applied (threshold: {threshold_value})")

        context.mask_image = thresh_image
        context.display_image = cv2.cvtColor(thresh_image, cv2.COLOR_GRAY2RGB)