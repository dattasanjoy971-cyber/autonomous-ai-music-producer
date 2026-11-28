from aamp.music_theory import note_number, parse_key, scale_pitch_classes, triad


def test_parse_key():
    assert parse_key("F# minor") == ("F#", "minor")


def test_note_number_middle_c():
    assert note_number("C", 4) == 60


def test_f_sharp_minor_scale():
    assert scale_pitch_classes("F# minor") == [6, 8, 9, 11, 1, 2, 4]


def test_minor_triad():
    assert triad(6, "minor") == [6, 9, 1]
