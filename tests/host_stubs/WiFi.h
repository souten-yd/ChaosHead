// PC の試験用の WiFi.h の代わり（ChaosHead/Net.h が組めるだけ。つながらない）
#pragma once
#include "Arduino.h"
enum wl_status_t { WL_NO_SHIELD = 255, WL_IDLE_STATUS = 0, WL_CONNECTED = 3, WL_DISCONNECTED = 6 };
enum wifi_mode_t { WIFI_OFF = 0, WIFI_STA = 1 };
class WiFiClient { public: virtual ~WiFiClient() = default; int available() { return 0; } int read(uint8_t*, size_t) { return 0; } bool connected() { return false; } void stop() {} };
struct HostWiFi { wl_status_t status() const { return WL_DISCONNECTED; } wifi_mode_t getMode() const { return WIFI_OFF; } void mode(wifi_mode_t) {} void setAutoReconnect(bool) {} void persistent(bool) {}
 void begin(const char*, const char*) {} void reconnect() {} void setSleep(bool) {} };
inline HostWiFi WiFi;
