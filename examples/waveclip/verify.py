"""Offline WaveClip tests. Supply a new directory with --demo to keep the generated trace."""
import argparse
import bisect
import math
import random
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

HZ = 48000
ROOT = Path(__file__).resolve().parent
HARNESS = r"""
namespace eval waveclip {variable libraryOnly 1}
source [lindex $argv 0]
lassign [lrange $argv 1 end] left right scale mode
namespace eval gtkwave {}
proc gtkwave::getBaselineMarker {} {return $::left}
proc gtkwave::getMarker {} {return $::right}
proc gtkwave::getTimeDimension {} {return $::scale}
proc gtkwave::signalChangeList {args} {
    if {[llength $args]!=6} {error "expected an implicit highlighted trace"}
    lassign $args x a y b z limit
    if {$x ne "-start_time" || $y ne "-end_time" || $z ne "-max" ||
        $a != min($::left,$::right) || $b != max($::left,$::right) ||
        $limit != 100001} {error "bad marker range or event cap"}
    set fp [open changes.txt r]
    set rows [read $fp]
    close $fp
    return $rows
}
::waveclip::capture clip.wav $mode
"""
UNITS = {"m": 1000, "u": 10**6, "n": 10**9, "p": 10**12, "f": 10**15, "a": 10**18}


def oracle(changes, left, right, dim, mode):
    """Independent sample-grid implementation. Hold the latest value at each sample."""
    a, b = sorted([left, right])
    stamps = [t * HZ for t, _ in changes]
    words = [w.replace("0b", "").replace("%", "") for _, w in changes]
    vals = []
    for instant in range(a * HZ, b * HZ, UNITS[dim]):
        q = bisect.bisect_right(stamps, instant) - 1
        assert q >= 0
        bits = words[q]
        n = int(bits.ljust(16, "0"), 2)
        if mode == "unsigned":
            n -= 32768
        elif n >= 32768:
            n -= 65536
        vals.append(n)
    return vals


def trial(folder, data, a, b, dim="u", mode="signed", reject=False, keep=False):
    with tempfile.TemporaryDirectory(dir=folder) as work:
        root = Path(work)
        (root / "host.tcl").write_text(HARNESS)
        (root / "changes.txt").write_text("".join(f"{t} {s}\n" for t, s in data))
        wav = root / "clip.wav"
        if keep:
            wav.write_bytes(b"preserve")
        result = subprocess.run(["tclsh", "host.tcl", str(ROOT / "WaveClip.tcl"), str(a),
                                 str(b), dim, mode], cwd=root, capture_output=True, timeout=12)
        if keep:
            assert result.returncode and wav.read_bytes() == b"preserve"
            return 0
        if reject:
            assert result.returncode and not wav.exists(), result.stdout
            return 0
        assert not result.returncode, result.stderr
        expected = oracle(data, a, b, dim, mode)
        with wave.open(str(wav), "rb") as f:
            assert (f.getnchannels(), f.getframerate(), f.getsampwidth()) == (1, HZ, 2)
            assert len(expected) == f.getnframes()
            assert f.readframes(len(expected)) == struct.pack(f"<{len(expected)}h", *expected)
        blob = wav.read_bytes()
        assert len(blob) == 44 + 2*len(expected)
        assert int.from_bytes(blob[4:8],"little") == len(blob)-8
        return blob


def run_tests(work):
    rng = random.Random(478)
    accepted = frames = 0
    for width in range(8, 17):
        for dim, units in UNITS.items():
            for mode in ("signed", "unsigned"):
                # Large absolute times expose float rounding at the marker boundary.
                a = 4_200_000_000_000_000
                span = units // 200
                b = a + span
                t = [a-5, a+span//4, a+span//2, a+span//2, a+3*span//4]
                values = [0, 2**(width-1), rng.randrange(2**width), 2**(width-1)-1, 2**width-1]
                data = [(i, ("0b%" if j%2 else "0b")+format(x, f"0{width}b"))
                        for j,(i,x) in enumerate(zip(t, values))]
                data.append((b, "0bxxxxxxxx"))
                raw = trial(work, data, b, a, dim, mode)
                accepted += 1
                frames += (len(raw)-44)//2
    good = [(0, "0b00000000")]
    bad = [
        (good, 0, 0), (good, -1, 100), (good, 0, 3_000_001), ([], 10, 20),
        ([(5, "0b11111111")], 0, 200), ([(0, "0b101")], 0, 1000),
        ([(0, "0b000x0000")], 0, 100), ([(0, "0bzzzzzzzz")], 0, 100),
        ([(0, "0xFF")], 0, 100), (good + [(10, "0b000000001")], 0, 500),
        ([(1, "0b00000000"), (0, "0b00000000")], 1, 300),
        (good * 100001, 0, 300),
    ]
    for records, a, b in bad:
        trial(work, records, a, b, reject=True)
    trial(work, good, 0, 500, keep=True)
    print(f"{accepted} valid clips / {frames} PCM frames / {len(bad)} invalid selections / 1 existing file preserved")


def demo(folder):
    # 12-bit centered signed DAC. The two outer pads are outside the markers.
    a, b = 100000, 1300000
    events = [(0, "0b000000000000")]
    for i in range(24000):
        t = i / 20000
        k = i // 6000
        frequency = (293.6648, 369.9944, 440, 587.3295)[k]
        u = (i % 6000) / 20000
        fade = min(1.0, u*180, (0.3-u)*60)*math.exp(-4*u)
        y = (math.sin(2*math.pi*frequency*u)+0.17*math.sin(4*math.pi*frequency*u))
        word = "0b"+format(round(820*y*fade) & 4095, "012b")
        if word != events[-1][1] or i == 0:
            events.append((a+i*50,word))
    events.extend([(b, "0b000000000000"),(1400000, "0b000000000000")])
    with (folder/"tone.vcd").open("x") as f:
        f.write("$timescale 1 us $end\n$scope module bench $end\n$var wire 12 ! dac [11:0] $end\n")
        f.write("$upscope $end\n$enddefinitions $end\n")
        for t,value in events:
            f.write(f"#{t}\nb{value[2:]} !\n")
    wav = trial(folder, [v for v in events if a <= v[0] <= b], a, b)
    with (folder/"tone.wav").open("xb") as f:
        f.write(wav)
    print(f"Demo verified / {len(events)} events / {(len(wav)-44)//2} frames")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--demo", type=Path)
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as work:
        run_tests(work)
    if args.demo:
        args.demo.mkdir()
        demo(args.demo)
