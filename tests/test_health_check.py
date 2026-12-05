from types import SimpleNamespace

import server.health_check as hc
from server.health_check import HealthChecker


def test_snapshot_has_every_section():
    snap = HealthChecker().snapshot()
    assert {"host", "os", "cpu", "ram", "disk", "docker", "uptime", "server_uptime"} <= set(snap)
    assert 0 <= snap["ram"]["percent"] <= 100
    assert 0 <= snap["disk"]["percent"] <= 100
    assert snap["cpu"]["threads"] >= 1


def test_macos_is_recognised(monkeypatch):
    monkeypatch.setattr(hc.platform, "system", lambda: "Darwin")
    assert HealthChecker().os_name() == "macOS"


def test_docker_not_installed_is_reported_not_raised(monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr(hc.subprocess, "run", missing)
    assert HealthChecker().docker() == {
        "installed": False, "running": False, "client": None, "engine": None,
    }


def test_docker_installed_but_engine_down(monkeypatch):
    def fake(cmd, **kwargs):
        if cmd[1] == "--version":
            return SimpleNamespace(returncode=0, stdout="Docker version 27.3.1\n")
        return SimpleNamespace(returncode=1, stdout="")

    monkeypatch.setattr(hc.subprocess, "run", fake)
    info = HealthChecker().docker()
    assert info["installed"] is True
    assert info["running"] is False
    assert info["engine"] is None


def test_docker_engine_running(monkeypatch):
    def fake(cmd, **kwargs):
        out = "Docker version 27.3.1" if cmd[1] == "--version" else "27.3.1"
        return SimpleNamespace(returncode=0, stdout=out)

    monkeypatch.setattr(hc.subprocess, "run", fake)
    info = HealthChecker().docker()
    assert info["running"] is True
    assert info["engine"] == "27.3.1"


def test_docker_result_is_cached(monkeypatch):
    calls = []

    def fake(cmd, **kwargs):
        calls.append(cmd)
        return SimpleNamespace(returncode=0, stdout="x")

    monkeypatch.setattr(hc.subprocess, "run", fake)
    checker = HealthChecker()
    checker.docker()
    after_first = len(calls)
    checker.docker()
    assert len(calls) == after_first


def test_startup_report_mentions_the_connect_address():
    assert ":8765" in HealthChecker().startup_report(8765)


def test_lan_ip_returns_a_valid_ipv4_address():
    import ipaddress

    assert ipaddress.ip_address(hc.lan_ip()).version == 4


def test_lan_ip_falls_back_to_loopback_when_there_is_no_route(monkeypatch):
    class BrokenSocket:
        def connect(self, addr):
            raise OSError("Network is unreachable")

        def close(self):
            pass

    monkeypatch.setattr(hc.socket, "socket", lambda *a, **k: BrokenSocket())
    assert hc.lan_ip() == "127.0.0.1"