import json
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener, urlopen


def check(base):
    target = urlsplit(base)
    if not target.hostname or target.username or target.password or target.query or target.fragment:
        return {'status': 'blocked', 'stage': 'configuration'}
    if target.scheme != 'https' and not (target.scheme == 'http' and target.hostname in {'localhost', '127.0.0.1', '::1'}):
        return {'status': 'blocked', 'stage': 'configuration'}
    try:
        socket.getaddrinfo(target.hostname, target.port or (443 if target.scheme == 'https' else 80))
    except OSError as error:
        return {'status': 'blocked', 'stage': 'dns', 'error': type(error).__name__, 'code': error.errno}
    try:
        local = target.hostname in {'localhost', '127.0.0.1', '::1'}
        opener = build_opener(ProxyHandler({})).open if local else urlopen
        with opener(Request(base.rstrip('/') + '/sign-in', method='HEAD'), timeout=20 if local else 8) as response:
            return {'status': 'ready', 'stage': 'http', 'http_status': response.status}
    except HTTPError as error:
        return {'status': 'blocked', 'stage': 'http', 'http_status': error.code}
    except (URLError, OSError) as error:
        return {'status': 'blocked', 'stage': 'transport', 'error': type(error).__name__}


if __name__ == '__main__':
    import os
    result = check(os.getenv('SENTRIX_BASE_URL', 'https://www.sentrixsurveillance.tech'))
    print(json.dumps(result))
    raise SystemExit(0 if result['status'] == 'ready' else 2)
