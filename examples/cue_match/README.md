# Two edits, one runtime

[Listen to the copied track](Listen.mp4) · [Measurements](results.json) · [Try the experiment](cue_check.py)

At **4.00 s** the vehicle cuts to a close-up. The first tone arrives half a second later. At **8.00 s** the next tone lines up with the wide shot. Moving the entire track by half a second would fix one cue and break the other.

![Comparison at frame 102 and measured cue times](Cue-check.jpg)

## Reproduce locally

Save `cue_check.py`, `timeline.py`, `Trackstarr-LICENSE.txt` and `Twin-Jet.mp4` together. Use Python 3.9+, FFmpeg with libx264 and ffprobe on your PATH. No Python packages or network access are needed.

```sh
python3 -B cue_check.py
```

For the individual MOV files, pass `--keep sample-media` with a new directory name. Original inputs are left intact. The default run creates and removes its own temporary folder.

| Audio source | Video metadata comparison | First cue after copy | Second cue after copy |
| --- | --- | --- | --- |
| Target itself | Matches | On time | On time |
| Lower resolution, same edit | Matches | On time | On time |
| Lower resolution, different edit | Matches | 12 frames late | On time |

## What was measured

All three 24 fps files start at zero, end at 12 seconds and contain 288 frames. The alternate cut holds the last frame of the first shot for 12 extra frames, then shortens the second shot by 12 frames at its end. Each donor has two synthetic tones aligned to its own picture. The script remuxes the target video with each donor's unmodified PCM track and decodes each output to measure the two picture cuts and both tone onsets. `Listen.mp4` is an AAC listening copy of the last case. The numeric results use the PCM copies.

This isolates the [documented shortcut](https://github.com/MarcedForLife/trackstarr/blob/64c5bc8a7ba00e16fa15f6c23a2f98212c89f664/src/trackstarr/alignment.py#L209-L229) used in the [audio sourcing branch](https://github.com/MarcedForLife/trackstarr/blob/64c5bc8a7ba00e16fa15f6c23a2f98212c89f664/src/trackstarr/audio_sources.py#L186-L188). The test exercises that metadata comparison on real ffprobe output and performs the stream copy with FFmpeg. It does not run the full app or its separate picture matcher. The cut threshold and tone detector are specific to this fixture.

## Sources

The clip is an original, AI-assisted 3D illustration. All audio is synthetic. No media library is needed. The AI-assisted test was built for [Trackstarr #7](https://github.com/MarcedForLife/trackstarr/issues/7).

`timeline.py` reproduces the following MIT-licensed excerpts from [revision 64c5bc8a](https://github.com/MarcedForLife/trackstarr/tree/64c5bc8a7ba00e16fa15f6c23a2f98212c89f664/src/trackstarr), with local import wiring and postponed annotations. [Original copyright and license](Trackstarr-LICENSE.txt).

- `alignment.py` — `SAME_TIMELINE_SECONDS`, `main_video` and `same_timeline`
- `media.py` — `has_disposition` and `is_cover_art`
- `policy.py` — `IMAGE_CODECS`
- `executor.py` — `_timestamp` and `stream_end`
