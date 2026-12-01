# coding: utf-8
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepGrayscale(CvStep):

    def __init__(self):
        super().__init__('灰度化')

    def get_description(self) -> str:
        return "Convert a color image to grayscale, removing color information. Required before later steps such as thresholding."

    def _execute(self, context: CvPipelineContext, **kwargs):
        if len(context.display_image.shape) == 3:  # 检查是否为彩色图
            gray_image = cv2.cvtColor(context.display_image, cv2.COLOR_RGB2GRAY)
            # 更新主显示图像为灰度图，但保持3通道以便于后续绘制彩色调试信息
            context.display_image = cv2.cvtColor(gray_image, cv2.COLOR_GRAY2RGB)
            context.mask_image = gray_image  # 将单通道灰度图存入mask，供下一步使用
            context.analysis_results.append("Image converted to grayscale")
        else:
            context.analysis_results.append("Image is already grayscale, skipping grayscale conversion")