import colorsys
import re
import subprocess
import sys
import tempfile
import unicodedata
from datetime import date as day, timedelta
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageOps

SOURCE = Path("/Volumes/One Touch/사진작업")
SITE = Path(__file__).resolve().parent
FIRST, LAST = day(2026, 11, 12), day(2026, 12, 11)
EMPTY = "이날 보정한 사진을 옮겨 보세요"
RENAME = {"보장": "보정"}
LONG_EDGE = 1600
QUALITY = 82
COVER = "사진찍기"
ASCENT, DESCENT, ADVANCE = 767, 125, 865
HUE_BINS = 24
MONO = "#eeeeee"
PICKED = {"261124": "#1f2d7a", "261128": "#4caf2a", "261130": "#000000", "261201": "#ffc2e2"}
TIP_COLORS = [("#ff2e93", "#fff"), ("#ffe600", "#000"), ("#c6ff00", "#000"), ("#7fd4ff", "#000"), ("#ff9a3c", "#000")]
INTRO = [
    "저는 [30일동안]{1112~1211까지 진행한 프로젝트이다.}",
    "[매일]{매일: 각각의 개별적인 나날.} [같은]{같다: 서로 다르지 않고 하나이다.} [행동]{행동: 몸을 움직여 동작을 하거나 어떤 일을 함.}을 [반복]{반복: 같은 일을 되풀이함.}했습니다.",
    "하루도 [빠짐없이]{빠짐없다: 하나도 빠뜨리지 아니하고 모두 다 있다.} [사진]{사진: 물체의 형상을 감광막 위에 나타나도록 찍어 오랫동안 보존할 수 있게 만든 영상.}을 [찍고]{찍다: 어떤 대상을 카메라로 비추어 그 모습을 필름에 옮기다.},",
    "찍은 사진을 전부 [컴퓨터]{컴퓨터: 전자 회로를 이용한 고속의 자동 계산기.}로 [옮긴]{옮기다: 어떤 곳에서 다른 곳으로 자리를 바꾸게 하다.} 뒤",
    "그중 [마음]{마음: 사람이 본래부터 지닌 성격이나 품성.}에 드는 사진만 [골라]{고르다: 여럿 중에서 가려내거나 뽑다.} <button type=\"button\" class=\"music\">음악</button>을 들으며 [보정](#photos)했습니다.",
]
MORE = []
HEAD = """<!DOCTYPE html>
<html lang="ko">

<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="{root}style.css">
  <script>
    (function(d) {{
      var config = {{
        kitId: 'ldi4viw',
        scriptTimeout: 3000,
        async: true
      }},
      h=d.documentElement,t=setTimeout(function(){{h.className=h.className.replace(/\\bwf-loading\\b/g,"")+" wf-inactive";}},config.scriptTimeout),tk=d.createElement("script"),f=false,s=d.getElementsByTagName("script")[0],a;h.className+=" wf-loading";tk.src='https://use.typekit.net/'+config.kitId+'.js';tk.async=true;tk.onload=tk.onreadystatechange=function(){{a=this.readyState;if(f||a&&a!="complete"&&a!="loaded")return;f=true;clearTimeout(t);try{{Typekit.load(config)}}catch(e){{}}}};s.parentNode.insertBefore(tk,s)
    }})(document);
  </script>
</head>
"""
SCRIPT = """  <script>
    const cover = document.querySelector(".cover");
    const steps = [...document.querySelectorAll(".step")];
    const last = steps.length - 1;
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const colors = COLORS;
    const counts = COUNTS;
    const day = 0.5;
    let audio;
    let noise;
    let master;
    const corner = document.querySelector(".corner");
    document.querySelectorAll(".music").forEach(button => button.addEventListener("click", () => {
      if (!audio) return play();
      master.gain.value = master.gain.value ? 0 : 1;
      document.body.classList.toggle("playing", master.gain.value > 0);
    }));
    function envelope(node, at, gain, length) {
      const amp = audio.createGain();
      amp.gain.setValueAtTime(gain, at);
      amp.gain.exponentialRampToValueAtTime(0.001, at + length);
      node.connect(amp).connect(master);
    }
    function kick(at) {
      const osc = audio.createOscillator();
      osc.frequency.setValueAtTime(150, at);
      osc.frequency.exponentialRampToValueAtTime(45, at + 0.15);
      envelope(osc, at, 0.9, 0.5);
      osc.start(at);
      osc.stop(at + 0.5);
    }
    function pop(at) {
      const burst = audio.createBufferSource();
      const high = audio.createBiquadFilter();
      burst.buffer = noise;
      high.type = "highpass";
      high.frequency.value = 2500;
      burst.connect(high);
      envelope(high, at, 0.3, 0.07);
      burst.start(at);
      const zip = audio.createOscillator();
      zip.type = "square";
      zip.frequency.setValueAtTime(3200, at);
      zip.frequency.exponentialRampToValueAtTime(700, at + 0.05);
      envelope(zip, at, 0.04, 0.05);
      zip.start(at);
      zip.stop(at + 0.06);
    }
    function play() {
      if (audio) return;
      audio = new AudioContext();
      master = audio.createGain();
      master.connect(audio.destination);
      document.body.classList.add("playing");
      noise = audio.createBuffer(1, audio.sampleRate / 10, audio.sampleRate);
      noise.getChannelData(0).forEach((_, i, data) => data[i] = Math.random() * 2 - 1);
      month(audio.currentTime + 0.1);
    }
    function month(start) {
      counts.forEach((count, d) => {
        const at = start + d * day;
        kick(at);
        for (let i = 0; i < count; i++) pop(at + i * day / count);
      });
      const next = start + counts.length * day;
      setTimeout(() => month(next), (next - audio.currentTime - 1) * 1000);
    }
    document.addEventListener("click", play, { once: true });
    let at = -1;
    function flash() {
      if (!calm) document.body.animate({ opacity: [0.3, 0] }, { duration: 400, easing: "ease-out", pseudoElement: "::after" });
    }
    function go(to) {
      at = Math.max(at, to);
      cover.hidden = true;
      intro.querySelector("nav").hidden = false;
      steps.forEach((step, i) => step.hidden = i > at);
      fit();
    }
    function next() {
      if (at === last) return;
      go(at + 1);
      document.body.style.background = colors[at % colors.length];
      flash();
    }
    const intro = document.querySelector("#intro");
    const flow = document.querySelector(".flow");
    const photos = document.querySelector("#photos");
    const more = document.querySelector(".more-button");
    function fit() {
      more.hidden = intro.hidden || flow.scrollTop + flow.clientHeight >= flow.scrollHeight - 8;
    }
    more.addEventListener("click", () => flow.scrollBy({ top: flow.clientHeight * 0.8, behavior: calm ? "auto" : "smooth" }));
    flow.addEventListener("scroll", fit);
    addEventListener("resize", fit);
    document.fonts.ready.then(fit);
    document.addEventListener("click", e => e.target.closest("a, .tip, #photos, .day, button") || next());
    document.addEventListener("keydown", e => !e.target.closest("a, .tip, button") && [" ", "Enter", "ArrowRight"].includes(e.key) && next());
    const days = [...document.querySelectorAll(".day")];
    function show(pane) {
      go(last);
      [intro, photos, ...days].forEach(p => p.hidden = p !== pane);
      corner.hidden = pane === intro;
      if (pane.dataset.bg) document.body.style.background = pane.dataset.bg;
      fit();
    }
    function route(animate) {
      const hash = decodeURIComponent(location.hash.slice(1));
      const pane = hash === "photos" ? photos : hash === "intro" ? intro : document.getElementById(`d${hash.slice(0, 6)}`);
      if (!pane) return;
      const moved = pane.hidden;
      show(pane);
      if (animate && moved) flash();
    }
    addEventListener("hashchange", () => route(true));
    if (location.hash) route(false);
    else steps.forEach(step => step.hidden = true);
  </script>
"""


def nfc(name):
    return unicodedata.normalize("NFC", name)


def is_edited(folder):
    name = nfc(folder.name)
    return name in RENAME or name.startswith("보정")


def links(names, indent="      "):
    return "\n".join(f'{indent}<li><a href="#{n}">{n}</a></li>' for n in names)


def day_pane(date, items, bg):
    content = f'''<ol class="shots scroll">
{chr(10).join(li for li, _ in items)}
        </ol>''' if items else f'<p class="note scroll">{EMPTY}</p>'
    return f'''      <div id="d{date}" class="pane day" data-bg="{bg}" hidden>
        <nav class="deep"><a href="#intro">…</a> / <a href="#photos">보정</a> / {date}</nav>
        {content}
      </div>'''


def linked(line, start=0):
    count = iter(range(start, start + 100))

    def tip(m):
        bg, fg = TIP_COLORS[next(count) % len(TIP_COLORS)]
        return f'<span class="tip" tabindex="0" style="--tip: {bg}; --tip-text: {fg}">{m[1]}<span role="tooltip">{m[2]}</span></span>'

    line = re.sub(r"\[(.+?)\]\{(.+?)\}", tip, line)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', line)


def home(days, colors):
    dates = [date for date, _ in days]
    counts = [len(items) for _, items in days]
    width = ADVANCE * len(COVER)
    letters = "\n".join(
        f'          <text x="{i * ADVANCE}" textLength="{ADVANCE}" lengthAdjust="spacingAndGlyphs" font-size="1000">{ch}</text>'
        for i, ch in enumerate(COVER))
    lines = INTRO + MORE
    tips = [0]
    for line in lines:
        tips.append(tips[-1] + line.count("]{"))
    flow = "".join(f'<span class="step">{linked(line, tips[i])} </span>' for i, line in enumerate(lines))
    intro = f'''      <div id="intro" class="pane">
        <nav hidden><a href="./">사진찍기</a> / 설명</nav>
        <p class="flow scroll">{flow}</p>
      </div>
      <button type="button" class="more-button" hidden>더보기</button>
      <button type="button" class="music corner" hidden>음악</button>'''
    return HEAD.format(title=COVER, root="") + f"""
<body class="home">
  <main>
    <section class="screen talk" aria-label="소개">
      <h1 class="cover" aria-label="{COVER}">
        <svg viewBox="0 -{ASCENT} {width} {ASCENT + DESCENT}" preserveAspectRatio="none" aria-hidden="true">
{letters}
        </svg>
      </h1>
{intro}
      <div id="photos" class="pane" hidden>
        <nav><a href="./">사진찍기</a> / <a href="#intro">설명</a> / 보정</nav>
        <ol class="folders scroll">
{links(dates, "          ")}
        </ol>
      </div>
{chr(10).join(day_pane(date, items, bg) for (date, items), bg in zip(days, colors))}
    </section>
  </main>
{chr(10).join(full for _, items in days for _, full in items)}
{SCRIPT.replace("COLORS", str(colors)).replace("COUNTS", str(counts))}</body>

</html>
"""


def readable(src, tmp):
    if src.suffix.lower() != ".dng":
        return src
    out = Path(tmp) / "raw.jpg"
    subprocess.run(["sips", "-s", "format", "jpeg", str(src), "--out", str(out)], check=True, capture_output=True)
    return out


def convert(src, dest):
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        with Image.open(dest) as im:
            return im.size
    part = dest.with_name(f"{dest.stem}.part")
    with tempfile.TemporaryDirectory() as tmp, Image.open(readable(src, tmp)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((LONG_EDGE, LONG_EDGE))
        im.save(part, "WEBP", quality=QUALITY)
    part.replace(dest)
    return im.size


def photo(date, name, stem, size):
    w, h = size
    src = quote(f"{date}/{name}/{stem}.webp")
    key = f"{date}-{name}-{stem}".replace(" ", "_")
    return f"""          <li>
            <a href="#{key}"><img src="{src}" alt="{date} {name} {stem}" width="{w}" height="{h}" loading="lazy"></a>
            <div class="big" id="{key}">
              <div>
                <a href="#{date}"><img src="{src}" alt="" width="{w}" height="{h}" loading="lazy"></a>
                <p><a href="#{date}">뒤로</a> <span>{stem}</span> <a href="#{key}-full">크게</a></p>
              </div>
            </div>
          </li>""", f'''  <div class="full" id="{key}-full">
    <div>
      <a href="#{key}"><img src="{src}" alt="{date} {name} {stem}" width="{w}" height="{h}" loading="lazy"></a>
      <p><a href="#{key}">뒤로</a> <span>{stem}</span></p>
    </div>
  </div>'''


def build_folder(date, src, name):
    out = SITE / date / name
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in src.iterdir()
                   if f.is_file() and not f.name.startswith(".")
                   and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".dng"))
    keep = {f"{nfc(f.stem)}.webp" for f in files}
    for old in out.glob("*.webp"):
        if nfc(old.name) not in keep:
            old.unlink(missing_ok=True)
    items = []
    for f in files:
        stem = nfc(f.stem)
        items.append(photo(date, name, stem, convert(f, out / f"{stem}.webp")))
    (out / "index.html").unlink(missing_ok=True)
    print(date, name, len(files))
    return items


def hue_bins(paths):
    bins = [[0.0, 0.0] for _ in range(HUE_BINS)]
    for path in paths:
        with Image.open(path) as im:
            pixels = [colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                      for r, g, b in im.convert("RGB").resize((40, 40)).get_flattened_data()]
        colored = [(h, s) for h, s, v in pixels if s >= 0.25 and v >= 0.15]
        if len(colored) < len(pixels) * 0.05:
            continue
        for h, s in colored:
            b = bins[int(h * HUE_BINS) % HUE_BINS]
            b[0] += s
            b[1] += s * h
    return bins


def day_colors(days):
    month = [sum(bins[i][0] for bins in days) or 1 for i in range(HUE_BINS)]
    whole = sum(month)
    colors = []
    for bins in days:
        total = sum(b[0] for b in bins)
        if not total:
            colors.append(MONO)
            continue
        best = max((i for i in range(HUE_BINS) if bins[i][0] / total >= 0.05),
                   key=lambda i: bins[i][0] / total / (month[i] / whole))
        r, g, b = colorsys.hsv_to_rgb(bins[best][1] / bins[best][0], 0.85, 0.97)
        colors.append(f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}")
    return colors


def main():
    dates = [(FIRST + timedelta(n)).strftime("%y%m%d") for n in range((LAST - FIRST).days + 1)]
    days = []
    for date in dates:
        folder = SOURCE / date
        subs = sorted((RENAME.get(nfc(s.name), nfc(s.name)), s)
                      for s in folder.iterdir() if s.is_dir() and is_edited(s)) if folder.is_dir() else []
        days.append((date, [item for name, src in subs for item in build_folder(date, src, name)]))
    hues = [hue_bins(sorted(f for f in (SITE / date).glob("*/*.webp") if not f.name.startswith("."))) for date, _ in days]
    colors = [PICKED.get(date, c) for (date, _), c in zip(days, day_colors(hues))]
    for date, _ in days:
        (SITE / date / "index.html").unlink(missing_ok=True)
    (SITE / "index.html").write_text(home(days, colors))


if __name__ == "__main__":
    sys.exit(main())
