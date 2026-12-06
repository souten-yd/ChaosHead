"""Combat statistics of the 500 catalog units (single source for tools/build_runtime_catalog.py).

Design (verified with tools/sim/unit_arena.cpp, see evidence/balance/):
  * every unit gets a tier cost C0 from its role (family 0..9) and its rank inside that role;
  * hp and damage start proportional to C0 (equal strength for equal energy) and are then shaped by the
    unit's body (locomotion), flesh vs machine, technology line and a small per-unit lean (tough <-> hard hitting);
  * the price follows the shaped strength, so shaping changes *what* a unit is good at, not how much value it has;
  * attack families are balanced separately by runtime/Combat.h (kAttackPower / kAttackRecovery) because the weapon
    of a deck slot can be changed freely.
"""
import math

ATTACK_REACH = {'beam': 95, 'machinegun': 82, 'sword': 26, 'ram': 22, 'special': 120, 'strongest': 140, 'finisher': 100}
# (hp, damage, speed) multipliers per body
LOCOMOTION = {
    'biped': (1.00, 1.00, 1.00), 'quadruped': (1.20, 0.90, 1.12), 'fly': (0.72, 1.12, 1.40),
    'hover': (0.90, 1.10, 1.15), 'tracks': (1.42, 1.00, 0.72), 'serpent': (1.10, 1.05, 0.90),
}
ORGANIC = (1.15, 0.92, 1.0)  # muscle and chitin: tougher, softer hitting
TECH = {'native': (1.0, 1.0), 'prism': (1.05, 1.25), 'orbit': (1.30, 1.10), 'verdant': (1.20, 1.15)}  # (armor -> hp, power -> damage), preview/combat-profiles.json
HP_PER_COST, DMG_PER_COST = 1.55, 0.27
LEAN = 0.07   # per lean step (-2..2): +hp -damage / -hp +damage
SPEED_PRICE = 0.35  # price exponent of relative speed
# calibration found with the arena: price multiplier per group so average arena score is equal
COST_FIX_LOCOMOTION = {'biped': 1.0, 'quadruped': 0.94, 'fly': 1.0, 'hover': 1.0, 'tracks': 1.2, 'serpent': 1.12}
COST_FIX_ORGANIC = 1.0
COST_FIX_TECH = {'native': 1.0, 'prism': 1.0, 'orbit': 1.0, 'verdant': 1.0}


def rank_in_role(units):
    """position 0..1 of each unit inside (faction, role) ordered by id"""
    groups = {}
    for u in units:
        groups.setdefault((u['faction'], u['family']), []).append(u)
    pos = {}
    for g in groups.values():
        g.sort(key=lambda u: u['id'])
        for i, u in enumerate(g):
            pos[u['key']] = i / (len(g) - 1) if len(g) > 1 else 0.5
    return pos


def stats(u, pos, factions, locomotion):
    role = u['family']
    c0 = 40 + 9 * role + 18 * pos[u['key']]
    hpm, dmgm, spdm = LOCOMOTION[locomotion]
    if u['kind'] == 'organic':
        hpm, dmgm = hpm * ORGANIC[0], dmgm * ORGANIC[1]
    arm, pw = TECH[u['technology']]
    hpm, dmgm = hpm * arm, dmgm * pw
    lean = ((u['id'] * 5 + role * 3 + factions.index(u['faction']) * 2) % 5) - 2
    hpm *= 1 - LEAN * lean
    dmgm *= 1 + LEAN * lean
    spd = (43 + max(0, 7 - role) * 2) * spdm
    price = c0 * math.sqrt(hpm * dmgm) * (spdm ** SPEED_PRICE) * COST_FIX_LOCOMOTION[locomotion] * COST_FIX_TECH[u['technology']] * (COST_FIX_ORGANIC if u['kind'] == 'organic' else 1.0)
    return dict(cost=int(round(price)), hp=int(round(c0 * HP_PER_COST * hpm)), damage=max(1, int(round(c0 * DMG_PER_COST * dmgm))),
                reach=ATTACK_REACH[u['primary']], speed=int(max(20, min(90, round(spd)))))
