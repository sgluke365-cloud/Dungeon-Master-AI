# Local Dungeon Master

A solo tabletop RPG run by an AI Dungeon Master on your own Mac. It doesn't use the internet or need an account, and it costs nothing per turn.

You can play it two ways:

- **In your browser** (`python3 dm.py --web`) with simple, moody visuals: a silhouette landscape that changes with the place, time of day and weather, a map of your journey, a d20 you can watch roll, and your character card.
- **In Terminal** (`python3 dm.py`), as pure text.

## Setup (once)

1. Install Ollama from https://ollama.com/download (or `brew install ollama`) and open it.
2. In Terminal, from this folder:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
   This checks how much memory your Mac has, downloads a suitable model (about 3 to 18 GB), and builds the `dungeon-master` model.
3. Play: double-click **Play Dungeon Master** in this folder. It opens the game in your browser.

   Or from Terminal:
   ```bash
   python3 dm.py --web     # in your browser
   python3 dm.py           # in Terminal
   ```

## Double-click to play

**Play Dungeon Master** (`Play Dungeon Master.command`) does everything for you. It starts Ollama if it isn't running, builds the AI model the first time (it asks first, because that's a big download), and opens the game in your browser. A small Terminal window opens alongside to show what's happening. Leave it open while you play.

To stop, click **Quit** in the game. Closing the Terminal window also stops it, and the game saves after every turn either way.

**The first time only**, macOS blocks it because it came from a download. Click **Done**, then open **System Settings → Privacy & Security**, scroll down to Security, click **Open Anyway** next to "Play Dungeon Master", and enter your login password. After that it opens with a double-click.

For a shortcut, hold **Option+Command** and drag the file to your Desktop. That makes an alias you can double-click from there.

Needs Python 3.9+ (already on your Mac if you have the Xcode Command Line Tools). No `pip install` needed.

## Playing in the browser

Double-click **Play Dungeon Master**, or run `python3 dm.py --web`. Either starts a small server and opens http://127.0.0.1:8765 in your browser. Only your Mac can open it. Leave the Terminal window open while you play. To stop, click **Quit**, or press **Ctrl+C** in Terminal.

- Type what your character does and press **Enter**.
- When the DM calls for a roll, a **Roll the dice** bar appears. Press **Enter** or click it.
- **Undo** takes back your last turn. **Retry** has the DM rewrite its last reply, with the same dice.
- **Save** makes a save point you can come back to (see below).
- **Leave** saves and goes back to the title screen, where you can start a new tale or continue an old one.

### How a story ends

When you create a character, choose how long the tale is:

- **Short story**: one evening, about 30 turns.
- **Campaign**: several evenings, about 100 turns.
- **Endless**: no set ending, as long as you like (how every story worked before 1.7.0).

The DM paces the story in three acts and a finale, and **The tale** in the sidebar shows where you are. The first quest is the **main quest**, marked ★ in your journal. Finish it near the end and the story comes to its ending; finish it early and a bigger threat turns up behind it.

The DM's last reply is the final scene and a short epilogue. Then the ending screen shows how it went (**Victory**, **Defeat** or **A bittersweet ending**) with your final numbers. From there you can **keep playing** (the story carries on with no set length), **go back to a save point**, or start a **new adventure**. If the DM runs long, the game makes sure the story ends by about one and a half times its length.

Want it to end sooner? Click **Bring the story to its end** under The tale, and the DM heads for the finale over the next few turns. This is also how you finish an endless story, or one from an older version.

**Hardcore** (a box when you create a character): there's no Undo, and when your health hits 0 you roll a death saving throw. Roll 10 or more on a d20 and you cling to life with 1 HP; roll less and your character dies and the story ends. Retry is off while your life is on the line. Save points still work, if you made one.

### Saving

The game saves itself after every turn, so **Continue a tale** on the title screen always picks up where you stopped.

**Save points** let you go back to an earlier moment, such as just before a risky fight:

- Click **Save** under the text box, give the save point a name (or keep the suggested one, like "Mill Gate, turn 12") and press **Enter**.
- To go back, click **Save** and choose **Go back** next to a save point. On the title screen, click **N save points** under an adventure to see its save points.
- Going back never loses anything: where you were becomes a save point too, marked *automatic*, so you can return to it.
- Click **×** next to a save point to delete it.

Save points are kept in `saves/points/`, one folder per adventure.

**Deleting an adventure:** on the title screen, click **×** next to it, then **Delete**. Its save points go with it. Changed your mind? Click **Undo** in the message that appears. Deleted adventures are kept in `saves/deleted/`, so you can still bring one back later: move its `.json` file back into `saves`, and its folder in `saves/deleted/points` (if it has one) back into `saves/points`. To get rid of them for good, delete the `saves/deleted` folder. In Terminal, choose **d) Delete an adventure** in the list of saved adventures.

### How the pictures work

As it narrates, the local model also writes a few hidden words like `[SCENE forest night rain]`. The page turns those into a picture straight away, with no image model and no waiting. There are 17 kinds of place:

tavern · room · cave · dungeon · temple · castle · ruins · town · city · ship · sea · lake · swamp · desert · mountains · forest · plains

Each can be at dawn, day, dusk or night, in clear weather, rain, snow, fog or storm. The mood (calm, tense, danger, mystery or wonder) tints the picture. If the model forgets the scene words, the engine guesses them from the place name and the story text. "Thornwood" becomes a forest and "Ravenhold" a castle.

The pictures are deliberately simple silhouettes of the place alone, with no characters in them, so most of the detail is still yours to imagine. Each place is drawn from its name, so it looks the same every time you come back.

Opening `ui.html` directly (double-click it) shows a **preview** with sample scenes, so you can see the look without the game running.

## Voice: narration and listening

The Dungeon Master can read the story aloud, and listen when you say what you do. Both run on your Mac: nothing you say leaves it.

### Narration

The Dungeon Master can read the story aloud using [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), a natural-sounding voice model that runs on your Mac. Each character who speaks gets their own voice, and keeps it for the whole story.

**Setting it up (once):** the first time you double-click **Play Dungeon Master**, it asks whether to set up the voice. Or run this from the game folder:
```bash
./setup-voice.sh              # narration and listening
./setup-voice.sh narration    # only narration
./setup-voice.sh listening    # only listening
```
It makes a private Python just for the voice (in `voice/`, using `uv`) and downloads the models: about 1 GB for both (narration about 500 MB, listening about 500 MB). No admin password is needed. Running it again skips what's already there. To remove it all, delete the `voice` folder.

**In the game:** click **Voice** under the text box to turn narration on or off, pick the narrator's voice, change the speed, or see which voice each character has. Hover over any DM message and click the speaker icon to hear it again. Press **Escape** to stop reading.

**The text follows the voice.** With narration on, each sentence appears when the voice reaches it, and the sentence being read is highlighted. News from the reply (damage, a new quest, a roll to make) shows up once the voice has read that far. Press **Escape** to show the rest at once, or turn narration off to see each reply straight away.

Narration works in the browser version only.

Kokoro has 28 English voices. It can't copy a particular person's voice. When a story has more characters than voices, it blends two voices into a new one.

### Listening

Click the **microphone** next to the text box and say what you do, like "I ask Hobb about the old mill". It stops listening when you pause, writes down what you said and sends it. Click the microphone again to stop early.

- **Rolling:** when a roll is waiting, just say "roll" or "roll the dice".
- **Hands-free:** in the **Voice** menu, turn on *Hands-free*. Once the DM has finished (and finished reading aloud), it starts listening by itself, so you can play without touching the keyboard.
- **Check before sending:** turn off *Send what I say right away* in the Voice menu, and what you said goes into the text box for you to fix first.
- Press **Escape**, or start typing, to stop listening.

Speech recognition is [Parakeet](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2) (English), run by sherpa-onnx. It can mishear made-up names, so the game puts the story's own names back ("Cobb" becomes "Hobb").

**The first time**, the browser asks to use the microphone: click **Allow**. macOS may also ask whether your browser can use the microphone. If the mic says it isn't allowed, open **System Settings → Privacy & Security → Microphone** and switch your browser on, then reload the game.

Listening works in the browser version only. Use a headset if the DM's narration is loud, or turn on Hands-free, which only listens once the reading has stopped.

## Playing in Terminal

Type what your character does or says: `I search the altar` or `"Who sent you?"`. When the DM asks for a roll, press **Enter** and real dice are rolled.

| Command | What it does |
|---|---|
| `/sheet` | character sheet |
| `/inv` | inventory and gold |
| `/quests` | quest journal |
| `/recap` | the story so far |
| `/attack goblin` | attack straight away |
| `/roll 2d6+1` | roll any dice |
| `/undo` | take back your last turn |
| `/retry` | have the DM rewrite its last reply (same dice) |
| `/save` | make a save point; `/save Before the ogre` names it (the game also saves after every turn) |
| `/points` | list save points and go back to one |
| `/end` | have the DM bring the story to its ending soon |
| `/quit` | save and exit (Ctrl+D works too) |

Press **Ctrl+C** while the DM is talking to stop that reply.

Saved games and save points live in `saves/` and work in both versions.

## Choosing a model

`setup.sh` picks one for you:

| Your Mac's memory | Model | Download |
|---|---|---|
| 8 GB | `qwen3.5:4b` | ~3.4 GB |
| 16 to 24 GB | `gemma4:12b` | ~8 GB |
| 32 GB+ | `gemma4:26b` | ~16 to 19 GB |

To try another, rebuild with it (`./setup.sh gemma4:31b`), or skip the custom model with `python3 dm.py --web --model llama3.1:8b`. Bigger models tell better stories and follow the rules more reliably. Smaller ones reply faster.

With 24 GB+ of memory, give the DM a longer memory: `--ctx 16384`.

## How it works

- `Modelfile` builds your `dungeon-master` model: an open model with a DM personality.
- `dm.py` is the game engine. It does the things models are bad at: real dice, the character sheet, HP, XP and level-ups, inventory, quests, saving, and summarising the story once it outgrows the model's memory.
- `web.py` serves the browser screen and streams the DM's words to it as they're written.
- `ui.html` is the browser screen: the scene painter, map, dice, character card and narration player.
- `voice.py` turns text into speech with Kokoro, and `listen.py` turns your speech into text with Parakeet. Both run in their own Python (`voice/env`), made by `setup-voice.sh`.

The DM controls the game with hidden tags: `[HP -5]`, `[ITEM + Silver dagger]`, `[CHECK DEX DC12 sneak past the guard]`, `[ATTACK AC13 goblin]`, `[SCENE cave]`. The engine strips them out, applies them, and shows you the result. Your rolls happen in the engine, so the dice can't fudge. Monster rolls come from a "dice tray" of real random numbers the engine hands the DM every turn.

## Versions

Run `python3 dm.py --version` to see which version you have. It also shows when the game starts, and under the title in the browser. `CHANGELOG.md` lists what changed in each version.

Each release comes as `local-dungeon-master-vX.Y.Z.zip`. Keep the old zips if you might want to go back. The folder also has a git history with a tag per version:

```bash
git tag                 # list the versions
git checkout v1.1.0     # switch to an older version (your saves are left alone)
git checkout main       # back to the latest
```

To make a release yourself: raise `__version__` in `dm.py`, add an entry to `CHANGELOG.md`, then run `./release.sh`.

## Quick mode

To just chat with the DM, without the engine:
```bash
ollama run dungeon-master
```

## Troubleshooting

- **"Can't reach Ollama"**: open the Ollama app, or run `ollama serve` in another Terminal tab.
- **"doesn't have the 'dungeon-master' model"**: run `./setup.sh`.
- **The DM forgets to ask for rolls, or the picture doesn't match**: try Retry, or use a bigger model.
- **Slow replies**: the first reply loads the model (10 to 30 s). After that it should be quick.
- **The microphone doesn't work**: allow it for the page in the browser (the icon by the address bar), and for your browser in System Settings → Privacy & Security → Microphone. Then reload the game.
- **The browser didn't open**: go to http://127.0.0.1:8765 yourself. If that port is busy, the Terminal window shows the address it used instead.
