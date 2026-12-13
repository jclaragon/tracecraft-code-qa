# Ren • Two-handed backhand

[**Watch the 8-second MP4**](./Ren-review.mp4?raw=1) · [Frame timing](./timing.json) · [Measurements](./measurements.json)

![Contact at frame 27, front, side, back and overhead](./four-views.jpg)

Watch the top hand during the change of direction. The video starts at full speed, then shows the same swing from four angles at half speed and ends with a close-up of the grip.

I built Ren from scratch with AI-assisted scripting. The character has a segmented, vertex-colored mesh, a 52-joint skeleton with articulated fingers and a 46-frame procedural swing. This study uses original geometry and motion. It tests prop control before production skinning and mocap cleanup.

The racket is a separate review prop attached to `RacketGrip` under the right hand. In glTF, the socket starts at the butt and +Y runs along the 27 cm handle. The left hand targets a second point on the same axis. The ball marks contact at frame 27, counting from zero.

I played the exported GLB back in Three.js and measured the grip anchors and foot joints at 721 points. Maximum left-hand anchor error was 0.12 mm. I then reopened the file in Blender and checked the string center at all 46 frames. Surface clearance still needs visual inspection on a finished character.
