# ASHEN HORIZON / 灰燼の地平線
2186年、重力制御網 CHAOS HEAD の暴走で文明が崩壊。移動要塞の司令官レオンは技術を集めるが、その行為が災害の再起動を招く。最終章では支配ではなく解放を選ぶ。

65 narrative identities map to the existing 12 faction IDs; they are separate from combat unit IDs. campaign.json contains 100 stage entries with pre-battle, victory and defeat dialogue. This is a first-pass templated script, not final individually authored dialogue. Chapter order is narrative-only and must be reconciled with runtime/stages.json before integration.

Portrait contract: shoulder-up 160x160 RGBA source; independent direction, mouth, eye and pose layers with per-direction anchors; RGB565 transparent-key conversion for device. Do not mirror asymmetric scars or insignia. Load only active speakers before dialogue. No changes to combat or saves in this PR. Portrait artwork and actual animation layers are pending; character paths are planned identifiers, not existing files.
