# -*- coding: utf-8 -*-
"""app.py 的访客权限与缓存行为测试（离线：全部数据源替换为假抓取器）。"""
import os
import sqlite3
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import requests
import streamlit as st
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import sources  # noqa: E402
import store  # noqa: E402

APP = str(ROOT / "app.py")
NETWORK_KEYS = {"proxy_enabled", "proxy_url", "sixty_base", "weibo_cookie", "insecure_ssl"}


@pytest.fixture()
def calls(tmp_path, monkeypatch):
    """每个源换成一律失败的假抓取器，并记录收到的 cfg。"""
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "test.db")
    for name in ("HTTPS_PROXY", "https_proxy", "HOTRADAR_LOCAL_SETTINGS",
                 "HOTRADAR_SIXTY_BASE", "HOTRADAR_WEIBO_COOKIE"):
        monkeypatch.delenv(name, raising=False)
    st.cache_resource.clear()
    log = []

    def failing(key):
        def fetch(cfg):
            log.append((key, cfg))
            raise RuntimeError("上游故障")
        return fetch

    for key, meta in sources.SOURCES.items():
        monkeypatch.setitem(meta, "fetch", failing(key))
    yield log
    st.cache_resource.clear()


def _open():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    return at


def _click(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception


def _widget_keys(at):
    return {w.key for w in [*at.checkbox, *at.text_input] if w.key}


def _seed_old_snapshots():
    ts = (datetime.now() - timedelta(hours=1)).isoformat(timespec="seconds")
    store._conn().close()
    conn = sqlite3.connect(store.DB_PATH)
    conn.executemany("INSERT INTO snapshots(ts, source, title, rank) VALUES(?,?,?,1)",
                     [(ts, k, f"{k} 旧词条") for k in sources.SOURCES])
    conn.commit()
    conn.close()


# ---------------------------------------------------------------- 访客权限

def test_network_settings_hidden_by_default(calls):
    at = _open()
    assert not _widget_keys(at) & NETWORK_KEYS
    assert not {"测试连接", "一键选代理"} & {b.label for b in at.button}


def test_public_mode_ignores_session_values_and_uses_deployer_env(calls, monkeypatch):
    monkeypatch.setenv("HOTRADAR_SIXTY_BASE", "https://mine.example")
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["sixty_base"] = "https://visitor.example"
    at.session_state["proxy_enabled"] = True
    at.session_state["proxy_url"] = "http://visitor.example:1"
    at.session_state["insecure_ssl"] = True
    at.run()
    assert not at.exception
    assert calls and all(cfg == {"proxy": None, "insecure": False, "weibo_cookie": None,
                                 "sixty_base": "https://mine.example"} for _, cfg in calls)


def test_local_settings_opt_in_shows_controls(calls, monkeypatch):
    monkeypatch.setenv("HOTRADAR_LOCAL_SETTINGS", "1")
    assert NETWORK_KEYS <= _widget_keys(_open())


def test_auto_pick_proxy_updates_session_only(calls, monkeypatch):
    monkeypatch.setenv("HOTRADAR_LOCAL_SETTINGS", "1")
    at = _open()

    def fake_get(self, url, **kw):
        if not self.proxies:
            raise requests.ConnectionError("直连不通")
        resp = requests.Response()
        resp.status_code, resp._content = 200, b'{"data": {}}'
        return resp

    monkeypatch.setattr(requests.Session, "get", fake_get)
    _click(at, "一键选代理")
    assert at.session_state["proxy_enabled"] is True
    assert at.session_state["proxy_url"] == "https://127.0.0.1:7890"
    assert any("已选择代理" in s.value for s in at.success)
    assert "HTTPS_PROXY" not in os.environ and "https_proxy" not in os.environ


# ---------------------------------------------------------------- 失败短缓存

@pytest.mark.parametrize("with_snapshot", [True, False])
def test_failed_sources_requested_once_within_ttl(calls, with_snapshot):
    if with_snapshot:
        _seed_old_snapshots()
    at = _open()
    for _ in range(4):
        at.run()
    _open()  # 浏览器刷新 = 新会话
    assert len(calls) == len(sources.SOURCES)


def test_failed_sources_retried_after_ttl(calls, monkeypatch):
    _seed_old_snapshots()
    at = _open()
    real_time = time.time
    monkeypatch.setattr(time, "time", lambda: real_time() + 121)
    at.run()
    assert len(calls) == 2 * len(sources.SOURCES)


def test_refresh_button_forces_refetch(calls):
    _seed_old_snapshots()
    _click(_open(), "刷新数据")
    assert len(calls) == 2 * len(sources.SOURCES)


def test_sample_data_never_reported_as_real_snapshot(calls):
    at = _open()
    at.checkbox(key="use_sample").check().run()
    _click(at, "刷新数据")
    _click(at, "刷新数据")  # 第二次失败时，缓存里已经是示例数据
    assert any("示例数据" in i.value for i in at.info)
    assert not any("缓存快照" in w.value for w in at.warning)
