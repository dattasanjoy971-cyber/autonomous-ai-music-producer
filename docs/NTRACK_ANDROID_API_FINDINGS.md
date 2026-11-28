# n-Track Studio 11 Android API findings

Date checked: 2026-11-28

Target device reported by user: n-Track Studio 11.0.0 Build 11600, Android.

## Confirmed from official n-Track sources

1. n-Track Studio 11's official changelog lists:
   - an AI agent sidebar that can perform tasks on the current song;
   - a Console window that interacts with n-Track via JavaScript scripts.
   Source: https://db2.ntrack.com/changelog.php

2. n-Track's official Studio 11 product page demonstrates the in-app assistant calling these operations:
   - `song_describe`
   - `plugin_listAvailable`
   - `run_script`
   - `midi_listNotes`
   The example script excerpt includes `track.add({name:'Bass', type:'midi'})` and a transaction-like `song.beginEdit(...)` call.
   Source: https://download.ntrack.com/digital-audio-workstation.php

3. The official Android manual documents instrument/MIDI tracks, MIDI import, Piano Roll editing, and editing note velocity and other MIDI events.
   Source: https://www.ntrack.com/help/manual.html?platform=android

## Platform evidence and exact-build caveat

The official n-Track Studio 11 product page labels the AI Assistant as a Suite/Suite+ feature but does not list Android in a platform-compatibility statement for the assistant. The same page explicitly lists Windows x64/Arm64 and iOS 13+ for AI MixSplit; that platform list is for MixSplit, not proof of the AI Assistant's platform support. The official page demonstrates JavaScript automation commands, but does not say those commands are exposed on Android. Source: https://db2.ntrack.com/

The official support page currently identifies v11.0.0 Build 11609 as the latest version. The user's installed build is 11600, so exact-build testing should be repeated on 11609 if the Android update is available. Source: https://db2.ntrack.com/support.php

## Not yet established

- Whether the JavaScript Console and AI Assistant are included/enabled in Android at all; the public documentation does not confirm this, and the product-page AI Assistant example is not labelled Android-specific.
- Whether build 11609 (the version currently identified as latest on the support page) changes Android feature availability compared with the user's build 11600.
- Whether the public product-page JavaScript API examples are supported on Android or are desktop-only.
- The complete supported MIDI API for creating parts and writing note events (including timing, duration, velocity, channel and part placement).
- A supported way for a third-party AAMP component to register a persistent in-app `AI ARRANGE` button/command inside n-Track Android.
- Whether an external extension/plugin SDK exists for this purpose.

The public product-page excerpt is evidence that n-Track has an internal JavaScript automation layer, but it is not a complete API reference and does not prove Android availability.

## Engineering decision

Do not ship a guessed JavaScript script and do not claim native integration until the exact Android build has been tested. Do not assume undocumented globals or methods such as MIDI note insertion APIs.

The next safe step is to obtain vendor confirmation or an official API reference for the exact Android build, then implement a minimal proof of concept:
1. inspect the active song and selected vocal track read-only;
2. add one MIDI track using the supported API;
3. create a short test MIDI part with documented note-write methods;
4. verify it appears as an editable Piano Roll part in the same Android project;
5. confirm undo/backup behavior before expanding to multi-instrument arrangements.

## Acceptance criteria

- `AI ARRANGE` is launched from inside n-Track Android.
- It operates on the currently open project without exporting to a separate producer app.
- It inserts separate native MIDI instrument tracks with editable notes and velocities.
- The original vocal remains unchanged.
- The exact target Android build passes a real-device test.

## User requirement

The user explicitly rejected a separate web producer UI. n-Track Studio Android must remain the sole DAW/workspace. MIDI handoff files may be used only as a temporary diagnostic bridge, not as the final product.
