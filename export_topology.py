#!/usr/bin/env python3
"""Export the NOC service topology as a small, self-contained repo folder: README with a Mermaid diagram, topology.json, topology.mmd.

    python3 export_topology.py /path/to/output-folder

Reads topology.py only (pure data): no PagerDuty calls, no IDs, no account details. All names are fictional.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import topology as T

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "topology-export")
os.makedirs(out, exist_ok=True)

group_of = {s: g for g, ss in T.GROUPS.items() for s in ss}
owner_of = lambda s: T.OWNER_OVERRIDE.get(s, T.OWNER[group_of[s]])
nid = lambda s: "n_" + re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
bid = lambda s: "b_" + re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")

dependents = {}   # supporting -> direct dependents
for dep, sups in T.DEPS.items():
    for sup in sups:
        dependents.setdefault(sup, []).append(dep)


def impacted(service):
    seen, q = set(), [service]
    while q:
        for d in dependents.get(q.pop(), []):
            if d not in seen:
                seen.add(d); q.append(d)
    return seen


# ---- Mermaid diagram ----
m = ["flowchart TD"]
m.append("  %% arrows point from a service to what it depends on")
m.append('  subgraph biz["Customer-facing business services"]')
for b in T.BIZ:
    m.append(f'    {bid(b)}(["{b}"])')
m.append("  end")
for g, ss in T.GROUPS.items():
    m.append(f'  subgraph g_{re.sub(r"[^a-z]+", "", g.lower())}["{g}"]')
    for s in ss:
        m.append(f'    {nid(s)}["{s}<br/>Tier {T.TIER[s]}"]')
    m.append("  end")
for b, (_, sups) in T.BIZ.items():
    for s in sups:
        m.append(f"  {bid(b)} --> {nid(s)}")
for dep, sups in T.DEPS.items():
    for sup in sups:
        m.append(f"  {nid(dep)} --> {nid(sup)}")
m += ["  classDef t1 fill:#12301f,stroke:#35d487,color:#e8eef6",
      "  classDef t2 fill:#33270b,stroke:#f6bd3b,color:#e8eef6",
      "  classDef t3 fill:#1d2a3d,stroke:#8c9bb0,color:#e8eef6",
      "  classDef bz fill:#0f2540,stroke:#5fb0ff,color:#e8eef6"]
for tier in (1, 2, 3):
    ids = ",".join(nid(s) for s, t in T.TIER.items() if t == tier)
    m.append(f"  class {ids} t{tier}")
m.append("  class " + ",".join(bid(b) for b in T.BIZ) + " bz")
mermaid = "\n".join(m) + "\n"
open(os.path.join(out, "topology.mmd"), "w").write(mermaid)

# ---- JSON ----
data = {
    "note": "Fictional services for a NOC status board. Edges read: dependent -> supporting.",
    "services": [{"name": s, "group": group_of[s], "tier": T.TIER[s], "owner": owner_of(s), "slo_percent": float(T.SLO[T.TIER[s]]),
                  "purpose": T.PURPOSE[s], "depends_on": T.DEPS.get(s, []), "needed_by": sorted(dependents.get(s, [])),
                  "business_services": sorted(b for b, (_, sups) in T.BIZ.items() if s in sups)} for s in T.TIER],
    "business_services": [{"name": b, "purpose": d, "built_on": sups} for b, (d, sups) in T.BIZ.items()],
    "group_business_services": [{"name": T.GROUP_BIZ[g], "group": g, "built_on": ss} for g, ss in T.GROUPS.items()],
}
open(os.path.join(out, "topology.json"), "w").write(json.dumps(data, indent=2) + "\n")

# ---- README ----
svc_rows = "\n".join(f"| {s} | {group_of[s]} | {T.TIER[s]} | {owner_of(s)} | {T.SLO[T.TIER[s]]}% | {', '.join(T.DEPS.get(s, [])) or '-'} |" for s in T.TIER)
blast = "\n".join(
    f"| {s} | {', '.join(sorted(impacted(s))) or '-'} | {', '.join(b for b, (_, sups) in T.BIZ.items() if s in sups or impacted(s) & set(sups)) or '-'} |"
    for s in sorted(T.TIER, key=lambda x: (-len(impacted(x)), x)))
grp_rows = "\n".join(f"| {T.GROUP_BIZ[g]} | {', '.join(ss)} |" for g, ss in T.GROUPS.items())
biz_rows = "\n".join(f"| {b} | {d} | {', '.join(sups)} |" for b, (d, sups) in T.BIZ.items())
readme = f"""# NOC service topology

The service map behind a NOC status board: {len(T.TIER)} services in {len(T.GROUPS)} groups, {sum(len(v) for v in T.DEPS.values())} service-to-service dependencies and {len(T.BIZ)} customer-facing business services built on top of them, plus {len(T.GROUP_BIZ)} group-level roll-ups.

All services, owners and numbers are fictional.

## Diagram

Arrows point from a service to what it depends on. Colour shows the tier: green is tier 1, amber is tier 2, grey is tier 3, blue pills are business services.

```mermaid
{mermaid}```

## Services

| Service | Group | Tier | Owner | SLO | Depends on |
|---|---|---|---|---|---|
{svc_rows}

Tier drives the objective, the alert urgency model and the acknowledgement timeout: tier 1 and 2 page on severity around the clock, tier 3 is business hours.

## Business services

| Business service | What customers get | Built on |
|---|---|---|
{biz_rows}

### Group business services

One roll-up per group, linked straight to the group's services. A status page maps to these.

| Group business service | Built on |
|---|---|
{grp_rows}

## Blast radius

If a service fails, everything that depends on it, directly or through other services, is impacted. Sorted by how far the failure spreads.

| Failing service | Impacted services | Business services at risk |
|---|---|---|
{blast}

## Files

- `topology.mmd`: the Mermaid source of the diagram.
- `topology.json`: the same topology as data (services, tiers, owners, dependencies, business services, group roll-ups).
- `topology.py` is the single source of truth (pure data). Edit it, then run `python3 export_topology.py .` to regenerate everything above.
- `export_topology.py` is the generator (standard library only).
"""
open(os.path.join(out, "README.md"), "w").write(readme)
print("wrote", out, os.listdir(out))
