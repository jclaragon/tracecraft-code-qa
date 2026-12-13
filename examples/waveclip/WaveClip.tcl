# WaveClip pilot for GTKWave 3.3.116. Select one unshifted digital bus in Binary.
# Change signed to unsigned for an offset-binary DAC. No external programs run.
namespace eval ::waveclip {
    variable mode signed
    variable hz 48000
    variable eventCap 100000
}

proc ::waveclip::scale {dimension} {
    switch -- $dimension {
        s - { } {return 1}
        m {return 1000}
        u {return 1000000}
        n {return 1000000000}
        p {return 1000000000000}
        f {return 1000000000000000}
        a {return 1000000000000000000}
        default {error "Unsupported time dimension '$dimension'."}
    }
}

proc ::waveclip::window {a b dim} {
    variable hz
    if {![string is wideinteger -strict $a] || ![string is wideinteger -strict $b] || $a < 0 || $b < 0 || $a == $b} {
        error "Set the baseline and primary marker at two different times."
    }
    if {$a > $b} {set t $a; set a $b; set b $t}
    set units [scale $dim]
    if {$b - $a > 3*$units} {error "Pick a clip up to three seconds for this preview."}
    set count [expr {(($b-$a)*$hz+$units-1)/$units}]
    return [list $a $b $units $count]
}

proc ::waveclip::pcm {changes start stop dim mode} {
    variable hz
    variable eventCap
    lassign [window $start $stop $dim] a b units frames
    if {$mode ni {signed unsigned}} {error "Choose signed or unsigned."}
    if {[llength $changes] == 0 || [llength $changes]%2} {error "Expected one binary bus with time/value pairs."}
    if {[llength $changes] > 2*$eventCap} {error "Too many events. Move the markers closer."}
    set pos 0
    set width 0
    set out ""
    set last {}
    set prior {}
    foreach {t value} $changes {
        if {![string is wideinteger -strict $t] || ($prior ne "" && $t < $prior)} {
            error "Expected ordered timestamps."
        }
        set prior $t
        if {$t > $a && $last eq ""} {error "No value at the left marker. Check the selected trace."}
        set next [expr {min($frames, max(0,(($t-$a)*$hz+$units-1)/$units))}]
        if {$next > $pos} {
            append out [string repeat $last [expr {$next-$pos}]]
            set pos $next
        }
        if {$t >= $b} {break}
        if {![regexp {^0[bB]%?([01]{8,16})$} $value -> bits]} {
            error "Use Binary on an 8 to 16 bit bus. Unknown or high-impedance values cannot be played."
        }
        set n [string length $bits]
        if {$width != 0 && $width != $n} {error "Bus width changed in selection."}
        set width $n
        set raw 0b$bits
        set mid [expr {1<<($n-1)}]
        if {$mode eq "signed"} {
            set v [expr {$raw >= $mid ? $raw-2*$mid : $raw+0}]
        } else {
            set v [expr {$raw - $mid}]
        }
        set last [binary format s [expr {$v << (16-$n)}]]
    }
    if {$last eq ""} {error "No usable trace data."}
    append out [string repeat $last [expr {$frames-$pos}]]
    if {[string length $out] != 2*$frames} {error "Frame count mismatch."}
    return $out
}

proc ::waveclip::wav {pcm} {
    variable hz
    set n [string length $pcm]
    set header [binary format a4ia4a4issiissa4i RIFF [expr {36+$n}] WAVE "fmt " 16 1 1 $hz [expr {2*$hz}] 2 16 data $n]
    return $header$pcm
}

proc ::waveclip::capture {outPath mode} {
    variable eventCap
    foreach cmd {getBaselineMarker getMarker getTimeDimension signalChangeList} {
        if {![llength [info commands ::gtkwave::$cmd]]} {error "GTKWave Tcl support is required."}
    }
    set dim [::gtkwave::getTimeDimension]
    lassign [window [::gtkwave::getBaselineMarker] [::gtkwave::getMarker] $dim] a b units frames
    set events [::gtkwave::signalChangeList -start_time $a -end_time $b -max [expr {$eventCap+1}]]
    set data [wav [pcm $events $a $b $dim $mode]]
    set fd [open $outPath {WRONLY CREAT EXCL} 0600]
    set result [catch {
        fconfigure $fd -translation binary -encoding binary
        puts -nonewline $fd $data
        flush $fd
    } message]
    close $fd
    if {$result} {error $message}
    puts "WaveClip wrote $frames frames to $outPath"
    return $frames
}

if {![info exists ::waveclip::libraryOnly]} {
    set ::waveclip::destination [file join [file normalize ~] "WaveClip-[clock seconds].wav"]
    ::waveclip::capture $::waveclip::destination $::waveclip::mode
}
