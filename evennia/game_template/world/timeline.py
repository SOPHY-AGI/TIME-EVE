"""TIME-EVE canonical timeline bootstrap."""

from datetime import datetime, timezone
from django.db import transaction
from evennia.utils.create import create_object
from evennia.objects.models import ObjectDB
from typeclasses.rooms import Room
from typeclasses.exits import Exit


@transaction.atomic
def bootstrap():
    rooms = []

    for year in range(1970, 2070):
        for month in range(1, 13):
            dt = datetime(year, month, 1,
                          tzinfo=timezone.utc)

            utc = int(dt.timestamp())
            key = f"UTC:{utc}"
            iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

            room = ObjectDB.objects.get(db_key=key) \
                if ObjectDB.objects.filter(db_key=key).exists() \
                else create_object(Room, key=key)

            if not isinstance(room, Room):
                raise RuntimeError(f"Room collision: {key}")

            room.db.utc = utc
            room.aliases.add(iso)
            rooms.append(room)

    def link(room, key, target):
        matches = [obj for obj in room.contents
                   if obj.key == key]

        if matches:
            if (len(matches) != 1
                    or not isinstance(matches[0], Exit)
                    or matches[0].destination != target):
                raise RuntimeError(f"Exit conflict: {room.key}/{key}")
        else:
            create_object(
                Exit,
                key=key,
                location=room,
                destination=target
            )

    for i, room in enumerate(rooms):
        if i > 0:
            link(room, "prev", rooms[i - 1])

        if i < len(rooms) - 1:
            link(room, "next", rooms[i + 1])

    print(f"TIMELINE: {len(rooms)} anchors verified.")
    print(f"Origin: {rooms[0].key}")
    print(f"Terminus: {rooms[-1].key}")
