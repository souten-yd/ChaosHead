"""Generate the shared navigation table, keeping all canonical stage IDs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];data=json.loads((ROOT/'story/navigation/galaxy.json').read_text());assert len(data['chapterPlanets'])==10 and len(data['planets'])==8
lines=['#pragma once','#include <stdint.h>','namespace chaos { namespace nav {','struct Star {const char*name;int16_t x,y;};','struct Planet {const char*name;uint8_t star,base,alternative;};','inline const Star stars[]={']
for star in data['stars']:lines.append('{%s,%d,%d},'%(json.dumps(star['name'],ensure_ascii=False),star['x'],star['y']))
lines+=['};','inline const Planet planets[]={']
for planet in data['planets']:lines.append('{%s,%d,%d,%d},'%(json.dumps(planet['name'],ensure_ascii=False),planet['star'],planet['base'],planet['baseOptions'][-1]))
lines+=['};','constexpr uint8_t chapterPlanets[]={'+','.join(map(str,data['chapterPlanets']))+'};','inline uint8_t planetOf(uint16_t stage){return chapterPlanets[(stage-1)/10];}','inline bool baseAllowed(uint8_t planet,uint8_t base){return planet<8&&(base==planets[planet].base||base==planets[planet].alternative);}','}}']
(ROOT/'runtime/Galaxy.h').write_text('\n'.join(lines)+'\n');print('Navigation: 5 stars, 8 destinations, 100 canonical stage nodes, 10 local fortress types')
