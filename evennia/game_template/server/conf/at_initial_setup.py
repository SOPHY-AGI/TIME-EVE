"""Initialize the canonical TIME-EVE timeline after reserved world objects exist."""


def at_initial_setup():
    from world.timeline import bootstrap
    bootstrap()
