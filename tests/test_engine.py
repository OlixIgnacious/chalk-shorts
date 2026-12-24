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
    for name in ("toon(", "whale(", "word(", "keys(", "marimba(", "voice(", ".blob(", ".render(", ".close(", "hz(", ".stamp(", "PhotoFilm("):
        assert name in text, name
    assert len(text) < 16000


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


# ---------- on a photograph ----------
def table(tmp_path):
    """A white box on a brown table, with a dark mark on it."""
    from PIL import Image
    import json
    a = np.full((2100, 1400, 3), (150, 100, 70), np.uint8)
    a[900:1500, 400:900] = (235, 230, 220)
    Image.fromarray(a).save(tmp_path / "p.png")
    d = dict(photo="p.png", outlines=dict(box=[[390, 893], [520, 888], [650, 885], [780, 888], [910, 893], [913, 1000], [909, 1100], [914, 1200], [908, 1300], [911, 1400], [908, 1508], [780, 1512], [650, 1509], [520, 1512], [392, 1506], [388, 1400], [391, 1300], [386, 1200], [390, 1100], [387, 1000]]), views=dict(all=[100, 60, 1.]), light=dict(white=[650, 1200, 40]))
    (tmp_path / "scene.json").write_text(json.dumps(d))
    return tmp_path / "scene.json"


def test_snap_finds_the_real_edge(tmp_path):
    from chalkshorts.photo import Scene, snap
    s = Scene(table(tmp_path))
    pts, _ = snap(s.photo, s.outlines["box"], 24)
    x, y = np.array(pts).T
    side = (y > 1000) & (y < 1400)
    assert np.abs(np.minimum(np.abs(x[side] - 400), np.abs(x[side] - 900))).max() < 3


def test_a_character_stays_behind_what_it_hides_behind(tmp_path):
    from chalkshorts.photo import Scene, Shot
    s = Shot(Scene(table(tmp_path)), (100, 60, 1.), 0.)
    before = s.im.copy()
    s.toon(lambda c: toon(c, "bear", 900, 1500, 1.2), s.behind("box"))
    inside = s.mask("box", 4) > .999
    assert np.abs(s.im - before)[inside].max() < .02 and np.abs(s.im - before)[~inside].max() > .3


def test_heal_takes_a_thing_away(tmp_path):
    from chalkshorts.photo import Scene, Shot
    s = Shot(Scene(table(tmp_path)), (100, 60, 1.), 0.)
    s.heal("box", 0, 640)
    assert np.abs(s.im[1100, 550] - np.array([150, 100, 70]) / 255).max() < .05


def test_clean_leaves_no_trace(tmp_path):
    from PIL import Image
    from chalkshorts.photo import clean
    im, e = Image.new("RGB", (60, 40), "red"), Image.Exif()
    e[271], e[306], e[274] = "Phone", "2026:01:01 00:00:00", 6
    im.save(tmp_path / "a.jpg", exif=e)
    clean(tmp_path / "a.jpg", tmp_path / "b.png")
    b = Image.open(tmp_path / "b.png")
    assert b.size == (40, 60) and not b.getexif() and not b.info


# ---------- cut paper ----------
def test_only_a_changed_piece_is_cut_again(tmp_path):
    from chalkshorts.paper import Cut, Pieces, circle
    helper = lambda r: Cut(80, 80).add(circle(40, 40, r), "#FF0000").done()
    a = Pieces({"dot": lambda: helper(20), "ring": lambda: helper(30)}, tmp_path)
    b = Pieces({"dot": lambda: helper(20), "ring": lambda: helper(31)}, tmp_path)
    assert a.key("dot") == b.key("dot") and a.key("ring") != b.key("ring")
    first = a["dot"].tobytes()
    assert len(list(tmp_path.glob("dot.*.png"))) == 1 and Pieces(a.cuts, tmp_path)["dot"].tobytes() == first


def test_a_changed_helper_is_noticed(tmp_path):
    from chalkshorts.paper import Pieces
    one, two = {}, {}
    exec("def h(): return 1\ndef cut(): return h()", one), exec("def h(): return 2\ndef cut(): return h()", two)
    assert Pieces({"a": one["cut"]}, tmp_path).key("a") != Pieces({"a": two["cut"]}, tmp_path).key("a")


def test_words_keep_their_anchor(tmp_path):
    from chalkshorts.paper import PaperFilm
    f = PaperFilm("t", 1, [(0, lambda p: None)], {}, words=[("Hello.", 0, None, 540, 400, 90, "#C8362F", 6, "#FBF3E4")], out=tmp_path)
    im, at = f.pieces["t0"]
    again = PaperFilm("t", 1, [(0, lambda p: None)], {}, words=f.words, out=tmp_path).pieces["t0"]
    assert again[1] == at and again[0].tobytes() == im.tobytes()
    assert (f.draw(6)[300:420, 400:700].max((0, 1)) > 100).any()


def test_a_loops_tail_is_laid_over_its_start(tmp_path):
    from chalkshorts.sound import SR, Band, bell
    import wave
    def score():
        b = Band(4)
        b.add(bell(80), 1.8, .5)
        return b.room(.1, .4)
    from chalkshorts.paper import PaperFilm
    def start(loop):
        w = wave.open(str(PaperFilm("t", 2, [(0, lambda p: None)], {}, score, out=tmp_path, loop=loop).sound()))
        y = np.abs(np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[:, 0].astype(float))
        assert w.getnframes() == 2 * w.getframerate()
        return y[: w.getframerate() // 5].mean() / y.max()
    assert start(True) > .05 and start(False) < .005
