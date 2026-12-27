import { useState } from "react";
import {
  Shell,
  useLab,
  Stats,
  Input,
  Choose,
  Facts,
  Queue,
  Props,
  Bar,
  Badge,
} from "./lab";
import ad from "./AD.json";
import entra from "./Entra.json";
const fixtures = [...ad, ...entra];
const additional = [
  ["Payroll editor", "Edit salaries", "People"],
  ["Payroll release", "Release salaries", "Finance"],
  ["Buyer", "Raise order", "Logistics"],
  ["Receiver", "Confirm receipt", "Operations"],
  ["Key custodian", "Manage keys", "Platform"],
  ["Recruiter", "Read applications", "People"],
];
const pairs = [
  ["Create payment", "Approve payment"],
  ["Edit salaries", "Release salaries"],
  ["Raise order", "Confirm receipt"],
];
const flags = [
  "Leaver",
  "Orphan",
  "Conflict",
  "Excessive",
  "Dormant",
  "Privileged",
];
export default function Access(p: Props) {
  const lab = useLab(1),
    [filter, F] = useState("Everyone"),
    [view, V] = useState("Exposure"),
    [why, W] = useState(""),
    [target, T] = useState("Reader");
  const roles = [
    ...p.rows
      .filter((x) => x.kind === "Roles")
      .map((x) => ({
        id: x.id,
        name: x.data.Name,
        perm: x.data.Permission,
        priv: x.data.Privileged === "Yes" || x.data.Permission === "Administer",
        team:
          x.data.Permission === "Administer"
            ? "Platform"
            : x.data.Permission.includes("payment")
              ? "Finance"
              : "",
      })),
    ...additional.map(([name, perm, team], i) => ({
      id: -i - 1,
      name,
      perm,
      team,
      priv: i === 4,
    })),
  ];
  const people = p.rows.filter((x) => x.kind === "Identities");
  const grants = p.rows.filter(
    (x) => x.kind === "Grants" && x.data.Decision !== "Revoke",
  );
  function derive(sim: boolean) {
    return people.map(({ id, data }) => {
      const patch = sim ? lab.get(id) : {},
        dir = fixtures.find((f) => f.id === id);
      let ids = grants
        .filter((x) => +x.data["Identity ID"] === id)
        .map((g) => +g.data["Role ID"]);
      if (dir && id > 5 && data.Account === "Enabled") {
        if (id % 13 === 0) ids.push(-1, -2);
        else if (id % 17 === 0) ids.push(-3, -4);
        else if (id % 3 === 0) ids.push(-1 - (id % 5));
      }
      if (patch.roles !== undefined) ids = JSON.parse(patch.roles);
      const active = roles.filter((r) => ids.includes(r.id)),
        enabled = (patch.account || data.Account) === "Enabled",
        hr = patch.hr || data.Employment,
        team = patch.team || data.Owner;
      const conflicts = pairs
        .filter((pair) => pair.every((x) => active.some((r) => r.perm === x)))
        .map((pair) => pair.join(" × "));
      const tests = [
        hr === "Terminated",
        hr === "Unlinked",
        !!conflicts.length,
        active.some((r) => r.team && r.team !== team),
        (dir?.idle || 0) >= 90,
        active.some((r) => r.priv),
      ];
      const tags = flags.filter((_, i) => enabled && tests[i]);
      return {
        id,
        name: data.Name,
        dir,
        active,
        ids,
        hr,
        team,
        enabled,
        tags,
        conflicts,
        status: patch.decision || (!enabled ? "Disabled" : "Pending"),
        meta: team + " · " + (tags.join(", ") || "No active flags"),
        rank: tags.length ? 100 - flags.indexOf(tags[0]) * 10 + tags.length : 0,
      };
    });
  }
  const peopleNow = derive(true),
    base = derive(false),
    x = peopleNow.find((a) => a.id === lab.id) || peopleNow[0],
    before = base.find((a) => a.id === x.id)!;
  const count = (a: typeof base) => a.filter((v) => v.tags.length).length;
  const needs = x.tags.some((t) => t !== "Privileged");
  const matches = (a: typeof x, key: string) =>
    key === "Everyone" ||
    a.tags.includes(key) ||
    a.active.some((r) => key === "Role " + r.name) ||
    a.conflicts.includes(key) ||
    a.dir?.source === key;
  const record = {
    Identity: x.name,
    Directory: x.dir?.source || "Local",
    Login: x.dir?.login || "Local record",
    Manager: x.team + " lead",
    Employment: x.hr,
    Account: x.enabled ? "Enabled" : "Disabled",
    "Days idle": String(x.dir?.idle ?? "Unknown"),
    Permissions: x.active.map((r) => r.perm).join(", ") || "None",
    "Flags before": before.tags.join(", ") || "None",
    "Flags now": x.tags.join(", ") || "None",
    Outcome: x.status,
    Reason: lab.get(x.id).why || "No session review",
    "Flagged accounts": count(base) + " → " + count(peopleNow),
  };
  function act(action: string, ids: number[], extra = {}) {
    if (why.trim().length < 6)
      return lab.fail("Document a business reason of at least six characters.");
    lab.update(
      x.id,
      { roles: JSON.stringify(ids), decision: action, why, ...extra },
      x.name + " / " + action + " / " + why,
    );
    W("");
  }
  const role = roles.find((r) => r.name === target) || roles[0];
  return (
    <Shell
      {...p}
      area="directory"
      title="Access certification"
      guide="Review Avery Moss. Try certification, then revoke Checker and document why. Certify the remaining permission. Use the matrix to find other incompatible roles. Test a leaver and inspect exposure."
      lab={lab}
      record={record}
      report="Manager certification report"
    >
      <Stats
        items={[
          ["Identities", peopleNow.length, "AD + Entra fixtures and local"],
          ["Flagged", count(peopleNow), "Baseline " + count(base)],
          [
            "Privileged",
            peopleNow.filter((a) => a.tags.includes("Privileged")).length,
            "Enabled accounts",
          ],
          [
            "Certified",
            peopleNow.filter((a) => a.status === "Certified").length,
            "Current review",
          ],
        ]}
      />
      <div className="trio">
        <Queue
          title={filter}
          list={peopleNow.filter((a) => matches(a, filter))}
          id={x.id}
          select={(id) => {
            lab.select(id);
            W("");
            lab.fail("");
          }}
        />
        <article id="inspect" tabIndex={-1}>
          <section>
            <h2>{x.name}</h2>
            <Badge text={x.status} />
          </section>
          <p>
            {record.Login} · {record.Manager}
          </p>
          <div className="notice">
            {x.hr} / {record.Account} · idle {record["Days idle"]} days
            <br />
            {record["Flags before"]} → <b>{record["Flags now"]}</b>
          </div>
          <h3>Assigned entitlements</h3>
          {x.active.map((r) => (
            <div className="card" key={r.id}>
              <section>
                <div>
                  <b>{r.name}</b>
                  {r.perm}
                </div>
                <button
                  onClick={() =>
                    act(
                      "Revoked " + r.name,
                      x.ids.filter((id) => id !== r.id),
                    )
                  }
                >
                  Revoke {r.name}
                </button>
              </section>
            </div>
          ))}
          <Input name="Manager rationale" value={why} on={W} />
          <div className="tools3">
            <button
              className="go"
              disabled={!x.enabled || !x.active.length}
              onClick={() =>
                needs
                  ? lab.fail("Resolve exposure before certification.")
                  : act("Certified", x.ids)
              }
            >
              Certify access
            </button>
            <button onClick={() => act("Escalated", x.ids)}>
              Escalate review
            </button>
          </div>
          <p>{record.Reason}</p>
          <h3>Lifecycle simulation</h3>
          <Choose
            name="Destination role"
            options={roles.map((r) => r.name)}
            value={target}
            on={T}
          />
          <p>
            Join or move replaces grants and assigns the role team. Exit
            disables access and removes every grant. Idle history remains.
          </p>
          <div className="tools3">
            {["Joiner", "Mover", "Leaver"].map((s, i) => (
              <button
                key={s}
                disabled={
                  i === 0
                    ? x.enabled
                    : i === 1
                      ? !x.enabled || x.hr !== "Active"
                      : !x.enabled
                }
                onClick={() =>
                  act(s + " review", i === 2 ? [] : [role.id], {
                    account: i === 2 ? "Disabled" : "Enabled",
                    hr: i === 2 ? "Terminated" : "Active",
                    team: i === 2 ? x.team : role.team || x.team,
                  })
                }
              >
                {s}
              </button>
            ))}
          </div>
        </article>
        <div className="stack">
          <article>
            <nav className="labnav">
              {["Exposure", "Roles", "SoD"].map((s) => (
                <button key={s} aria-pressed={view === s} onClick={() => V(s)}>
                  {s}
                </button>
              ))}
            </nav>
            <h3>
              {view === "Exposure"
                ? "Enabled flags and directory scope"
                : view === "Roles"
                  ? "Role → permission · assigned accounts"
                  : "Incompatible permission matrix"}
            </h3>
            {view === "SoD"
              ? pairs.map(([a, b]) => {
                  const k = a + " × " + b;
                  return (
                    <button
                      className="matrix5"
                      key={k}
                      aria-pressed={filter === k}
                      onClick={() => F(k)}
                    >
                      <span>{a}</span> × <span>{b}</span>
                      <b>{peopleNow.filter((v) => matches(v, k)).length}</b>
                    </button>
                  );
                })
              : (view === "Roles"
                  ? roles.map((r) => "Role " + r.name)
                  : [...flags, "AD", "Entra"]
                ).map((k) => (
                  <div key={k}>
                    <Bar
                      label={k}
                      on={() => F(k)}
                      pressed={filter === k}
                      total={peopleNow.length}
                      value={peopleNow.filter((a) => matches(a, k)).length}
                    />
                    {view === "Roles" && (
                      <small>
                        {roles.find((r) => "Role " + r.name === k)?.perm}
                      </small>
                    )}
                  </div>
                ))}
            <button onClick={() => F("Everyone")}>Everyone</button>
            <p>
              Flags overlap. Each review has one latest outcome. Disabled grants
              still appear in role and incompatible pair counts.
            </p>
          </article>
          <article>
            <h2>Review policy</h2>
            <Facts
              data={{
                Dormant: "90+ idle days",
                Orphan: "Unlinked employee",
                Excessive: "Outside designated role team",
                Privileged: "Requires explicit review",
              }}
            />
            <small>
              External system names describe synthetic JSON inputs only.
              Supplementary business grants are simulated.
            </small>
          </article>
        </div>
      </div>
    </Shell>
  );
}
