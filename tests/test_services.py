import os
import re
import urllib.request

import pytest

from jaraco import services


class TestHTTPStatus:
    def http_error(self, url):
        raise urllib.error.HTTPError(url, code=400, msg='Bad Request', hdrs={}, fp=None)

    def test_HTTPError(self, monkeypatch):
        monkeypatch.setattr(urllib.request, 'urlopen', self.http_error)
        monkeypatch.setattr('portend.occupied', lambda *a, **kw: None)
        status = services.HTTPStatus()
        status.port = 80
        with pytest.raises(services.ServiceNotRunningError) as trap:
            status.wait_for_http(timeout=0)
        msg = str(trap.value)
        assert "Received status 400 from " in msg
        assert re.search('<jaraco.services.HTTPStatus object .*>', msg)
        assert ' on localhost:80' in msg


def test_get_log(tmp_path):
    proc = services.Subprocess()
    proc.log_root = str(tmp_path)
    (tmp_path / 'Subprocess').write_text('old\n', encoding='utf-8')
    with proc.get_log() as log_file, proc.log_reader:
        log_file.write('new\n')
        log_file.flush()
        assert proc.log_reader.read() == 'new\n'


def test_disable_venv():
    env = dict(VIRTUAL_ENV='/venv', PATH=os.pathsep.join(['/venv/bin', '/usr/bin']))
    services.PythonService._disable_venv(None, env)
    assert env == dict(PATH='/usr/bin')


def test_deprecated_guard_removed():
    assert not hasattr(services, 'Guard')
    assert not hasattr(services.Subprocess, 'PortFree')
