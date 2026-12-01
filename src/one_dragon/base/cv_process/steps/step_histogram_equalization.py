# coding: utf-8
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepHistogramEqualization(CvStep):

    def __init__(self):
        super().__init__('直方图均衡化')

    def get_description(self) -> str:
        return "Apply histogram equalization to a grayscale image to boost global contrast. Works well on images that are too dark, too bright or low in contrast."

    def _execute(self, context: CvPipelineContext, **kwargs):
        # 确保在灰度图上操作
        if context.mask_image is not None and len(context.mask_image.shape) == 2:
            equalized_image = cv2.equalizeHist(context.mask_image)
            context.display_image = cv2.cvtColor(equalized_image, cv2.COLOR_GRAY2RGB)
            context.mask_image = equalized_image
            context.analysis_results.append("Histogram equalization applied")
        else:
            context.analysis_results.append("Error: run the grayscale step first")