from nms_qol.rules import InventoryKind, WorldState, can_access, can_teleport_to_ship


def test_teleport_needs_receiver():
    assert not can_teleport_to_ship(WorldState()).allowed
    assert can_teleport_to_ship(WorldState(ship_has_teleport_receiver=True)).allowed


def test_freighter_denied_without_freighter():
    s = WorldState(freighter_has_matter_beam=True, freighter_in_current_system=True)
    assert not can_access(InventoryKind.FREIGHTER_STORAGE, s).allowed


def test_freighter_same_system_allowed():
    s = WorldState(freighter_owned=True, freighter_in_current_system=True)
    assert can_access(InventoryKind.FREIGHTER_STORAGE, s).allowed


def test_freighter_remote_needs_matter_beam():
    far = WorldState(freighter_owned=True)
    assert not can_access(InventoryKind.FREIGHTER_STORAGE, far).allowed
    beam = WorldState(freighter_owned=True, freighter_has_matter_beam=True)
    assert can_access(InventoryKind.FREIGHTER_STORAGE, beam).allowed


def test_local_container_needs_interaction():
    assert not can_access(InventoryKind.LOCAL_CONTAINER, WorldState()).allowed
    assert can_access(
        InventoryKind.LOCAL_CONTAINER, WorldState(interacting_with_container=True)
    ).allowed


def test_ship_denied_until_rule_defined():
    assert not can_access(InventoryKind.SHIP, WorldState(ship_has_teleport_receiver=True)).allowed


def test_every_denial_has_a_reason():
    for kind in InventoryKind:
        assert can_access(kind, WorldState()).reason


def test_inventory_map_covers_ten_chests():
    from nms_qol.inventory_map import CHEST_FIRST, CHEST_LAST, describe

    assert CHEST_LAST - CHEST_FIRST + 1 == 10
    assert describe(CHEST_FIRST)[0] == "Storage container 1"
    assert describe(999)[1] == "open"
