// Native campaign balance simulator. Includes the shared battle kernel as-is (no logic copied).
// Modes (CSV rows on stdout, one per battle):
//   campaign <seed> [maxLosses]    play 1..100 from defaultSave, buy upgrades with a fixed policy
//   ladder   <seed> <stage0> <stage1> <steps...>   fresh save + first N ladder purchases, one battle per step count
//   deckcsv                        (unused)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <cmath>
#include <algorithm>
#include <map>
#include <fstream>
#include "../../runtime/Progression.h"
#include "../../runtime/Combat.h"
using namespace chaos;
static constexpr uint32_t kDt = 33, kLimitMs = 600000;
struct Purchase { int category; size_t slot; };
// Purchase policy (fixed, deterministic): the player upgrades what the autopilot actually deploys.
// slotWeight[i] is the share of deployments of slot i in pilot battles with the fresh deck (max-normalised);
// the next purchase minimises price / (0.1 + 0.9 * weight) for slots and price / 0.7 for fortress and technology.
// Ties: fortress, weapon, armor, frame, technology; then lower slot. "cheap" mode ignores the weights (cheapest first).
static double slotWeight[kDeckSize];
static bool cheapMode = false;
static bool nextPurchase(const SaveData& s, Purchase& out, bool cheap) {
  double best = 1e18; bool found = false;
  auto consider = [&](int cat, size_t slot) {
    int p = upgradePrice(s, cat, slot);
    if (!p) return;
    double w = cheap ? 1.0 : (cat >= 1 && cat <= 3) ? 0.1 + 0.9 * slotWeight[slot] : 0.7;
    double eff = p / w;
    if (!found || eff < best - 1e-9) { best = eff; out = {cat, slot}; found = true; }
  };
  consider(0, 0);
  for (int c = 1; c <= 3; c++) for (size_t i = 0; i < kDeckSize; i++) consider(c, i);
  for (int c = 4; c < 7; c++) consider(c, 0);
  return found;
}
static bool buy(SaveData& s, bool cheap = cheapMode) { Purchase p; if (!nextPurchase(s, p, cheap)) return false; return upgrade(s, p.category, p.slot); }
static bool buyFree(SaveData& s, bool cheap = cheapMode) { Purchase p; if (!nextPurchase(s, p, cheap)) return false; int c = s.credits; s.credits = 1 << 28; bool ok = upgrade(s, p.category, p.slot); s.credits = c; sealSave(s); return ok; }
static int ladderSteps(const SaveData& s) {
  int n = s.baseLevel; for (size_t i = 0; i < kDeckSize; i++) n += s.weaponLevel[i] + s.armor[i] + s.frame[i];
  for (int t : s.technology) n += t; return n;
}
static Combat* g = new Combat();
struct Result { bool won, timeout; uint32_t ms; float ownHpPct, enemyHpPct; int salvage, reward; };
static std::map<int, int> useCount;  // player deployments per unit key in the last battle (the "units actually used")
static Result battle(const SaveData& s, const StageConfig& st, uint32_t seed) {
  if (!g->start(s, st, seed)) { fprintf(stderr, "invalid start\n"); exit(3); } g->autoMode = true; Event e; useCount.clear();
  while (!g->done && g->elapsed < kLimitMs) { g->update(kDt); while (g->popEvent(e)) if (e.type == EventType::Deploy && e.side == 0) useCount[e.key]++; }
  Result r{}; r.timeout = !g->done; if (r.timeout) { g->done = true; g->won = false; }
  r.won = g->won; r.ms = g->elapsed; r.ownHpPct = 100.f * g->ownHp / g->ownMaxHp; r.enemyHpPct = 100.f * g->enemyHp / st.baseHp;
  r.salvage = g->salvage; r.reward = r.won ? st.reward : 0; return r;
}
static void pilot() {
  double use[kDeckSize] = {0}; SaveData s = defaultSave(); Event e;
  for (int stage : {1, 8, 20, 40}) for (uint32_t seed = 1; seed <= 2; seed++) {
    StageConfig ref = kStages[stage - 1]; ref.spawnEveryMs = 2400; ref.baseHp = 1500;  // fixed pressure: the slot weights must not depend on the tuned stage numbers
    g->start(s, ref, seed); g->autoMode = true;
    while (!g->done && g->elapsed < 240000) { g->update(kDt); while (g->popEvent(e)) if (e.type == EventType::Deploy && e.side == 0) for (size_t i = 0; i < kDeckSize; i++) if (s.deck[i] == e.key) use[i] += 1; }
  }
  double mx = 0; for (double u : use) mx = u > mx ? u : mx; for (size_t i = 0; i < kDeckSize; i++) slotWeight[i] = mx > 0 ? use[i] / mx : 1.0;
  fprintf(stderr, "slot weights:"); for (double w : slotWeight) fprintf(stderr, " %.2f", w); fprintf(stderr, "\n");
}
static void header() {
  puts("mode,seed,stage,attempt,won,timeout,ms,ownHpPct,enemyHpPct,credits,ladder,base,weapon,armor,frame,tech,reward,salvage,deployed,lost,kills,bossKills,spentEnergy,earnedEnergy,boosts,abilities,blockedEnemySpawns,blockedDeploys,whiffs,retargets,peakUnits,top3");
}
static void row(const char* mode, uint32_t seed, int stage, int attempt, const SaveData& s, const Result& r, int creditsBefore) {
  int w = 0, a = 0, f = 0, t = 0; for (size_t i = 0; i < kDeckSize; i++) { w += s.weaponLevel[i]; a += s.armor[i]; f += s.frame[i]; } for (int x : s.technology) t += x;
  const auto& b = g->stats;
  std::vector<std::pair<int, int>> top(useCount.begin(), useCount.end());
  std::sort(top.begin(), top.end(), [](auto& a, auto& b) { return a.second != b.second ? a.second > b.second : a.first < b.first; });
  std::string t3; for (size_t i = 0; i < top.size() && i < 3; i++) t3 += (i ? "|" : "") + std::to_string(top[i].first) + ":" + std::to_string(top[i].second);
  printf("%s,%u,%d,%d,%d,%d,%u,%.1f,%.1f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%s\n", mode, seed, stage, attempt, r.won, r.timeout, r.ms, r.ownHpPct, r.enemyHpPct,
    creditsBefore, ladderSteps(s), s.baseLevel, w, a, f, t, r.reward, r.salvage, b.deployed, b.lost, b.kills, b.bossKills, b.spentEnergy, b.earnedEnergy, b.boosts, b.abilities, b.blockedEnemySpawns, b.blockedDeploys, b.whiffs, b.retargets, b.peakUnits, t3.c_str());
}
int main(int argc, char** argv) {
  if (argc < 3) return 2;
  std::string mode = argv[1]; uint32_t seed = strtoul(argv[2], 0, 10);
  if (getenv("SIM_CHEAP")) cheapMode = true; else pilot();
  if (mode != "tune") header();
  if (mode == "campaign") {
    int maxLosses = argc > 3 ? atoi(argv[3]) : 12; SaveData s = defaultSave(); int stuck = 0;
    for (int stage = 1; stage <= 100; stage++) {
      int attempt = 0; bool won = false;
      while (!won && attempt < maxLosses) {
        attempt++; int before = s.credits; SaveData used = s;
        Result r = battle(s, kStages[stage - 1], seed * 100003u + stage * 131u + attempt * 7u + 1);
        row("campaign", seed, stage, attempt, used, r, before);
        g->claimReward(s); won = r.won; while (buy(s)) {}
        if (won && stage < 100 && s.unlocked != stage + 1) { /* unlocked only moves on first clear; replays are fine */ }
      }
      if (!won) { stuck = stage; break; }
    }
    return 0;
  }
  if (mode == "tune" && argc >= 4) {
    // Stage auto-calibration. argv: tune <firstSeed> <seedCount> [targetEarly targetLate]
    // Players follow the focused purchase policy. The first tutorialStages stages are calibrated on the *unupgraded* starting deck instead
    // (targets 1.0 for stage 1, then 0.9 down to 0.7; stage 1 must survive any one-slot deck change), so a player who has not yet put credits into the units the autopilot uses is not walled early.
    // For stage n the knob d (>1 = harder: spawn interval / d, base hp * d^0.6) is bisected so that the first-attempt
    // win rate of the simulated campaigns at that point equals the target; every campaign then plays the stage to a win.
    int count = atoi(argv[3]); double tEarly = argc > 4 ? atof(argv[4]) : 0.92, tLate = argc > 5 ? atof(argv[5]) : 0.60;
    // Stages 7..100: the target falls linearly from tEarly (stage 7) to tLate (stage 100) with a wave inside every 10-stage chapter
    // (+kWave on the first stage of a chapter, -kWave on the x0 boss stage). Optional argv[6] = CSV "stage,offset" added per stage (local easing/hardening from measurements).
    const double kWave = 0.04; std::map<int, double> offset;
    if (argc > 6) { std::ifstream f(argv[6]); std::string line; std::getline(f, line); while (std::getline(f, line)) { int st; double o; if (sscanf(line.c_str(), "%d,%lf", &st, &o) == 2) offset[st] = o; } }
    std::vector<SaveData> st(count, defaultSave());
    puts("stage,d,spawnEveryMs,baseHp,first_try_win,mean_attempts,mean_ladder");
    for (int n = 1; n <= 100; n++) {
      bool tutorial = n <= 6; double target = tutorial ? (n == 1 ? 1.0 : 0.9 - 0.05 * (n - 2)) : tEarly + (tLate - tEarly) * (n - 7) / 93.0 + kWave * (1.0 - 2.0 * ((n - 1) % 10) / 9.0) + (offset.count(n) ? offset[n] : 0.0);
      auto scaled = [&](double d) { StageConfig c = kStages[n - 1]; c.spawnEveryMs = uint32_t(std::min(8000.0, std::max(600.0, std::round(c.spawnEveryMs / d)))); c.baseHp = int32_t(std::min(200000.0, std::max(200.0, std::round(c.baseHp * std::pow(d, 0.6))))); return c; };
      auto rate = [&](double d, int salt) { StageConfig c = scaled(d); int w = 0; for (int i = 0; i < count; i++) { Result r = battle(tutorial ? defaultSave() : st[i], c, (seed + 1) * 1000003u + i * 7919u + n * 131u + salt); w += r.won; } return double(w) / count; };
      double lo = std::log(0.2), hi = std::log(6.0), d;
      if (rate(std::exp(lo), 1) < target) d = std::exp(lo);              // even the easiest setting is too hard
      else if (rate(std::exp(hi), 2) >= target) d = std::exp(hi);        // never too easy
      else { for (int it = 0; it < 9; it++) { double mid = (lo + hi) / 2; if (rate(std::exp(mid), 3 + it) >= target) lo = mid; else hi = mid; } d = std::exp((lo + hi) / 2); }
      StageConfig c = scaled(d); int first = 0, attempts = 0, ladder = 0;
      for (int i = 0; i < count; i++) {
        int a = 0; bool won = false;
        while (!won && a < 15) { a++; Result r = battle(st[i], c, (seed + 7) * 999983u + i * 104729u + n * 977u + a); if (a == 1) first += r.won; ladder += 0; g->claimReward(st[i]); won = r.won; while (buy(st[i], false)) {} }
        attempts += a; ladder += ladderSteps(st[i]);
      }
      printf("%d,%.3f,%u,%d,%.2f,%.2f,%.1f\n", n, d, c.spawnEveryMs, c.baseHp, double(first) / count, double(attempts) / count, double(ladder) / count);
      fflush(stdout);
    }
    return 0;
  }
  if (mode == "ladder" && argc >= 6) {
    int s0 = atoi(argv[3]), s1 = atoi(argv[4]);
    for (int stage = s0; stage <= s1; stage++) {
      SaveData s = defaultSave(); int done = 0;
      for (int i = 5; i < argc; i++) {
        int target = atoi(argv[i]); while (done < target && buyFree(s)) done++;
        Result r = battle(s, kStages[stage - 1], seed * 7919u + stage * 31u + target);
        row("ladder", seed, stage, target, s, r, 0);
      }
    }
    return 0;
  }
  return 2;
}
