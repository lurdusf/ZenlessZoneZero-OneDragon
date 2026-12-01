# coding: utf-8
from typing import Dict, Any
from one_dragon.base.cv_process.cv_step import CvStep, CvPipelineContext


class CvStepCropByArea(CvStep):

    def __init__(self):
        super().__init__('按区域裁剪')

    def get_params(self) -> Dict[str, Any]:
        return {
            'screen_name': {'type': 'enum_screen_name', 'default': '', 'label': 'Screen Name', 'tooltip': 'Select a defined screen.'},
            'area_name': {'type': 'enum_area_name', 'default': '', 'label': 'Area Name', 'tooltip': 'Select an area of this screen to crop.', 'parent': 'screen_name'}
        }

    def get_description(self) -> str:
        return "Find the area in the screen config by screen and area name, and crop to it."

    def _execute(self, context: CvPipelineContext, screen_name: str = '', area_name: str = '', **kwargs):
        if context.od_ctx is None or context.od_ctx.screen_loader is None:
            context.error_str = "Error: missing screen loader (ScreenLoader)"
            context.success = False
            return

        if not screen_name or not area_name:
            context.error_str = "Error: no screen name or area name selected"
            context.success = False
            return

        area = context.od_ctx.screen_loader.get_area(screen_name, area_name)
        if area is None:
            context.error_str = f"Error: area '{area_name}' not found in screen '{screen_name}'"
            context.success = False
            return

        self._crop_image_and_update_context(context, area.rect, f"Crop by area {screen_name}->{area_name}")