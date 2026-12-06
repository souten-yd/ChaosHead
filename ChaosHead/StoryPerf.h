#pragma once
#include <Arduino.h>
#include <esp_heap_caps.h>
namespace device {
struct StorySeries{uint32_t samples[256]{},count=0,maximum=0;uint64_t sum=0;void add(uint32_t us){samples[count++%256]=us;sum+=us;if(us>maximum)maximum=us;}uint32_t percentile(unsigned p)const{uint32_t a[256];unsigned n=count<256?count:256;if(!n)return 0;for(unsigned i=0;i<n;i++)a[i]=samples[i];for(unsigned i=1;i<n;i++){uint32_t v=a[i];unsigned j=i;while(j&&a[j-1]>v){a[j]=a[j-1];j--;}a[j]=v;}return a[(n-1)*p/100];}double average()const{return count?double(sum)/count:0;}};
struct StoryPerf{
 StorySeries interval,work,lcd,audio;size_t freeMin=SIZE_MAX,largestMin=SIZE_MAX;uint32_t lastHeap=0;bool wasActive=false;
 void frame(uint32_t dt,uint32_t us,uint32_t push,uint32_t sound){interval.add(dt);work.add(us);lcd.add(push);audio.add(sound);size_t f=heap_caps_get_free_size(MALLOC_CAP_SPIRAM);if(f<freeMin)freeMin=f;if(millis()-lastHeap>=1000){lastHeap=millis();size_t big=heap_caps_get_largest_free_block(MALLOC_CAP_SPIRAM);if(big<largestMin)largestMin=big;}}
 void report(uint32_t load,uint32_t gaps,uint32_t errors,size_t memory){Serial.printf("STORY {\"frames\":%lu,\"fps\":%.2f,\"interval_ms\":{\"avg\":%.3f,\"max\":%.3f,\"p95\":%.3f,\"p99\":%.3f},\"work_ms\":{\"avg\":%.3f,\"max\":%.3f,\"p95\":%.3f,\"p99\":%.3f},\"lcd_ms\":%.3f,\"audio_ms\":%.3f,\"preload_ms\":%.3f,\"portrait_bytes\":%u,\"psram_min\":%u,\"largest_min\":%u,\"audio_gaps\":%lu,\"audio_errors\":%lu}\n",(unsigned long)interval.count,interval.average()>0?1000000./interval.average():0,interval.average()/1000.,interval.maximum/1000.,interval.percentile(95)/1000.,interval.percentile(99)/1000.,work.average()/1000.,work.maximum/1000.,work.percentile(95)/1000.,work.percentile(99)/1000.,lcd.average()/1000.,audio.average()/1000.,load/1000.,unsigned(memory),unsigned(freeMin==SIZE_MAX?0:freeMin),unsigned(largestMin==SIZE_MAX?0:largestMin),(unsigned long)gaps,(unsigned long)errors);}
};
}
