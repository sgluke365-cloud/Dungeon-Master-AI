# Changelog

Every version of Local Dungeon Master, newest first.

Versions are MAJOR.MINOR.PATCH. PATCH is for bug fixes and small tweaks. MINOR adds features, and your saves keep working. MAJOR means something works differently (such as the save format, or how you start the game), and the notes say what to do.

To see which version you have, run `python3 dm.py --version`.

## [1.8.1] - 2026-12-06

### Changed
- The scene picture now shows only the place. The small figure of your character holding a lantern, and the glow around it, are no longer drawn, in the game and on the title screen.

## [1.8.0] - 2026-12-06

### Added
- Delete an adventure. On the title screen, click × next to it and confirm with Delete; its save points go too. Undo brings it straight back.
- Deleted adventures are kept in `saves/deleted/` rather than destroyed, so one can still be brought back later by moving it back into `saves`.
- In Terminal, "d) Delete an adventure" in the list of saved adventures, with the same safety net.
- Messages at the bottom of the screen can now carry a button (used for Undo).

## [1.7.1] - 2026-12-05

### Fixed
- The game's own lines were shown and read aloud when the DM model copied them into its story, like "(Engine) 2d6 roll: rolled 5 + 3 = 8 vs DC 10 -> FAILURE". They are now hidden from the text and the narration.
- Notes the model wrote in square brackets that aren't game tags, like "[DEX SAVE DC 13 against the Frost Bolt]", were shown and read aloud. They are now hidden. If the note asks for a roll (an ability and a DC, or an attack against an AC), it becomes a real roll you can make with Enter or by saying "roll".
- The model no longer sees those lines in its own earlier replies, so it is less likely to keep writing them.

### Changed
- The DM's instructions now say not to write roll results or other notes in brackets, and that quests are goals that take several scenes, not single steps like "Reach the altar".

## [1.7.0] - 2026-12-05

### Added
- Real endings. When you create a character, choose the length of the tale: Short story (about 30 turns), Campaign (about 100 turns) or Endless. The DM paces the story in three acts and a finale, and ends it with a final scene and an epilogue.
- The ending screen: Victory, Defeat, A bittersweet ending or Fallen, with your final turns, level, quests, places, gold and experience. Keep playing, go back to a save point, or start a new adventure.
- The main quest: the story's first quest, marked ★ in the journal. Finishing it near the end brings the ending; finishing it early reveals a bigger threat.
- "The tale" in the sidebar shows the act and how far the story has come.
- "Bring the story to its end" (`/end` in Terminal) sends the DM to the finale, for any story, endless ones included.
- Hardcore mode: no Undo, and at 0 HP a death saving throw (d20, 10 or more to live). Fail it and your character dies and the story ends.
- The title screen marks finished adventures (Victory, Fallen and so on).
- In Terminal, the new length and hardcore questions, the story's progress on the status line, and a THE END screen.

### Changed
- The game makes sure a story with a length ends by about one and a half times that length, even if the DM forgets.
- Stories from older versions open as Endless, unchanged.

## [1.6.0] - 2026-12-05

### Added
- Save points. Click **Save** under the text box to keep the adventure as it is now, with a name. Go back to any save point from the same menu, or from the title screen (click "N save points" under an adventure). Going back keeps where you were as an automatic save point, so nothing is lost. Save points can be deleted with ×.
- In Terminal, `/save` makes a save point (`/save Before the ogre` names it) and `/points` lists them and goes back to one.

### Changed
- With narration on, the DM's text appears a sentence at a time as the voice reads it, and the sentence being read is highlighted. Press Escape to show the rest at once. Without narration, text appears straight away as before.
- News from a reply (damage, items, a new quest, the place, the roll prompt) appears once the voice has read that far.
- Reading an old message aloud highlights each sentence as it's read.
- Undo and Leave now stop the reading.

## [1.5.0] - 2026-12-04

### Added
- Listening: click the microphone next to the text box and say what you do instead of typing it. It stops when you pause, writes down what you said, and sends it. Speech recognition (Parakeet, through sherpa-onnx) runs on your Mac, so your voice never leaves it.
- Say "roll" or "roll the dice" when a roll is waiting.
- Hands-free mode (in the Voice menu): once the DM has finished writing and reading aloud, the game starts listening by itself.
- "Send what I say right away" switch (in the Voice menu). Turn it off to check and fix what was heard in the text box first.
- Misheard story names are put back: if the DM's innkeeper is Hobb and you're heard saying "Cobb", the game sends "Hobb".
- `setup-voice.sh` now sets up listening too (about 500 MB more). Run `./setup-voice.sh listening` to add only listening, or `./setup-voice.sh narration` for only narration. Running it again skips what's already there.
- `Play Dungeon Master` offers listening once if you already have narration.

### Changed
- The voice setup message now names the exact command to run.

## [1.4.0] - 2026-12-04

### Added
- Narration: the Dungeon Master reads the story aloud with Kokoro, a natural-sounding voice model that runs on your Mac. Speaking starts while the DM is still writing.
- Every character who speaks gets their own voice, kept for the whole story. The DM marks who is talking with a `[VOICE Name man]` tag. When it forgets, the game works out the speaker from nearby names, or lets the narrator read the line.
- Voice menu in the game: turn narration on or off, choose the narrator from Kokoro's 28 English voices, change the speed, and see which voice each character has.
- A speaker button on every DM message reads it aloud again. Press Escape to stop reading.
- `setup-voice.sh` sets up narration once (its own Python and the Kokoro model, about 500 MB). `Play Dungeon Master` offers to run it the first time.

### Changed
- Starting a new action stops the narration of the previous one.

## [1.3.0] - 2026-12-04

### Added
- `Play Dungeon Master.command`: double-click it to play, no typing in Terminal. It starts Ollama if needed, builds the AI model the first time, and opens the game in your browser. If the game is already running, it just opens it.
- Quit button, in the game and on the title screen. It saves and closes the game.

### Fixed
- `release.sh` now works with the bash that comes with macOS.

## [1.2.0] - 2026-11-29

### Added
- Version number, shown when the game starts in Terminal and on the browser title screen.
- `python3 dm.py --version` prints the version.
- Saved games record which version of the game last saved them (`app_version`).
- This changelog.
- Git history in the game folder, with a tag for each release (`git tag` lists them).
- `release.sh`, which checks the version and changelog, commits, tags, and builds `local-dungeon-master-vX.Y.Z.zip`.
- `CLAUDE.md`, with the versioning rule for anyone (or any Claude) updating the game.

## [1.1.0] - 2026-11-25

### Added
- Browser version: `python3 dm.py --web`.
- Silhouette scenes for 17 kinds of place, each at dawn, day, dusk or night, with rain, snow, fog or storm, tinted by mood.
- `[SCENE ...]` tag for the DM, with a fallback that guesses the scene from the place name and story.
- Map of the places you've visited, a rolling d20, a character card, and Undo and Retry buttons.
- Title screen with saved games and character creation.
- Preview mode: open `ui.html` on its own to see sample scenes.

## [1.0.0] - 2026-11-25

### Added
- First release: a solo tabletop RPG in Terminal, run by a local Ollama model.
- `Modelfile` and `setup.sh` to build the `dungeon-master` model to suit your Mac's memory.
- Real dice, character creation (four classes), HP, XP and levels, inventory, gold and quests.
- Autosave, `/undo`, `/retry`, and story summaries so long campaigns fit the model's memory.

The files for 1.0.0 were not kept, so the git history starts at 1.1.0.
