// PC の試験用の WiFiClientSecure.h の代わり
#pragma once
#include "WiFi.h"
class WiFiClientSecure : public WiFiClient { public: void setInsecure() {} };
