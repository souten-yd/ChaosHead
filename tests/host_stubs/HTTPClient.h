// PC の試験用の HTTPClient.h の代わり（ChaosHead/Net.h が組めるだけ。通信しない）
#pragma once
#include "WiFi.h"
#define HTTPC_ERROR_READ_TIMEOUT (-11)
class HTTPClient { public:
 void setReuse(bool) {} void setConnectTimeout(int) {} void setTimeout(int) {} void useHTTP10(bool) {}
 bool begin(WiFiClient&, const char*, uint16_t, const char*, bool = false) { return false; } void addHeader(const String&, const String&) {}
 int sendRequest(const char*) { return -1; } int GET() { return -1; } int getSize() { return -1; } WiFiClient* getStreamPtr() { return nullptr; } void end() {} };
