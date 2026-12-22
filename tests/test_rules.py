import pytest

from nms_qol.rules import InventoryKind, WorldState, can_access


def allowed(kind, **facts):
    return can_access(kind, WorldState(**facts)).allowed


def test_player_always_allowed():
    assert allowed(InventoryKind.PLAYER)


def test_ship_needs_receiver_or_presence():
    assert not allowed(InventoryKind.SHIP)
    assert allowed(InventoryKind.SHIP, ship_has_teleport_receiver=True)
    assert allowed(InventoryKind.SHIP, at_ship=True)


def test_freighter_core_needs_matter_beam_or_being_aboard():
    assert not allowed(InventoryKind.FREIGHTER_CORE)
    assert allowed(InventoryKind.FREIGHTER_CORE, freighter_has_matter_beam=True)
    assert allowed(InventoryKind.FREIGHTER_CORE, player_on_freighter=True)


def test_freighter_containers_only_when_aboard():
    # Deliberately stricter than the game: the matter beam alone is not enough.
    assert not allowed(InventoryKind.FREIGHTER_CONTAINER)
    assert not allowed(InventoryKind.FREIGHTER_CONTAINER, freighter_has_matter_beam=True)
    assert allowed(InventoryKind.FREIGHTER_CONTAINER, player_on_freighter=True)


def test_base_container_needs_interaction():
    assert not allowed(InventoryKind.BASE_CONTAINER)
    assert not allowed(InventoryKind.BASE_CONTAINER, player_on_freighter=True)
    assert allowed(InventoryKind.BASE_CONTAINER, interacting_with_container=True)


@pytest.mark.parametrize("kind", list(InventoryKind))
def test_every_denial_has_a_reason(kind):
    result = can_access(kind, WorldState())
    assert result.allowed or result.reason != "ok"
    assert result.reason


def test_inventory_map_covers_ten_chests():
    from nms_qol.inventory_map import CHEST_FIRST, CHEST_LAST, describe

    assert CHEST_LAST - CHEST_FIRST + 1 == 10
    assert describe(CHEST_FIRST)[0] == "Storage container 1"
    assert describe(999)[1] == "open"


def test_tech_ids_recorded():
    from nms_qol.inventory_map import MATTER_BEAM_TECH_ID, TELEPORT_RECEIVER_TECH_ID

    assert TELEPORT_RECEIVER_TECH_ID == "SHIP_TELEPORT"
    assert MATTER_BEAM_TECH_ID  # candidate; see inventory_map for its status
