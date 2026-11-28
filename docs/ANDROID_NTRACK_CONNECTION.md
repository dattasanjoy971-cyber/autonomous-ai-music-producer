# Android connection guide: AI Producer → n-Track Studio

This is the supported connection path for the current release. It uses standard MIDI files; it does not install code inside n-Track or add an in-app AI button.

## 1. Prepare the vocal
- In n-Track, export or share the lead vocal as WAV when possible.
- Use a dry vocal with as little reverb/delay as practical.
- Keep the original n-Track project unchanged as a backup.

## 2. Generate the arrangement
- Open the hosted AI Producer Studio in Android Chrome.
- Enter the private Studio access token supplied by the deployment owner.
- Select the vocal WAV, choose the instrument roles and enter a production direction.
- Wait until the status says the production package is ready, then download the ZIP.

The upload endpoint accepts WAV, MP3, M4A, FLAC and OGG files up to 35 MB. The original uploaded vocal is deleted by the worker after processing. The AI director receives extracted timing/pitch features and arrangement preferences rather than the raw vocal audio.

## 3. Extract the MIDI files on Android
- Open the downloaded ZIP in Files / My Files.
- Extract it to a folder.
- Open `ntrack-import/`.
- Use `00-full-arrangement.mid` to import all generated MIDI tracks together, or choose the numbered per-instrument `.mid` files to import tracks individually.
- Keep `ntrack-midi-manifest.json` as a track/file reference.

## 4. Import into n-Track Studio
- Open the n-Track song that contains your original vocal.
- Tap the Add Track / add-track icon and choose the file-import option (the label can vary by app version).
- Select the `.mid` file from the extracted folder. n-Track's Android guide lists MIDI (.mid) among supported imported track formats.
- Repeat for individual MIDI files if you prefer one-at-a-time import.

## 5. Edit and assign sounds
- Double-tap an imported MIDI part to open Piano Roll.
- Edit note pitch, start time, length and velocity. Use the track/instrument browser to select the sound you want.
- If you imported the full arrangement, use track mode to edit the selected track; Song mode can display notes from all MIDI tracks while still editing the selected track.
- Save a new copy of the n-Track project before making major changes.

## Important limits
- This is file-based handoff, not live app-to-app control. GitHub stores the source code; it does not connect to n-Track at runtime.
- No n-Track Android plugin/SDK integration or native AI Arrange button has been implemented or verified.
- The MIDI contains editable note events and instrument/program hints. The sound depends on the instruments available in your n-Track installation and the sounds you assign.
- The web studio is an early private beta: in-memory job status can be lost if the server restarts, and the service is not automatically deployed by merging code.
- Keep the Studio token private. The OpenAI API key must remain a server-side secret and API usage may incur separate charges.
