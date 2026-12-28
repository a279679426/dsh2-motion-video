"""Shot list + lyric cues. 37.6s / 128.5 BPM."""
import shots as S

BPM = 128.5
BEAT = 60.0 / BPM
TOTAL = 37.6

# text, start, end  (timed against the reference karaoke)
LYRICS = [
    ("不要跟我分手", 0.00, 4.90),
    ("你终于说出口", 5.95, 7.55),
    ("我疑心病有一些重", 7.90, 9.75),
    ("可能是因为性格", 9.90, 11.65),
    ("对爱情观点不同", 11.75, 13.55),
    ("不让你等太久", 13.85, 15.20),
    ("不会让你难受", 15.45, 17.35),
    ("不会让你难受", 17.45, 19.60),
    ("你终于说出口", 20.90, 22.55),
    ("你对我感情也很重", 22.80, 24.75),
    ("不会因为我性格", 24.95, 26.60),
    ("怪异会有所变动", 26.85, 28.60),
    ("这次你不能走", 28.85, 30.55),
    ("我不会放开手", 30.85, 34.50),
]


def d(t0, t1, fn, tr="cut", cam=None, ui=None, **p):
    return dict(t0=t0, t1=t1, fn=fn, tr=tr, cam=cam, ui=ui, p=p)


SHOTS = [
    # ---------------------------------------------------------- ACT 1
    d(0.00, 1.05, S.sh_title, "fade", cam=S.cam(1.02, 1.12, 640, 360, 640, 350),
      ui=S.ui_title),
    d(1.05, 1.58, S.sh_phone_chat, "flash", cam=S.cam(1.02, 1.07, 640, 380, 640, 370)),
    d(1.58, 2.12, S.sh_face, "whip_lr", cam=S.cam(1.02, 1.08, 560, 340, 530, 330),
      bg="night", expr="sad", tears=0.7, tilt=-0.08, look=(0.2, 0.25), pos=(500, 320, 250)),
    d(2.12, 2.66, S.sh_room, "whip_rl", cam=S.cam(1.05, 1.10, 520, 350, 480, 340),
      imps=3, pose="sit_knees", tears=0.4, phone_lie=(600, 556)),
    d(2.66, 3.14, S.sh_insert, "punch", cam=S.cam(1.06, 1.14, 640, 360, 640, 350),
      kind="read"),
    d(3.14, 3.64, S.sh_insert, "cut", cam=S.cam(1.03, 1.12, 640, 360, 640, 350),
      kind="typing"),
    d(3.64, 4.28, S.sh_room, "zoom", cam=S.cam(1.28, 1.10, 640, 380, 560, 340),
      imps=5, pose="sit_knees", tears=0.6, s=135, pos=(440, 300)),
    d(4.28, 4.95, S.sh_face, "flash", cam=S.cam(1.02, 1.08, 560, 340, 580, 330),
      bg="window", expr="cry", tears=0.9, pos=(560, 340, 235), window_frame=True),

    # ---------------------------------------------------------- ACT 2
    d(4.95, 5.45, S.sh_doorway, "white", cam=S.cam(1.22, 1.05, 640, 360, 640, 380)),
    d(5.45, 5.95, S.sh_mouth, "cut", cam=S.cam(1.10, 1.22, 640, 360, 640, 340)),
    d(5.95, 6.45, S.sh_typography, "punch", cam=S.cam(1.35, 1.05, 640, 340, 640, 360),
      ui=S.ui_slam, text="你终于说出口"),
    d(6.45, 6.95, S.sh_face_drop, "glitch", cam=S.cam(1.05, 1.16, 600, 340, 600, 320)),
    d(6.95, 7.55, S.sh_void_clone, "zoom", cam=S.cam(1.15, 1.02, 640, 340, 640, 360)),
    d(7.55, 7.95, S.sh_weight_heavy, "cut", cam=S.cam(1.10, 1.02, 640, 360, 640, 380)),

    # ---------------------------------------------------------- ACT 3
    d(7.95, 8.35, S.sh_insert, "ink", cam=S.cam(1.02, 1.18, 640, 360, 640, 340),
      kind="weight"),
    d(8.35, 8.75, S.sh_void_clone, "whip_lr", cam=S.cam(1.15, 1.05, 600, 340, 680, 350)),
    d(8.75, 9.15, S.sh_insert, "spin", cam=S.cam(1.02, 1.12, 640, 360, 640, 360), kind="clock"),
    d(9.15, 9.55, S.sh_weight_heavy, "punch", cam=S.cam(1.02, 1.15, 640, 360, 640, 330)),
    d(9.55, 9.90, S.sh_face, "iris", cam=S.cam(1.04, 1.10, 600, 330, 630, 340),
      bg="blue", expr="worried", tears=0.3, pos=(620, 340, 235)),

    # ---------------------------------------------------------- ACT 4
    d(9.90, 10.35, S.sh_classroom, "flash", cam=S.cam(1.15, 1.02, 640, 360, 560, 360)),
    d(10.35, 10.75, S.sh_books, "cut", cam=S.cam(1.02, 1.14, 640, 340, 640, 300)),
    d(10.75, 11.15, S.sh_inner_voice, "punch", cam=S.cam(1.22, 1.05, 600, 330, 620, 340)),
    d(11.15, 11.55, S.sh_split_panels, "blinds", cam=S.cam(1.02, 1.08, 640, 360, 640, 360)),
    d(11.55, 11.75, S.sh_face, "cut", cam=S.cam(1.02, 1.08, 620, 340, 640, 330),
      bg="window", expr="shy", tears=0.2, pos=(600, 340, 230), window_frame=False),

    # ---------------------------------------------------------- ACT 5
    d(11.75, 12.15, S.sh_orbits, "zoom", cam=S.cam(1.02, 1.10, 640, 360, 640, 360)),
    d(12.15, 12.55, S.sh_stick, "tear", cam=S.cam(1.06, 1.02, 640, 360, 640, 360)),
    d(12.55, 12.95, S.sh_heart_split, "heart", cam=S.cam(1.15, 1.02, 640, 340, 640, 360)),
    d(12.95, 13.35, S.sh_ink, "ink", cam=S.cam(1.02, 1.16, 640, 360, 640, 360)),
    d(13.35, 13.85, S.sh_face, "dissolve", cam=S.cam(1.04, 1.02, 600, 330, 620, 340),
      bg="blue", expr="sad", tears=0.6, pos=(640, 340, 240)),

    # ---------------------------------------------------------- ACT 6
    d(13.85, 14.25, S.sh_run, "whip_lr", cam=S.cam(1.02, 1.14, 640, 360, 900, 360)),
    d(14.25, 14.65, S.sh_wait, "whip_rl", cam=S.cam(1.10, 1.02, 640, 360, 820, 360)),
    d(14.65, 15.05, S.sh_sleeve_grab, "punch", cam=S.cam(1.20, 1.02, 640, 360, 700, 360)),
    d(15.05, 15.45, S.sh_face, "flash", cam=S.cam(1.02, 1.08, 620, 330, 640, 340),
      bg="warm", expr="shy", tears=0.2, pos=(620, 330, 240)),

    # ---------------------------------------------------------- ACT 7
    d(15.45, 15.85, S.sh_jacket, "white", cam=S.cam(1.10, 1.02, 640, 360, 640, 360)),
    d(15.85, 16.25, S.sh_eyes_reverse, "zoom", cam=S.cam(1.02, 1.08, 640, 340, 640, 340)),
    d(16.25, 16.65, S.sh_umbrella, "whip_lr", cam=S.cam(1.05, 1.10, 640, 360, 700, 360)),
    d(16.65, 17.05, S.sh_cheek, "cut", cam=S.cam(1.10, 1.20, 680, 340, 660, 330)),
    d(17.05, 17.45, S.sh_puddle, "ripple", cam=S.cam(1.02, 1.12, 640, 360, 640, 360)),
    d(17.45, 17.85, S.sh_embrace, "heart", cam=S.cam(1.08, 1.02, 660, 360, 660, 340)),
    d(17.85, 18.25, S.sh_canopy, "spin", cam=S.cam(1.25, 1.05, 640, 360, 640, 300)),
    d(18.25, 18.65, S.sh_spiral, "zoom", cam=S.cam(1.02, 1.30, 640, 360, 640, 360)),

    # ---------------------------------------------------------- ACT 8
    d(18.65, 19.15, S.sh_rooftop, "flash", cam=S.cam(1.20, 1.04, 640, 360, 640, 380),
      who="tao", tpose="stand_shy", texpr="worried", tx=740, ty=370),
    d(19.15, 19.60, S.sh_rooftop, "cut", cam=S.cam(1.04, 1.12, 640, 360, 640, 360),
      who="tao", tpose="stand_shy", texpr="sad", tx=720, ty=370),
    d(19.60, 20.20, S.sh_rooftop, "whip_rl", cam=S.cam(1.10, 1.02, 640, 360, 640, 360),
      who="both", tpose="stand_shy", texpr="surprise", tx=740, ty=370, cpose="stand",
      cexpr="worried", cx=480, cy=380),
    d(20.20, 20.70, S.sh_rooftop, "cut", cam=S.cam(1.02, 1.12, 640, 360, 640, 360),
      who="both", tpose="heart_hands", texpr="shy", tx=740, ty=370,
      cpose="stand", cexpr="smile", cx=500, cy=380),
    d(20.70, 20.90, S.sh_face, "flash", cam=S.cam(1.02, 1.08, 620, 330, 620, 330),
      bg="blue", expr="surprise", pos=(620, 340, 240)),
    d(20.90, 21.35, S.sh_confession, "heart", cam=S.cam(1.05, 1.15, 640, 360, 650, 350)),
    d(21.35, 21.80, S.sh_eyes_confess, "cut", cam=S.cam(1.12, 1.22, 640, 340, 640, 340)),
    d(21.80, 22.30, S.sh_galaxy, "zoom", cam=S.cam(1.20, 1.02, 640, 360, 640, 360)),
    d(22.30, 22.80, S.sh_cover_face, "flash", cam=S.cam(1.05, 1.12, 620, 340, 600, 330)),

    # ---------------------------------------------------------- ACT 9
    d(22.80, 23.25, S.sh_box, "whip_lr", cam=S.cam(1.02, 1.12, 640, 380, 640, 380)),
    d(23.25, 23.70, S.sh_box_tears, "punch", cam=S.cam(1.22, 1.04, 620, 330, 640, 340)),
    d(23.70, 24.20, S.sh_scale, "zoom", cam=S.cam(1.02, 1.12, 640, 360, 640, 360)),
    d(24.20, 24.75, S.sh_thread_hands, "heart", cam=S.cam(1.05, 1.16, 640, 360, 640, 360)),

    # ---------------------------------------------------------- ACT 10
    d(24.75, 25.20, S.sh_messy, "whip_rl", cam=S.cam(1.05, 1.12, 640, 360, 600, 340)),
    d(25.20, 25.70, S.sh_puppet, "cut", cam=S.cam(1.10, 1.02, 640, 360, 700, 360)),
    d(25.70, 26.15, S.sh_laugh, "punch", cam=S.cam(1.02, 1.15, 640, 340, 640, 330)),
    d(26.15, 26.60, S.sh_dance, "zoom", cam=S.cam(1.12, 1.02, 640, 360, 640, 360)),

    # ---------------------------------------------------------- ACT 11
    d(26.60, 27.10, S.sh_imp_morph, "heart", cam=S.cam(1.02, 1.12, 640, 360, 640, 360)),
    d(27.10, 27.60, S.sh_mirror, "iris", cam=S.cam(1.10, 1.02, 640, 360, 640, 360)),
    d(27.60, 28.10, S.sh_petals, "dissolve", cam=S.cam(1.02, 1.14, 640, 360, 640, 360)),
    d(28.10, 28.60, S.sh_field, "whip_lr", cam=S.cam(1.05, 1.12, 640, 360, 640, 360),
      run=True),

    # ---------------------------------------------------------- ACT 12
    d(28.60, 29.05, S.sh_face, "punch", cam=S.cam(1.02, 1.10, 620, 340, 620, 330),
      bg="night", expr="worried", tears=0.4, pose="phone", pos=(600, 330, 250)),
    d(29.05, 29.50, S.sh_sleeve_grab, "white", cam=S.cam(1.20, 1.02, 640, 360, 700, 360)),
    d(29.50, 29.90, S.sh_wait, "cut", cam=S.cam(1.10, 1.02, 640, 360, 820, 360)),
    d(29.90, 30.30, S.sh_thread_hands, "punch", cam=S.cam(1.02, 1.18, 640, 360, 640, 360)),
    d(30.30, 30.70, S.sh_face, "heart", cam=S.cam(1.02, 1.06, 640, 340, 640, 340),
      bg="warm", expr="shy", tears=0.5, pos=(640, 340, 250)),
    d(30.70, 31.10, S.sh_face, "cut", cam=S.cam(1.02, 1.08, 640, 340, 640, 340),
      bg="warm", expr="happy", tears=0.3, pos=(640, 340, 250)),

    # ---------------------------------------------------------- ACT 13
    d(31.10, 31.55, S.sh_field, "whip_lr", cam=S.cam(1.02, 1.15, 640, 360, 760, 360),
      run=True),
    d(31.55, 32.00, S.sh_orbit_field, "spin", cam=S.cam(1.12, 1.02, 640, 360, 640, 360)),
    d(32.00, 32.45, S.sh_jump, "flash", cam=S.cam(1.02, 1.14, 640, 360, 640, 340)),
    d(32.45, 32.90, S.sh_field, "whip_rl", cam=S.cam(1.15, 1.02, 640, 360, 640, 360),
      run=True),
    d(32.90, 33.35, S.sh_forehead, "heart", cam=S.cam(1.02, 1.06, 630, 345, 635, 340)),
    d(33.35, 33.80, S.sh_field, "zoom", cam=S.cam(1.02, 1.12, 640, 360, 640, 360)),
    d(33.80, 34.30, S.sh_hill_pull, "dissolve", cam=S.cam(1.22, 1.02, 640, 360, 640, 360)),
    d(34.30, 34.80, S.sh_hill_title, "flash", cam=S.cam(1.02, 1.06, 640, 360, 640, 360), ui=S.ui_end_title),

    # ---------------------------------------------------------- OUTRO
    d(34.80, 35.40, S.sh_hill_title, "cut", cam=S.cam(1.02, 1.10, 640, 360, 640, 340), ui=S.ui_end_title),
    d(35.40, 36.30, S.sh_hill_title, "cut", cam=S.cam(1.05, 1.00, 640, 360, 640, 360), ui=S.ui_end_title),
    d(36.30, 37.60, S.sh_end_card, "fade", cam=S.cam(1.00, 1.04, 640, 360, 640, 360), ui=S.ui_end_card),
]
