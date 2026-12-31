"""Zet n dieren in het level: het eerste staat er al, de rest komt uit de lege plekken (BP_plek)."""
import unreal
from beeld_spel import GS, met, wereld


def dieren(n):
    uit = [met("dier")]; K = uit[0].get_class()
    for i, q in enumerate(sorted(GS.get_all_actors_with_tag(wereld(), "plek"), key=lambda q: (q.get_actor_location().x, q.get_actor_location().y))):
        h = q.get_component_by_class(unreal.ChildActorComponent); a = h.get_editor_property("child_actor"); wil = i < n - 1
        if wil != (a is not None): h.set_child_actor_class(K if wil else None); a = h.get_editor_property("child_actor")
        if wil: uit.append(a)
    return uit
