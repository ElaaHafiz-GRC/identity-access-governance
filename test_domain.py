import domain as d


def test_revoke():
    rows = [
        dict(id=i, kind=k, data=dict(zip(d.forms[k], vals)))
        for i, (k, *vals) in enumerate(d.seed, 1)
    ]
    a = d.analyze(rows)
    assert a["SoD conflicts"] == 1 and a["Orphaned accounts"] == 2
    rows[11]["data"]["Decision"] = "Revoke"
    rows[2]["data"]["Account"] = "Disabled"
    b = d.analyze(rows)
    assert (
        b["SoD conflicts"] == 0
        and b["Orphaned accounts"] == 1
        and b["Pending reviews"] == a["Pending reviews"] - 1
    )
