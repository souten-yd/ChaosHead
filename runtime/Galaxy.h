#pragma once
#include <stdint.h>
namespace chaos { namespace nav {
struct Star {const char*name;int16_t x,y;};
struct Planet {const char*name;uint8_t star,base,alternative;};
inline const Star stars[]={
{"ソル",24,144},
{"ヘリオス",88,62},
{"ヴェスパー",161,119},
{"ノクス",233,49},
{"エレボス",289,151},
};
inline const Planet planets[]={
{"地球",0,0,1},
{"ヴェルダ",1,2,2},
{"プリズマ",2,3,8},
{"オルビス軌道拠点",2,4,4},
{"キメラ",1,5,5},
{"アビス",3,6,6},
{"ハイヴ",3,7,7},
{"ヌル",4,9,9},
};
constexpr uint8_t chapterPlanets[]={0,0,1,2,3,4,5,6,7,0};
inline uint8_t planetOf(uint16_t stage){return chapterPlanets[(stage-1)/10];}
inline bool baseAllowed(uint8_t planet,uint8_t base){return planet<8&&(base==planets[planet].base||base==planets[planet].alternative);}
}}
