#pragma once
#include "generated/Catalog.h"
namespace chaos {
// Optional narrative extension; the original 500 entries and stage files are unchanged.
constexpr uint16_t kCharonKey=0x0164,kCharonIndex=kCatalogCount;
constexpr UnitDef kCharonDef={kCharonKey,1,100,1,uint8_t(Attack::Strongest),uint8_t(Locomotion::Biped),0,8,18,44,0,160,12,145,24};
inline const UnitDef&combatUnit(size_t index){return index==kCharonIndex?kCharonDef:kUnits[index];}
inline bool charonEncounter(uint16_t stage){return stage==68||stage==85||stage==100;}
}
