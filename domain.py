title = "Identity & access governance"
accent = "#175986"
base = {"Name": "text", "Owner": "text"}
forms = {
    "Identities": {
        **base,
        "Employment": ["Active", "Terminated", "Unlinked"],
        "Account": ["Enabled", "Disabled"],
    },
    "Roles": {
        **base,
        "Permission": [
            "Create payment",
            "Approve payment",
            "Administer",
            "View reports",
        ],
        "Privileged": ["Yes", "No"],
    },
    "Campaigns": {**base, "Due": "date"},
    "Grants": {
        **base,
        "Identity ID": (1, 999999),
        "Role ID": (1, 999999),
        "Campaign ID": (1, 999999),
        "Decision": ["Pending", "Certify", "Revoke"],
        "Rationale": "memo",
    },
}
seed = [
    ("Identities", n, o, e, "Enabled")
    for n, o, e in [
        ("Avery Moss", "Finance", "Active"),
        ("Kai Stone", "Platform", "Active"),
        ("legacy-import", "IT", "Unlinked"),
        ("Rae Elm", "Operations", "Terminated"),
        ("Lina West", "Accounting", "Active"),
    ]
]
seed += [
    ("Roles", n, "IAM", p, v)
    for n, p, v in [
        ("Maker", "Create payment", "No"),
        ("Checker", "Approve payment", "No"),
        ("Platform admin", "Administer", "Yes"),
        ("Reader", "View reports", "No"),
    ]
]
seed += [("Campaigns", "Quarterly access review", "Security", "2027-03-31")]
seed += [
    ("Grants", n, "Access reviewer", str(i), str(r), "10", s, "Quarterly scope")
    for n, i, r, s in [
        ("Maker grant", 1, 6, "Certify"),
        ("Checker grant", 1, 7, "Pending"),
        ("Admin grant", 2, 8, "Pending"),
        ("Import service", 3, 9, "Pending"),
        ("Old account", 4, 8, "Pending"),
        ("Reporting", 5, 9, "Certify"),
    ]
]


def baseline(rows):
    def index(k):
        return {x["id"]: x for x in rows if x["kind"] == k}

    people, roles, campaigns, grants = map(index, list(forms)[:4])
    active = {i: [] for i in people}
    seen = set()
    for g in grants.values():
        a = g["data"]
        i, r, c = [int(a[k + " ID"]) for k in ("Identity", "Role", "Campaign")]
        if i not in people or r not in roles or c not in campaigns:
            raise ValueError("Check identity, role and campaign IDs")
        priv = (
            roles[r]["data"]["Privileged"] == "Yes"
            or roles[r]["data"]["Permission"] == "Administer"
        )
        if a["Decision"] != "Revoke":
            if (i, r) in seen:
                raise ValueError("Duplicate active grant")
            seen.add((i, r))
            active[i].append((roles[r]["data"]["Permission"], priv))
        g.update(
            label=a["Decision"],
            score=(100 if priv else 50) if a["Decision"] == "Pending" else 0,
            note=people[i]["data"]["Name"]
            + " / "
            + roles[r]["data"]["Name"]
            + (" · Privileged" if priv else "")
            + f" · Campaign #{c}",
        )
    for i, x in roles.items():
        a = x["data"]
        priv = a["Privileged"] == "Yes" or a["Permission"] == "Administer"
        x.update(
            label="Privileged" if priv else "Standard",
            score=80 if priv else 10,
            note=a["Permission"]
            + " · "
            + str(sum(r == i for _, r in seen))
            + " grants",
        )
    for i, x in campaigns.items():
        scoped = [g for g in grants.values() if int(g["data"]["Campaign ID"]) == i]
        n = sum(g["label"] == "Pending" for g in scoped)
        x.update(
            label="Empty" if not scoped else "Open" if n else "Complete",
            score=n,
            note=f"{len(scoped) - n}/{len(scoped)} decided · " + x["data"]["Due"],
        )
    orphans = conflicts = privileged = 0
    for i, x in people.items():
        a = x["data"]
        enabled = a["Account"] == "Enabled"
        orphan = enabled and a["Employment"] != "Active"
        conflict = enabled and {"Create payment", "Approve payment"} <= {
            p for p, _ in active[i]
        }
        priv = enabled and any(v for _, v in active[i])
        orphans += orphan
        conflicts += conflict
        privileged += priv
        flags = [
            k
            for k, v in [
                ("Orphaned", orphan),
                ("SoD conflict", conflict),
                ("Privileged", priv),
            ]
            if v
        ]
        x.update(
            label=flags[0] if flags else a["Account"],
            score=100 if orphan else 90 if conflict else 70 if priv else 0,
            note=" · ".join([a["Employment"], *flags, str(len(active[i])) + " grants"]),
        )
    return {
        "Orphaned accounts": orphans,
        "SoD conflicts": conflicts,
        "Privileged accounts": privileged,
        "Pending reviews": sum(g["label"] == "Pending" for g in grants.values()),
    }


def dashboard(title, caption, scope, group, flag, chart, series, guidance):
    buckets = {}
    for x in scope:
        k = group(x)
        item = buckets.setdefault(k, dict(name=k, ids=[], total=0))
        item["total"] += 1
        if flag(x):
            item["ids"].append(x["id"])
    return dict(
        title=title,
        caption=caption,
        buckets=sorted(buckets.values(), key=lambda b: -len(b["ids"])),
        chart=chart,
        series=series,
        guidance=guidance,
    )


forms["Lifecycle"] = {
    **base,
    "Identity ID": (1, 999999),
    "Change": ["Joiner", "Mover", "Leaver"],
    "Target role (0 for exit)": (0, 999999),
    "Previous role (0 if none)": (0, 999999),
    "Due": "date",
    "Stage": ["Requested", "Approved", "Completed"],
    "Review evidence": "memo",
}
teams = ["Finance", "Operations", "Platform", "Logistics", "Sales", "People"]
seed.append(("Campaigns", "Privileged recertification", "Platform lead", "2027-02-15"))
for j in range(245):
    i = len(seed) + 1
    role = [6, 7, 8, 9, 9, 9, 9][j % 7]
    code = f"NS-{j + 1001}"
    exiting = j % 19 == 0
    seed.append(
        (
            "Identities",
            code,
            teams[j % 6],
            "Terminated" if exiting else "Active",
            "Disabled" if exiting or j % 23 == 0 else "Enabled",
        )
    )
    seed.append(
        (
            "Grants",
            code + " / role " + str(role),
            "Entitlements",
            str(i),
            str(role),
            "17" if role == 8 else "10",
            "Revoke" if exiting else "Pending" if j % 3 else "Certify",
            "Recertify current business need",
        )
    )
    if j % 23 == 0 and not exiting:
        seed.append(
            (
                "Lifecycle",
                "Onboard " + code,
                "People",
                str(i),
                "Joiner",
                str(role),
                "0",
                "2027-03-14",
                "Approved",
                "Confirm certification before activation",
            )
        )
seed.extend(
    [
        (
            "Lifecycle",
            "Departing operator",
            "People",
            "4",
            "Leaver",
            "0",
            "0",
            "2027-01-15",
            "Approved",
            "Revoke all grants and disable account",
        ),
        (
            "Lifecycle",
            "Accounting transfer",
            "Finance",
            "5",
            "Mover",
            "6",
            "9",
            "2027-02-10",
            "Requested",
            "Replace reporting access with maker role",
        ),
    ]
)


def analyze(rows):
    summary = baseline(rows)
    people = {x["id"]: x for x in rows if x["kind"] == "Identities"}
    roles = {x["id"] for x in rows if x["kind"] == "Roles"}
    grants = {
        (int(x["data"]["Identity ID"]), int(x["data"]["Role ID"])): x["data"][
            "Decision"
        ]
        for x in rows
        if x["kind"] == "Grants" and x["data"]["Decision"] != "Revoke"
    }
    for x in rows:
        if x["kind"] != "Lifecycle":
            continue
        a = x["data"]
        i, r, old = [
            int(a[k])
            for k in [
                "Identity ID",
                "Target role (0 for exit)",
                "Previous role (0 if none)",
            ]
        ]
        if i not in people:
            raise ValueError("Unknown identity")
        person = people[i]["data"]
        if a["Change"] == "Leaver":
            if r or old:
                raise ValueError(
                    "Exit applies to every role. Use 0 for both role fields."
                )
            ok = (
                person["Account"] == "Disabled"
                and person["Employment"] == "Terminated"
                and not any(p == i for p, _ in grants)
            )
        else:
            if (
                r not in roles
                or (a["Change"] == "Mover" and (old not in roles or r == old))
                or (a["Change"] == "Joiner" and old)
            ):
                raise ValueError("Check requested and previous roles")
            ok = (
                person["Account"] == "Enabled"
                and person["Employment"] == "Active"
                and grants.get((i, r)) == "Certify"
                and (i, old) not in grants
            )
        if a["Stage"] == "Completed" and not ok:
            raise ValueError(
                "Reconcile account and grants before completion. Reopen obsolete tickets if access changes."
            )
        x.update(
            label=a["Stage"],
            score=0 if a["Stage"] == "Completed" else 40 if ok else 95,
            note=a["Change"]
            + " · "
            + person["Name"]
            + " · "
            + ("Aligned" if ok else "Action needed")
            + " · "
            + a["Due"],
        )
    return summary


def insight(rows):
    ps = [x for x in rows if x["kind"] == "Identities"]
    gs = [x for x in rows if x["kind"] == "Grants"]
    return dashboard(
        "Access exposure by team",
        "Flagged accounts / team inventory",
        ps,
        lambda x: x["data"]["Owner"],
        lambda x: x["score"] > 0,
        "Grant decisions",
        [(s, sum(g["label"] == s for g in gs)) for s in forms["Grants"]["Decision"]],
        "Investigate enabled leavers first. Review both sides of payment conflicts before certifying privileges.",
    )
