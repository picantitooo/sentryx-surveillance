"""Encode only frames from the dedicated Selenium browser; never the desktop."""
import shutil
import subprocess
from pathlib import Path


class BrowserVideo:
    def __init__(self, directory, case_id):
        self.directory = Path(directory)
        self.case_id = case_id
        self.count = 0

    def frame(self, driver):
        self.directory.mkdir(parents=True, exist_ok=True)
        (self.directory / f'frame-{self.count:04}.png').write_bytes(driver.get_screenshot_as_png())
        self.count += 1

    def finish(self, output):
        if not self.count or not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
            return None
        destination = Path(output) / f'{self.case_id}.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', '1',
                        '-i', str(self.directory / 'frame-%04d.png'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                        '-pix_fmt', 'yuv420p', str(destination)], check=True, timeout=30, capture_output=True)
        subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=codec_name', str(destination)], check=True, timeout=10, capture_output=True)
        return destination
