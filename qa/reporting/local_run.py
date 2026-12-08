"""Run the existing camera scenarios against the isolated browser fixtures."""
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit


def main():
    root = Path(__file__).resolve().parents[2]
    app = subprocess.Popen(['node', 'qa/start-local.mjs'], cwd=root, text=True,
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        url = app.stdout.readline().strip()
        parsed = urlsplit(url)
        if parsed.scheme != 'http' or parsed.hostname != '127.0.0.1' or not parsed.port:
            raise RuntimeError('El proceso de QA no publicó una URL de loopback.')
        environment = dict(os.environ, QA_BASE_URL=url, QA_LOCAL_FIXTURES='1',
                           SENTRIX_ENV='staging', SENTRIX_STAGING_HOST='127.0.0.1',
                           SENTRIX_ENABLE_MUTATIONS='1',
                           SENTRIX_TEST_CAMERA_URL='https://media.example.test/qa-source')
        return subprocess.call([sys.executable, '-m', 'pytest', 'qa/tests', '-k',
                                'BB-CAM-01 or BB-CAM-02 or BB-CAM-03 or BB-CAM-12 or BB-CAM-13 or BB-CAM-14 or BB-USER-01 or BB-USR',
                                '--tb=short', *sys.argv[1:]], cwd=root, env=environment)
    finally:
        if app.poll() is None and app.stdin:
            try:
                app.stdin.write('stop\n')
                app.stdin.flush()
                app.wait(timeout=20)
            except (OSError, subprocess.TimeoutExpired):
                app.kill()
                app.wait()


if __name__ == '__main__':
    raise SystemExit(main())
