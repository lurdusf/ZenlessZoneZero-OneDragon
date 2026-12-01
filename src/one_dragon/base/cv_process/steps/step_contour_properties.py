# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvContourPropertiesStep(CvStep):

    def __init__(self):
        super().__init__('轮廓属性分析')

    def get_params(self) -> Dict[str, Any]:
        return {
            'show_bounding_box': {'type': 'bool', 'default': True, 'label': 'Show Bounding Box', 'tooltip': 'Whether to outline each contour with a blue rectangle on the image.'},
            'show_center': {'type': 'bool', 'default': True, 'label': 'Show Centroid', 'tooltip': "Whether to mark each contour's centroid with a red dot on the image."},
        }

    def get_description(self) -> str:
        return "Compute detailed geometric properties of each contour and output them to the analysis results. Also draws helper info on the image."

    def _execute(self, context: CvPipelineContext, show_bounding_box: bool = True, show_center: bool = True, **kwargs):
        if not context.debug_mode:
            return  # 非调试模式直接跳过

        if not context.contours:
            context.analysis_results.append("No contours to analyze")
            return

        display_with_props = context.display_image.copy()
        total_contours = len(context.contours)
        context.analysis_results.append(f"Analyzing properties of {total_contours} contours...")

        for i, contour in enumerate(context.contours):
            moments = cv2.moments(contour)
            if moments["m00"] == 0:
                continue  # 忽略面积为0的轮廓

            # 计算质心
            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])

            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = float(w) / h if h != 0 else 0

            result_str = (
                f"  [Contour {i}]: "
                f"Area={area:.2f}, "
                f"Perimeter={perimeter:.2f}, "
                f"Centroid=({cx}, {cy}), "
                f"Bounding box=({x},{y},{w},{h}), "
                f"Aspect ratio={aspect_ratio:.2f}"
            )
            context.analysis_results.append(result_str)

            # 绘制
            if show_bounding_box:
                cv2.rectangle(display_with_props, (x, y), (x + w, y + h), (255, 0, 0), 2)  # 蓝色矩形
            if show_center:
                cv2.circle(display_with_props, (cx, cy), 5, (0, 0, 255), -1)  # 红色中心点

        context.display_image = display_with_props
        context.analysis_results.append("Contour property analysis complete.")