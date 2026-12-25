🟦🟦 

# TIME-EVE timeline setup

Canonical time is signed int64 Unix seconds in UTC. Rooms are pre-created or
inserted by a controlled process, never automatically spawned by teleport.
Strict teleport enforcement and event insertion are separate work.

## Canonical anchors

- 1,200 month-start rooms, January 1970 through December 2069 inclusive.
- Room key: `UTC:<unix_seconds>`; persistent attribute: `room.db.utc`.
- ISO UTC aliases, e.g. `1970-01-01T00:00:00Z`.
- Adjacent anchors have `prev` and `next` exits (2,398 directed exits total).

## Fresh installation (Ubuntu 24.04, Python 3.12+)

Install Git, Python, venv, Python development headers and build tools. From
a writable installation directory such as /opt/evennia:

```bash
git clone https://github.com/SOPHY-AGI/TIME-EVE.git
python3 -m venv evenv
source evenv/bin/activate
python -m pip install -e TIME-EVE
evennia --init TIMELINE
cd TIMELINE
evennia migrate
python -m pip check
evennia check
evennia status
```

Create the owner account when prompted. Do not store credentials in Git.
Back up the database before first startup.

The generated game template includes `world/timeline.py` and an
`at_initial_setup` hook. The hook runs after Evennia creates reserved
objects #1 and #2. Do not populate a fresh database before those objects
exist. When activation is authorized, run `evennia start`.

The bootstrap uses a single database transaction and creates exits via
`create_object(Exit, key=..., location=..., destination=...)`. There is no
`create_exit` function in this fork. Conflicting existing exits cause the
transaction to fail rather than silently overwrite them. Do not rerun the
anchor bootstrap after inserting event rooms between anchors.

Existing game directories are not automatically updated by changes to
the source template. Review and selectively copy the patched modules
and hook, preserving local customizations. An already completed initial
setup does not rerun its hook automatically.

## Read-only topology audit

Run from the game directory with the virtual environment active:

```bash
evennia shell -c '
from evennia.objects.models import ObjectDB
rooms = sorted(
    ObjectDB.objects.filter(
        db_key__startswith="UTC:",
        db_typeclass_path="typeclasses.rooms.Room"
    ),
    key=lambda r: r.db.utc
)
exits = ObjectDB.objects.filter(
    db_location__in=rooms,
    db_typeclass_path="typeclasses.exits.Exit"
).count()
errors = [
    (r.key, name)
    for i, r in enumerate(rooms)
    for name, j in (("prev", i-1), ("next", i+1))
    if [e.destination for e in r.contents if e.key == name]
    != ([rooms[j]] if 0 <= j < len(rooms) else [])
]
print("ANCHORS:", len(rooms))
print("EXITS:", exits)
print("ADJACENCY ERRORS:", len(errors))
assert (len(rooms), exits, len(errors)) == (1200, 2398, 0)
print("TIMELINE INTEGRITY: PASS")
'
```

Expected: 1,200 anchors, 2,398 exits, zero adjacency errors.
Origin: UTC:0. Terminus: UTC:3153081600.

For live verification, log in as an administrator and try
`teleport UTC:0`, `next`, and `prev`.

## Deployment evidence (2026-12-25)

Evennia 6.0.0 at base ab03d757b was deployed on Ubuntu 24.04 ARM64.
Initial setup originally failed because missing nonpersistent breadcrumb
attributes returned None, causing list(None). Both account and object
breadcrumb helpers were repaired. The subsequent bootstrap and server
restart succeeded, and the read-only audit returned 1,200 anchors,
2,398 exits, zero adjacency errors. Live traversal was not yet tested.

## Future event insertion

Create a room with its canonical UTC key, then splice it between its
temporal neighbors by updating the four relevant prev/next links.
No automatic room creation on teleport.
