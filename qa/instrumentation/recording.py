"""Grabación opcional y protegida para una estación de QA dedicada."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import allure


class FfmpegRecorder:
    """No captura nada salvo autorización explícita para evitar filmar un escritorio compartido."""

    def __init__(self, target: Path, case_id: str) -> None:
        self.target = target / f'{case_id}.mp4'
        self.case_id = case_id
        self.process: subprocess.Popen | None = None

    @property
    def enabled(self) -> bool:
        return os.getenv('SENTRIX_RECORD_VIDEO') == '1' and os.getenv('SENTRIX_ALLOW_DESKTOP_CAPTURE') == '1'

    def start(self) -> None:
        if not self.enabled:
            return
        executable = shutil.which('ffmpeg')
        if not executable:
            raise RuntimeError('SENTRIX_RECORD_VIDEO=1 requiere FFmpeg disponible en PATH.')
        self.target.parent.mkdir(parents=True, exist_ok=True)
        # Requiere una VM/estación dedicada: gdigrab captura el escritorio de la sesión actual.
        self.process = subprocess.Popen([executable, '-y', '-f', 'gdigrab', '-framerate', '12', '-i', 'desktop', '-pix_fmt', 'yuv420p', str(self.target)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop_and_attach(self) -> Path | None:
        if self.process is None:
            return None
        self.process.terminate()
        self.process.wait(timeout=15)
        if self.target.exists() and self.target.stat().st_size > 0:
            allure.attach.file(str(self.target), name=f'{self.case_id} — grabación', attachment_type='video/mp4')
            return self.target
        return None
