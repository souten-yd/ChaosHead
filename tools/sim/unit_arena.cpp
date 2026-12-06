// Cost-matched skirmish arena: every unit's squad fights reference armies of the opposite side with the same energy budget.
// Prints one CSV row per unit (all 500) plus a weapon-family table (mode "weapons").
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <functional>
#include <algorithm>
#include "../../runtime/Progression.h"
#include "../../runtime/Combat.h"
using namespace chaos;
static Combat* g = new Combat();
static constexpr int kBudget = 600;
struct Scenario { const char* name; std::function<bool(const UnitDef&)> pick; bool ofEnemySide; };
static bool ranged(const UnitDef& d) { return d.attack == 0 || d.attack == 4 || d.attack == 5; }
static std::vector<uint16_t> pool(const std::function<bool(const UnitDef&)>& f, size_t cap) {
  std::vector<uint16_t> v; for (size_t i = 0; i < kCatalogCount; i++) if (f(kUnits[i])) v.push_back(kUnits[i].key); if (v.size() > cap) { std::vector<uint16_t> w; for (size_t i = 0; i < cap; i++) w.push_back(v[i * v.size() / cap]); v = w; } return v;
}
// Reference armies are expressed on the *enemy* roster (to test allies) or the *ally* roster (to test enemies):
// mixedTier = spread over role, swarm = cheap, heavy = top roles, melee, ranged, fast.
static std::vector<uint16_t> army(int scn, uint8_t side) {
  auto base = [&](const UnitDef& d) { return d.side == side; };
  switch (scn) {
   case 0: return pool([&](const UnitDef& d) { return base(d) && d.family <= 1; }, 8);              // swarm of cheap units
   case 1: return pool([&](const UnitDef& d) { return base(d) && d.family >= 8; }, 6);              // heavy line
   case 2: return pool([&](const UnitDef& d) { return base(d) && (d.attack == 2 || d.attack == 3); }, 10); // melee rush
   case 3: return pool([&](const UnitDef& d) { return base(d) && (d.attack == 0 || d.attack == 4); }, 10); // ranged gunline
   case 4: return pool([&](const UnitDef& d) { return base(d); }, 10);                               // mixed everything
   default: return pool([&](const UnitDef& d) { return base(d) && d.speed >= 50; }, 8);              // fast raiders
  }
}
static const char* kScn[] = {"swarm", "heavy", "melee", "ranged", "mixed", "fast"};
static constexpr int kScnN = 6;
static void squad(const std::vector<uint16_t>& keys, int budget, bool cycle, std::vector<uint16_t>& out) {
  int spent = 0; size_t i = 0; if (keys.empty()) return;
  while (out.size() < 24) { uint16_t k = keys[i % keys.size()]; int c = kUnits[unitIndex(k)].cost; if (spent + c > budget) break; spent += c; out.push_back(k); i++; if (!cycle && i >= keys.size()) break; }
}
struct Fight { float mine, theirs; };
static Fight fight(const std::vector<uint16_t>& a, const std::vector<uint16_t>& b, int attackOverride, uint32_t seed) {
  StageConfig quiet = kStages[0]; quiet.spawnEveryMs = 60000; quiet.bossPercent = 0; // no reinforcements: only the two squads fight
  g->start(defaultSave(), quiet, seed); g->ownHp = g->ownMaxHp = 1e9f; g->enemyHp = 1e9f; g->autoMode = false;
  std::vector<int> ia, ib; float am = 0, bm = 0;
  for (size_t i = 0; i < a.size(); i++) { g->spawn(a[i]); }
  size_t na = 0; for (size_t i = 0; i < kUnitCapacity; i++) if (g->units[i].used) { auto& u = g->units[i]; u.x = u.side ? std::min(1140.f, 1055.f + 12.f * na++) : std::max(60.f, 145.f - 12.f * na++); if (attackOverride >= 0) u.attack = attackOverride; ia.push_back(int(i)); am += u.maxHp; }
  for (size_t i = 0; i < b.size(); i++) g->spawn(b[i]);
  size_t nb = 0; for (size_t i = 0; i < kUnitCapacity; i++) if (g->units[i].used && g->units[i].side == 1 - g->units[ia[0]].side) { auto& u = g->units[i]; u.x = u.side ? std::min(1140.f, 1055.f + 12.f * nb++) : std::max(60.f, 145.f - 12.f * nb++); ib.push_back(int(i)); bm += u.maxHp; }
  Event e; bool deadA = false, deadB = false;
  for (int t = 0; t < 1700 && !(deadA || deadB); t++) { g->update(33); while (g->popEvent(e)) {} float ha = 0, hb = 0; for (int i : ia) if (g->units[i].used && g->units[i].hp > 0) ha += g->units[i].hp; for (int i : ib) if (g->units[i].used && g->units[i].hp > 0) hb += g->units[i].hp; deadA = ha <= 0; deadB = hb <= 0; }
  float ha = 0, hb = 0; for (int i : ia) if (g->units[i].hp > 0) ha += g->units[i].hp; for (int i : ib) if (g->units[i].hp > 0) hb += g->units[i].hp;
  return {ha / am, hb / bm};
}
int main(int argc, char** argv) {
  std::string mode = argc > 1 ? argv[1] : "units";
  if (mode == "units") {
    printf("key,faction,id,side,family,attack,locomotion,organic,cost,hp,damage,speed");
    for (int s = 0; s < kScnN; s++) printf(",%s", kScn[s]); puts("");
    for (size_t n = 0; n < kCatalogCount; n++) {
      const auto& d = kUnits[n];
      printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u", d.key, d.faction, d.id, d.side, d.family, d.attack, d.locomotion, d.organic, d.cost, d.hp, d.damage, d.speed);
      for (int s = 0; s < kScnN; s++) {
        std::vector<uint16_t> mine, theirs; squad({d.key}, kBudget, true, mine); squad(army(s, 1 - d.side), kBudget, true, theirs);
        float tot = 0; for (uint32_t seed = 1; seed <= 3; seed++) { auto f = fight(mine, theirs, -1, seed); tot += f.mine - f.theirs; }
        printf(",%.3f", tot / 3);
      }
      puts("");
    }
    return 0;
  }
  if (mode == "weapons") { // each attack family on every ally unit of faction 0
    printf("attack");
    for (int s = 0; s < kScnN; s++) printf(",%s", kScn[s]); puts("");
    for (int a = 0; a < 7; a++) {
      printf("%d", a);
      for (int s = 0; s < kScnN; s++) {
        float tot = 0; int cnt = 0;
        for (size_t n = 0; n < kCatalogCount; n += 7) { const auto& d = kUnits[n]; if (d.side) continue;
          std::vector<uint16_t> mine, theirs; squad({d.key}, kBudget, true, mine); squad(army(s, 1), kBudget, true, theirs);
          auto f = fight(mine, theirs, a, 1); tot += f.mine - f.theirs; cnt++; }
        printf(",%.3f", tot / cnt);
      }
      puts("");
    }
  }
}
