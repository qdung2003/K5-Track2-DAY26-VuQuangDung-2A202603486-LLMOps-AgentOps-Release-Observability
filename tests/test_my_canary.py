from lab.canary import StickyRouter


def test_assign_sticky_when_percent_changes():
    r = StickyRouter(salt="test")
    r.set_percent(5)
    sid = "sess-open-1"
    first = r.assign(sid)
    r.set_percent(50)
    assert r.assign(sid) == first


def test_assign_does_not_reroll_each_turn():
    r = StickyRouter(salt="test")
    r.set_percent(25)
    sid = "sess-multi-turn"
    seen = {r.assign(sid) for _ in range(8)}
    assert seen == {r.assign(sid)}
    assert len(seen) == 1


def test_abort_drains_canary_and_new_sessions_stable():
    r = StickyRouter(salt="test")
    r.set_percent(100)
    r.assign("open-a")
    r.assign("open-b")
    draining = r.abort()
    assert draining == ["open-a", "open-b"]
    assert r.assign("open-a") == "canary"
    assert r.assign("new-after-abort") == "stable"
