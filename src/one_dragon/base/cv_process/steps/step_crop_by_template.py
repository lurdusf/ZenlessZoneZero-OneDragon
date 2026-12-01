# coding: utf-8
from typing import Dict, Any
import cv2
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext
from one_dragon.utils import cv2_utils


class CvStepCropByTemplate(CvStep):

    def __init__(self):
        super().__init__('按模板裁剪')

    def get_params(self) -> Dict[str, Any]:
        return {
            'template_name': {'type': 'enum_template', 'default': '', 'label': 'Template Name', 'tooltip': 'Template that defines the crop area and (optionally) the content to match.'},
            'enable_match': {'type': 'bool', 'default': False, 'label': 'Enable Template Matching', 'tooltip': 'Whether to run template matching on the cropped image again for verification.'},
            'match_threshold': {'type': 'float', 'default': 0.8, 'range': (0.0, 1.0), 'label': 'Match Threshold', 'tooltip': 'Confidence threshold used when template matching is enabled.'},
        }

    def get_description(self) -> str:
        return "Crop the image by the area defined in the template, with optional template matching."

    def _execute(self, context: CvPipelineContext, template_name: str = '', enable_match: bool = False, match_threshold: float = 0.8, **kwargs):
        if context.template_loader is None:
            context.analysis_results.append("Error: missing template loader (TemplateLoader)")
            return

        # 高效获取单个模板
        try:
            sub_dir, template_id = template_name.split('/')
            template_info = context.template_loader.get_template(sub_dir, template_id)
        except ValueError:
            context.analysis_results.append(f"Error: invalid template name format {template_name}")
            return

        if template_info is None:
            context.analysis_results.append(f"Error: template {template_name} not found")
            return

        rect = template_info.get_template_rect_by_point()
        if rect is None:
            context.analysis_results.append(f"Error: template {template_name} has no crop area defined")
            return

        self._crop_image_and_update_context(context, rect, f"Crop by template {template_name}")

        if context.is_success and enable_match:
            match_result = cv2_utils.match_template(
                source=context.display_image,  # 使用更新后的 display_image
                template=template_info.raw,
                mask=template_info.mask,
                threshold=match_threshold
            )
            context.match_result = match_result
            best_match = match_result.max
            if best_match is not None and best_match.confidence >= match_threshold:
                context.analysis_results.append(
                    f"Template matched, confidence: {best_match.confidence:.4f} at {best_match.left_top}"
                )
                # 在裁剪后的图上画出匹配位置
                cv2.rectangle(context.display_image, (best_match.x, best_match.y), (best_match.x + best_match.w, best_match.y + best_match.h), (0, 255, 255), 2)
            else:
                context.success = False
                if best_match is not None:
                    context.analysis_results.append(
                        f"Template match failed, best confidence: {best_match.confidence:.4f} (below threshold {match_threshold})"
                    )
                else:
                    context.analysis_results.append(
                        f"Template match failed, no matches found"
                    )