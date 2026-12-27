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


def analyze(rows):
    def index(k):
        return {x["id"]: x for x in rows if x["kind"] == k}

    people, roles, campaigns, grants = map(index, forms)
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
