// macOS, C++17. Offline replay using actual CoreMIDI event lists.
// All messages are synthetic. No MIDI clients, devices or network connections.
#include <CoreMIDI/CoreMIDI.h>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <initializer_list>
#include <vector>

using Word = UInt32;
enum class Port { Lyrics, Control };
enum class Display { Unknown, Hold, Pass };

constexpr Word cc(UInt8 id, UInt8 value) { return MIDI1UPControlChange(0, 15, id, value); }
constexpr Word on(UInt8 key, UInt8 speed=100) { return MIDI1UPNoteOn(0, 0, key, speed); }
constexpr Word off(UInt8 key, UInt8 speed=0) { return MIDI1UPNoteOff(0, 0, key, speed); }

struct Gate {
    bool pass = false;
    std::array<unsigned,128> playing{};
    std::vector<Word> slides;
    std::vector<Word> feedback;

    void report() { feedback.push_back(cc(21, pass ? 127 : 0)); }

    void handle(Port input, MIDIUniversalMessage m) {
        if (m.type != kMIDIMessageTypeChannelVoice1 || m.group != 0) return;
        auto v = m.channelVoice1;
        if (input == Port::Control) {
            if (v.channel != 15 || v.status != kMIDICVStatusControlChange) return;
            auto c = v.controlChange;
            if (c.index == 22 && c.data == 127) return report();
            if (c.index != 20 || (c.data != 0 && c.data != 127)) return;
            pass = c.data == 127;
            if (!pass) {
                for (unsigned key=0; key<playing.size(); ++key) {
                    while (playing[key]) {
                        slides.push_back(off(key));
                        --playing[key];
                    }
                }
            }
            return report();
        }
        if (!pass || v.channel != 0) return;
        if (v.status != kMIDICVStatusNoteOn && v.status != kMIDICVStatusNoteOff) return;
        auto n = v.note;
        if (n.number >= playing.size() || n.velocity > 127) return;
        if (v.status == kMIDICVStatusNoteOn && n.velocity > 0) {
            slides.push_back(on(n.number,n.velocity));
            ++playing[n.number];
        } else if (playing[n.number]) {
            slides.push_back(off(n.number,n.velocity));
            --playing[n.number];
        }
    }
};

// Model a status consumer with a monotonic clock. Only returned state may
// color the key. The example never paints from an outgoing command.
struct Indicator {
    Display state = Display::Unknown;
    unsigned long long received = 0;
    void accept(Word word, unsigned long long ms) {
        if (word != cc(21,0) && word != cc(21,127)) return;
        state = word == cc(21,0) ? Display::Hold : Display::Pass;
        received = ms;
    }
    Display read(unsigned long long ms) const {
        if (ms < received || ms - received >= 2500) return Display::Unknown;
        return state;
    }
};

struct Route { Gate* gate; Port port; };

void visit(void* context, MIDITimeStamp, MIDIUniversalMessage m) {
    const auto& route = *static_cast<Route*>(context);
    route.gate->handle(route.port,m);
}

void replay(Gate& gate, Port input, std::initializer_list<Word> words) {
    MIDIEventList events{};
    auto* packet = MIDIEventListInit(&events, kMIDIProtocol_1_0);
    if (!MIDIEventListAdd(&events, sizeof events, packet, 0, words.size(), words.begin()))
        std::abort();
    Route r{&gate,input};
    MIDIEventListForEachEvent(&events,visit,&r);
}

static unsigned checked = 0;
void check(bool ok, const char* name) {
    if (!ok) {
        std::fprintf(stderr, "FAILED %s\n",name);
        std::exit(1);
    }
    ++checked;
    std::printf("PASS  %s\n",name);
}

int main() {
    Gate g;
    Indicator lamp;
    auto key = [&](std::initializer_list<Word> words){ replay(g,Port::Control,words); };
    auto song = [&](std::initializer_list<Word> words){ replay(g,Port::Lyrics,words); };
    key({cc(22,127)});
    check(g.feedback == std::vector<Word>{cc(21,0)}, "startup reports HOLD");
    song({on(60),off(60),cc(20,127)});
    check(!g.pass && g.slides.empty(), "a lyric track cannot open its own route");
    key({cc(20,64), MIDI1UPControlChange(0,0,20,127), cc(21,127), on(45)});
    check(!g.pass && g.feedback.size()==1, "ignore unrelated controls and self-echo");
    key({cc(20,127),cc(20,127)});
    check(g.pass && g.feedback.size()==3 && g.feedback.back()==cc(21,127),
          "duplicate PASS commands stay open");
    lamp.accept(cc(20,127),10);
    check(lamp.read(15)==Display::Unknown, "command alone leaves lamp unknown");
    lamp.accept(g.feedback.back(),50);
    check(lamp.read(2549)==Display::Pass && lamp.read(2550)==Display::Unknown,
          "feedback expires at 2500 ms");
    key({cc(22,127)});
    lamp.accept(g.feedback.back(),2600);
    check(lamp.read(2601)==Display::Pass, "poll restores feedback without toggling");
    song({MIDI1UPNoteOn(0,1,65,91),MIDI1UPNoteOn(1,0,65,90),cc(20,0),off(20)});
    check(g.slides.empty() && g.pass,"wrong channel, group, CC and stray release filtered");
    song({on(60,89),off(60,14),on(61),on(61,0)});
    check(g.slides==std::vector<Word>{on(60,89),off(60,14),on(61),off(61)},
          "retain velocities and normalize zero velocity to release");
    g.slides.clear();
    song({on(63),on(63),on(75)});
    key({cc(20,0),cc(20,0)});
    lamp.accept(g.feedback.back(),2800);
    check(lamp.read(2801)==Display::Hold && !g.pass,"duplicate HOLD commands stay closed");
    check(g.slides==std::vector<Word>{on(63),on(63),on(75),off(63),off(63),off(75)},
          "close pairs every held note with exactly one release");
    song({off(75),on(72),off(72)});
    key({cc(20,127)});
    song({off(63),off(63)});
    check(g.slides.size()==6, "no replay of suppressed notes or late releases on reopen");
    Gate restart;
    replay(restart,Port::Control,{cc(22,127)});
    check(restart.feedback==std::vector<Word>{cc(21,0)}, "router restart returns to HOLD");
    unsigned pairs = 0;
    for (int note=0; note<128; ++note) {
        for (int v=1; v<128; ++v) {
            Gate trial;
            replay(trial,Port::Control,{cc(20,127)});
            replay(trial,Port::Lyrics,{on(note,v)});
            replay(trial,Port::Control,{cc(20,0)});
            replay(trial,Port::Lyrics,{off(note)});
            if (trial.slides != std::vector<Word>{on(note,v),off(note)}) return 1;
            ++pairs;
        }
    }
    std::printf("%u behavior checks and %u note / velocity pairs passed.\n",checked,pairs);
}
