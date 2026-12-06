#pragma once
#include "generated/Catalog.h"
namespace chaos {
inline bool setFortress(SaveData&s,uint8_t type){if(type>=10)return false;s.fortressLevels[s.fortress]=s.baseLevel;s.fortress=type;s.baseLevel=s.fortressLevels[type];sealSave(s);return true;}
inline bool setDeckSlot(SaveData&s,size_t slot,uint16_t key){int n=unitIndex(key);if(slot>=kDeckSize||n<0||kUnits[n].side)return false;for(size_t i=0;i<kDeckSize;i++)if(i!=slot&&s.deck[i]==key)return false;s.deck[slot]=key;s.weapon[slot]=255;sealSave(s);return true;}
inline bool setWeapon(SaveData&s,size_t slot,uint8_t attack){if(slot>=kDeckSize||(attack!=255&&attack>6))return false;s.weapon[slot]=attack;sealSave(s);return true;}
inline int upgradePrice(const SaveData&s,int category,size_t slot=0){if(category==0)return s.baseLevel<4?100+s.baseLevel*100:0;if(category>=1&&category<=3&&slot<kDeckSize){uint8_t level=category==1?s.weaponLevel[slot]:category==2?s.armor[slot]:s.frame[slot];return level<3?60+level*80:0;}if(category>=4&&category<7)return s.technology[category-4]<3?120+s.technology[category-4]*100:0;return 0;}
inline bool upgrade(SaveData&s,int category,size_t slot=0){int price=upgradePrice(s,category,slot);if(!price||s.credits<price)return false;s.credits-=price;if(category==0){s.baseLevel++;s.fortressLevels[s.fortress]=s.baseLevel;}else if(category==1)s.weaponLevel[slot]++;else if(category==2)s.armor[slot]++;else if(category==3)s.frame[slot]++;else{s.technology[category-4]++;s.activeTech=category-4;}sealSave(s);return true;}
}
