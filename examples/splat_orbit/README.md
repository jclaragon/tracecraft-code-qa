# Splatter preview study

[Six-second orbit, MP4](preview.mp4)  ·  [Top view](preview_top.jpg)  ·  [Corner view](preview_angle.jpg)  ·  [Frame measurements](measurements.json)

![Studio viewed from the corner](preview_angle.jpg)

An independent, AI-assisted proposal sample for the two Auki preview bounties. The scene is an original synthetic studio of 300,000 Gaussians. It contains no customer or capture data. The CPU prototype reads the 32-byte records of a completed `.splat` file, projects the three rotated axes of each Gaussian into the camera and alpha-composites them in depth order. It uses the stored colour, so view-dependent lighting is outside this preview.

## Can the camera see the scene?

A successful encode can still produce six seconds of empty background. For the [reported +X case](https://github.com/aukilabs/splatter-server/pull/16#issuecomment-6914979092), the [rotation in develop](https://github.com/aukilabs/splatter-server/blob/866d1243db8769000ce8ee715b1d8c2a6a1d2d57/splat_transform_math.py) maps a +X up vector in the input PLY to −Y in the exported frame. The test represents this same room three ways, with +X, +Z and −Y up. Each view is recomputed using its own declared axis. Both stills agree across coordinate systems to within 0.002 mean absolute RGB levels out of 255 before encoding. Intentionally reversing the final vertical axis raised the top-view error to 23.68.

![Overhead layout of the studio](preview_top.jpg)

## Decoded result

- The 35° orbit advances 2° per frame, with a constant radius and the centroid as target. The next frame after 358° is the beginning of the clip.
- H.264, 1280 × 720, 30 fps, YUV 4:2:0, with the MP4 index before the video payload.
- All 180 decoded frames were unique. At least 11.62% of sampled pixels differed substantially from the background in each frame. This fixture uses a grid spacing of four pixels and an RGB absolute difference sum above 48. The smallest sampled frame margin was 51 pixels.
- Blank and frozen controls failed the checks. The reader rejected zero-length, truncated, nonfinite, invalid-rotation and fully transparent samples.

## Scope

This tests a standalone renderer against a controlled fixture. A real trained scan, the deployed container, Rust uploads and the final progress event still require integration testing. The vertical axis is explicit. It should come from the domain convention or configuration for each deployment. The pixel thresholds above apply to this particular fixture.
