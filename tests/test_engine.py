import subprocess
import numpy as np
import pytest
from common import ROOT
from chalkshorts import ADV, STROKES, WHO, Canvas, Film, brush, snail, toon, wash, whale
from chalkshorts import reference


def grey(c):
    c.s.flush()
    return np.ndarray((c.H, c.s.get_stride()), np.uint8, c.s.get_data())[:, 1:c.W * 4:4].copy()


def test_the_brush_has_every_capital_and_digit():
    for a in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.,'- ":
        assert a in STROKES and a in ADV, a


@pytest.mark.parametrize("who", [*WHO, "whale", "snail"])
def test_a_gape_opens_and_shuts(who):
    def draw(**k):
        c = Canvas(ss=1)
        wash(c, .6, .6)
        {"whale": whale, "snail": snail}.get(who, lambda c, *a, **k: toon(c, who, *a, **k))(c, 540, 1300, 1., **k)
        return grey(c)
    shut, wide = draw(mouth="smile"), draw(mouth="gape")
    assert (np.abs(shut.astype(int) - wide) > 60).sum() > 400


def test_a_bite_never_covers_the_chin():
    """The thing being eaten goes behind the lower lip: nothing of it shows below the mouth."""
    def draw(bite):
        c = Canvas(ss=1)
        wash(c, .6, .6)
        toon(c, "bear", 540, 1300, 1., mouth="gape", bite=bite)
        return grey(c)
    y = int(1300 - 432 + 66 + 74 * .72 + 8)                          # just under the lip
    a, b = draw(lambda c: None), draw(lambda c: c.oval(0, 60, 70, 70, 1, 0))
    assert (a != b).any() and (a[y:] == b[y:]).all()


def test_reference_reads_cuts_and_pace(tmp_path):
    """Three flat scenes with a bar that moves eight times a second."""
    w, h, fps = 180, 320, 24
    f = np.zeros((fps * 3, h, w, 3), np.uint8)
    for i in range(len(f)):
        f[i] = (40, 120, 220)[i // fps]
        x = (i // 3 * 11) % (w - 40)
        f[i, 100:220, x:x + 40] = 255 - f[i, 0, 0]
    p = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "12", str(p)], input=f.tobytes(), check=True)
    r = reference.read(p, tmp_path / "out")
    assert [s["at"] for s in r["shots"]] == [0, 1, 2]
    assert 7 <= r["drawings_a_second"] <= 9 and r["shape"] == "vertical" and not r["sound"]


def test_the_agent_is_on_opus_and_the_scripts_exist():
    assert "\nmodel: opus\n" in (ROOT / "agents/animator.md").read_text()
    for s in ("setup.sh", "new.sh"):
        assert (ROOT / "scripts" / s).exists()


def test_the_card_lists_every_call_and_stays_short():
    from chalkshorts.__main__ import card
    text = card()
    for name in ("toon(", "whale(", "word(", "keys(", "marimba(", "voice(", ".blob(", ".render(", ".close(", "hz("):
        assert name in text, name
    assert len(text) < 14000


def test_the_guide_only_names_calls_that_exist():
    import re
    import chalkshorts
    from chalkshorts import sound
    guide = (ROOT / "guide/rubber-hose.md").read_text()
    known = set(dir(chalkshorts)) | set(dir(sound)) | set(dir(Canvas)) | set(dir(Film)) | {"fn", "score", "main"}
    named = set(re.findall(r"`(?:c\.|film\.|with c\.|b\.)?([a-z_]+)\(", guide)) - {"Band"}
    assert named <= known | {"add"}, named - known


def test_a_loud_film_stays_under_the_peak_when_it_is_compressed(tmp_path):
    from chalkshorts.film import SAFE
    from chalkshorts.sound import Band, cymbal, master, thud
    b = Band(4)
    for k in range(16):
        b.add(thud(1.), .25 * k, 1.), b.add(cymbal(.6), .25 * k, .8)
    master(b.room(.12, .45)[:4 * 48000], 4, tmp_path / "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp_path / "a.wav"), "-af", SAFE, "-c:a", "aac", "-b:a", "256k", str(tmp_path / "a.m4a")], check=True)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp_path / "a.m4a"), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    assert float(err.split("Peak:")[-1].split()[0]) <= -.8
