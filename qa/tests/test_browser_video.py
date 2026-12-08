import base64
import shutil
import subprocess

import pytest

from qa.instrumentation.browser_video import BrowserVideo
from qa.conftest import RUN_DIR


def test_browser_frame_encoder_produces_decodable_mp4(tmp_path):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('FFmpeg y FFprobe son necesarios.')
    # Imagen sintética. Verifica el codificador, no un flujo funcional.
    png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aB9sAAAAASUVORK5CYII=')

    class SyntheticBrowser:
        def get_screenshot_as_png(self):
            return png

    recorder = BrowserVideo(tmp_path / 'frames', 'QA-ENCODER')
    recorder.frame(SyntheticBrowser())
    recorder.frame(SyntheticBrowser())
    mp4 = recorder.finish(RUN_DIR)
    assert mp4.name == 'QA-ENCODER.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4), '-f', 'null', '-'], check=True, timeout=10)
