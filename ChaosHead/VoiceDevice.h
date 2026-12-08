#pragma once
// 声の機種の選択（1 か所）: 素材の取り寄せ先（SD か HTTP）は Storage が決めた assetMode に従う。RuntimeApp は選ばない。
#include "VoiceSpeaker.h"
#include "VoiceSd.h"
#include "VoiceHttp.h"
namespace device {
inline chaos::voice::Source&voiceSource(){static VoiceSdSource sd;static VoiceHttpSource http;if(httpMode())return http;return sd;}
inline VoiceSpeaker&voiceOut(){static VoiceSpeaker out(voiceSource);return out;}
}
