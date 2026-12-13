"""Isolated MIT-licensed probe comparison from MarcedForLife/trackstarr.
Revision 64c5bc8a7ba00e16fa15f6c23a2f98212c89f664. See Trackstarr-LICENSE.txt.
Only the functions listed in the adjacent README are reproduced.
No application setup, file processing, discovery or network calls.
"""
from __future__ import annotations
import math
from types import SimpleNamespace

IMAGE_CODECS = frozenset({"mjpeg", "png", "gif", "bmp", "webp", "tiff"})
SAME_TIMELINE_SECONDS = 0.05


def has_disposition(stream: dict, *flags: str) -> bool:
    disposition = stream.get("disposition") or {}
    return any(disposition.get(flag) for flag in flags)


def is_cover_art(stream: dict) -> bool:
    """Embedded artwork, which players otherwise read as a second video track."""
    return has_disposition(stream, "attached_pic") or (stream.get("codec_name") in IMAGE_CODECS)


def _timestamp(value) -> float:
    """Invalid measurements must not pass comparisons through NaN arithmetic."""
    try:
        timestamp = float(value)
    except (TypeError, ValueError, OverflowError) as err:
        raise ValueError("invalid media timestamp") from err
    if not math.isfinite(timestamp):
        raise ValueError("invalid media timestamp")
    return timestamp


def stream_end(stream: dict) -> float:
    """End on the container timeline, including Matroska's per-track duration."""
    if stream.get("duration") is not None:
        return _timestamp(
            _timestamp(stream.get("start_time", 0)) + _timestamp(stream["duration"])
        )
    for key, value in (stream.get("tags") or {}).items():
        if key.upper() == "DURATION":
            hours, minutes, seconds = str(value).split(":")
            return _timestamp(int(hours) * 3600 + int(minutes) * 60 + _timestamp(seconds))
    raise ValueError("cannot verify source audio end time")


executor = SimpleNamespace(stream_end=stream_end)


def main_video(info: dict) -> dict | None:
    """The first video stream that is not cover art."""
    return next(
        (
            stream
            for stream in info.get("streams") or []
            if stream.get("codec_type") == "video" and not is_cover_art(stream)
        ),
        None,
    )


def same_timeline(target: dict, source: dict) -> bool:
    """Whether two probes' main videos start and end together at one frame
    rate, which lets audio move across unmeasured.

    A programme shifted inside an unchanged running time passes, a known
    limit of the shortcut.
    """
    first, second = main_video(target), main_video(source)
    if first is None or second is None:
        return False
    if (first.get("r_frame_rate") or "") != (second.get("r_frame_rate") or ""):
        return False
    try:
        starts = [float(stream.get("start_time") or 0) for stream in (first, second)]
        ends = [executor.stream_end(stream) for stream in (first, second)]
    except ValueError:
        return False
    return (
        abs(starts[0] - starts[1]) <= SAME_TIMELINE_SECONDS
        and abs(ends[0] - ends[1]) <= SAME_TIMELINE_SECONDS
    )
