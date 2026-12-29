#!/usr/bin/env python3
"""Fill the pages of https://lexiglance.mattfor.com into site/, from layout.html, pages/ and words/."""

import datetime
import html
import json
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
SITE = REPO / "site"
HOME = "https://lexiglance.mattfor.com"

# code: name, source, translation, model that made it (unedited), the word that is shown first
TEXTS = {
	"ja": (
		"日本語",
		"Natsume Sōseki, I Am a Cat, 1905",
		"I am a cat. I have no name yet. I have no idea where I was born.",
		"Rikai 0.8B",
		6,
	),
	"ko": (
		"한국어",
		"Yun Dong-ju, Prologue, 1941",
		"Until the day of my death, may there be no trace of shame toward the sky; even in the breeze on the leaves, I suffered greatly.",
		"Hy-MT3 1.8B",
		3,
	),
	"ru": (
		"Русский",
		"Leo Tolstoy, Anna Karenina, 1878",
		"All happy families are alike, while every unhappy family is unhappy in its own way.",
		"Hy-MT3 1.8B",
		1,
	),
	"uk": (
		"Українська",
		"Taras Shevchenko, The Cherry Orchard by the House, 1847",
		"A cherry orchard near the house; locusts buzz over the cherries.",
		"Hy-MT3 1.8B",
		4,
	),
	"el": (
		"Ελληνικά",
		"C. P. Cavafy, Ithaca, 1911",
		"When you set off on the journey to Ithaca, wish that the road be long.",
		"Hy-MT3 1.8B",
		0,
	),
	"de": (
		"Deutsch",
		"Franz Kafka, The Metamorphosis, 1915",
		"When Gregor Samsa woke one morning from restless dreams, he found himself transformed into an enormous vermin in his bed.",
		"Hy-MT3 1.8B",
		4,
	),
	"pl": (
		"Polski",
		"Adam Mickiewicz, Pan Tadeusz, 1834",
		"Litwa, my homeland, you are like health; how much you must be valued, he will only know who has lost you.",
		"OPUS-MT",
		0,
	),
}

LEARNERS = "learners of Japanese, Korean, Russian, Ukrainian, Greek, German and Polish"
SHARE_IMAGE = HOME + "/img/share.gif"
SHARE_ALT = (
	"The pointer stops on one word after another in seven languages, and the dictionary popup of each word appears"
)
ROBOTS_INDEX = "index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1"

# file, path, crumb, title, description, title and description for a shared link
PAGES = [
	(
		"index",
		"/",
		"Lexiglance",
		"Lexiglance: system-wide popup dictionary for films, games and the web",
		f"Free system-wide popup dictionary for {LEARNERS}. Shows what words under the pointer mean in any program on Windows, Linux and macOS.",
		"Lexiglance",
		f"System-wide popup dictionary for Linux, Windows and macOS. For {LEARNERS}.",
	),
	(
		"anti-cheat",
		"/anti-cheat/",
		"Anti-cheat",
		"Lexiglance and anti-cheat systems",
		"How Lexiglance reads games on Windows, Linux and macOS without touching their memory, files or input, and how to keep it out of a game.",
		None,
		None,
	),
	(
		"privacy",
		"/privacy/",
		"Privacy",
		"Privacy of Lexiglance",
		"Every case in which Lexiglance goes online, what it sends, how to turn it off, and what stays on the computer.",
		None,
		None,
	),
	(
		"safety",
		"/safety/",
		"Safe download",
		"Safe download of Lexiglance",
		"Why Windows and macOS show a warning, how to open Lexiglance, and how to check a downloaded file.",
		None,
		None,
	),
]

AUTHOR = {
	"@type": "Person",
	"@id": "https://mattfor.com/#person",
	"name": "MattFor",
	"url": "https://mattfor.com/",
}

WEBSITE = {
	"@type": "WebSite",
	"@id": HOME + "/#website",
	"name": "Lexiglance",
	"url": HOME + "/",
	"description": "Website of Lexiglance, a free system-wide popup dictionary for Windows, Linux and macOS.",
	"inLanguage": "en",
	"author": AUTHOR,
}

APP = {
	"@type": "SoftwareApplication",
	"@id": HOME + "/#software",
	"name": "Lexiglance",
	"url": HOME + "/",
	"description": "Free system-wide popup dictionary for Linux, Windows and macOS.",
	"applicationCategory": "EducationalApplication",
	"operatingSystem": "Windows, Linux, macOS",
	"isAccessibleForFree": True,
	"offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
	"license": "https://opensource.org/license/mit",
	"downloadUrl": "https://github.com/MattFor/lexiglance/releases/latest",
	"codeRepository": "https://github.com/MattFor/lexiglance",
	"sameAs": [
		"https://github.com/MattFor/lexiglance",
		"https://codeberg.org/MattFor/lexiglance",
	],
	"image": SHARE_IMAGE,
	"author": AUTHOR,
}

COMMON_SOURCES = (
	"src/build.py",
	"src/layout.html",
	"src/credits.html",
	"src/symbol-reversed.svg",
	"src/icons",
	"site/img/lexiglance.svg",
)


def page_sources(name):
	sources = [*COMMON_SOURCES, f"src/pages/{name}.html"]
	if name == "index":
		sources.extend(["src/clips.json", "src/words"])
	return sources


def lastmod(files):
	today = datetime.date.today().isoformat()
	try:
		dirty = subprocess.run(
			["git", "status", "--porcelain", "--", *files],
			cwd=REPO,
			capture_output=True,
			text=True,
			check=True,
		).stdout.strip()
		if dirty:
			return today
		date = subprocess.run(
			["git", "log", "-1", "--format=%cs", "--", *files],
			cwd=REPO,
			capture_output=True,
			text=True,
			check=True,
		).stdout.strip()
	except (OSError, subprocess.CalledProcessError):
		return today
	return date or today


def json_ld(name, path, crumb, title, description):
	if name == "index":
		graph = [WEBSITE, APP]
	else:
		graph = [
			WEBSITE,
			{
				"@type": "TechArticle",
				"name": title,
				"headline": title,
				"url": HOME + path,
				"description": description,
				"image": SHARE_IMAGE,
				"inLanguage": "en",
				"author": AUTHOR,
				"isPartOf": {"@id": HOME + "/#website"},
				"about": {
					"@type": "SoftwareApplication",
					"@id": HOME + "/#software",
					"name": "Lexiglance",
					"url": HOME + "/",
				},
			},
			{
				"@type": "BreadcrumbList",
				"itemListElement": [
					{"@type": "ListItem", "position": 1, "name": "Lexiglance", "item": HOME + "/"},
					{"@type": "ListItem", "position": 2, "name": crumb, "item": HOME + path},
				],
			},
		]
	return (
		'<script type="application/ld+json">'
		+ json.dumps({"@context": "https://schema.org", "@graph": graph})
		+ "</script>\n"
	)


def page_meta(path, description, og_title, og_description):
	url = HOME + path
	return (
		f'<meta name="description" content="{html.escape(description)}">\n'
		f'<link rel="canonical" href="{url}">\n'
		'<meta name="google-site-verification" content="8NLHDNYJupOmxmyN_N81VAHAVTRzv3Ou4KG667oWMcI">\n'
		'<meta property="og:type" content="website">\n'
		'<meta property="og:site_name" content="Lexiglance">\n'
		'<meta property="og:locale" content="en_GB">\n'
		f'<meta property="og:title" content="{html.escape(og_title)}">\n'
		f'<meta property="og:description" content="{html.escape(og_description)}">\n'
		f'<meta property="og:image" content="{SHARE_IMAGE}">\n'
		'<meta property="og:image:type" content="image/gif">\n'
		'<meta property="og:image:width" content="1200">\n'
		'<meta property="og:image:height" content="630">\n'
		f'<meta property="og:image:alt" content="{html.escape(SHARE_ALT)}">\n'
		f'<meta property="og:url" content="{url}">\n'
		'<meta name="twitter:card" content="summary_large_image">\n'
		f'<meta name="twitter:title" content="{html.escape(og_title)}">\n'
		f'<meta name="twitter:description" content="{html.escape(og_description)}">\n'
		f'<meta name="twitter:image" content="{SHARE_IMAGE}">\n'
		f'<meta name="twitter:image:alt" content="{html.escape(SHARE_ALT)}">\n'
		f'<link rel="alternate" type="application/json+oembed" href="{HOME}/oembed.json" title="Lexiglance">\n'
	)


def spoken(word):
	"""What a screen reader says for a popup: the headword, its reading, the meaning and the form."""
	meaning = re.sub(r"\s+", " ", " ".join(line for line in word["g"] if "Kaikki" not in line)).replace("•", "").strip()
	reading = "" if word["r"] == word["e"] else f" ({word['r']})"
	form = f". Form: {word['f'].replace('«', '')[:80].strip()}" if word["f"] else ""
	return re.sub(" +", " ", word["e"] + reading + ": " + meaning[:140] + form)


def sample(code, hidden):
	_, source, english, model, first = TEXTS[code]
	out = ""
	for part in json.loads((HERE / "words" / f"{code}.json").read_text()):
		if "br" in part:
			out = out.rstrip(" ") + ("<br>" if code == "ja" else " <br>")
		elif part.get("p"):
			start = " data-first" if part["p"] == f"{code}-{first}" else ""
			out += f'<button type="button" data-n="{part["n"]}" data-p="{part["p"]}" data-alt="{html.escape(spoken(part))}"{start}>{html.escape(part["t"])}</button>'
		else:
			for piece in re.findall(r"[\w-]+|\s+|[^\w\s]+", part["t"]):
				out += piece if piece.isspace() else f"<span>{html.escape(piece)}</span>"
	return (
		f'      <figure class="sample" id="{code}"{" hidden" if hidden else ""} data-en="{html.escape(english)}" data-model="{model}">\n'
		f'        <blockquote lang="{code}">{out}</blockquote>\n        <figcaption>{html.escape(source)}</figcaption>\n      </figure>'
	)


def clip(number, name, themes, x, label):
	file = name + ("-dark" if themes else "")
	return (
		f'      <video class="{"" if number else "on"}" data-clip="{name}"{" data-themes" if themes else ""} style="object-position: {x} 50%" '
		f'poster="/media/{file}.webp" preload="none" muted playsinline aria-label="{html.escape(label)}"></video>'
	)


def icon(name):
	return (
		'<svg viewBox="0 0 24 24" aria-hidden="true">'
		+ "".join(re.findall(r"<path[^>]*/>", (HERE / "icons" / f"{name}.svg").read_text()))
		+ "</svg>"
	)


def logo():
	text = re.sub(r"\s*<title>.*?</title>\s*|\n\s*", "", (SITE / "img/lexiglance.svg").read_text())
	text = text.replace("#F5F1E8", "currentColor").replace("<svg ", '<svg aria-hidden="true" ')
	return re.sub(r'(<path fill="#F5A524" d="M118,124[^>]*/><path fill=)"currentColor"', r'\1"#F5F1E8"', text)


def eye():
	lids = re.findall(r'<path fill="#F5F1E8" d="(M[^"]+)"', (HERE / "symbol-reversed.svg").read_text())[:2]
	return (
		'<svg viewBox="17 55 222 146" fill="currentColor">' + "".join(f'<path d="{lid}"/>' for lid in lids) + "</svg>"
	)


def labelled(table):
	"""Give each cell the name of its column, which a phone shows in front of it."""
	names = re.findall(r"<th>(.*?)</th>", table[1])[1:]

	def row(match):
		name = iter(names)
		return re.sub("<td>", lambda _: f'<td data-of="{next(name)}">', match[0])

	return table[1] + re.sub(r"<tr>.*?</tr>", row, table[2], flags=re.DOTALL)


def main():
	parts = {
		"langs": "\n".join(
			f'    <button type="button" lang="{c}" data-for="{c}" aria-pressed="{"false" if i else "true"}">{t[0]}</button>'
			for i, (c, t) in enumerate(TEXTS.items())
		),
		"samples": "\n".join(sample(code, i > 0) for i, code in enumerate(TEXTS)),
		"clips": "\n".join(clip(i, *c) for i, c in enumerate(json.loads((HERE / "clips.json").read_text()))),
		"logo": logo(),
		"eye": eye(),
		"cup": icon("kofi"),
		"windows": icon("windows"),
		"linux": icon("linux"),
		"apple": icon("apple"),
		"credits": (HERE / "credits.html").read_text().strip(),
	}
	layout = (HERE / "layout.html").read_text()

	def render(body, values):
		text = layout.replace("{{main}}", body)
		for key, value in {**parts, **values}.items():
			text = text.replace("{{" + key + "}}", value)
		assert "{{" not in text, re.findall(r"\{\{.*?\}\}", text)
		return text

	urls = []
	for name, path, crumb, title, description, shared, shared_text in PAGES:
		body = (HERE / "pages" / f"{name}.html").read_text().rstrip()
		if name != "index":
			body = re.sub(r"(<thead>.*?</thead>)(.*?</table>)", labelled, body, flags=re.DOTALL)
		modified = lastmod(page_sources(name))
		text = render(
			body,
			{
				"title": title,
				"robots": ROBOTS_INDEX,
				"meta": page_meta(path, description, shared or title, shared_text or description),
				"head": json_ld(name, path, crumb, title, description),
			},
		)
		if path != "/":
			text = text.replace(f'    <a href="{path}">', f'    <a href="{path}" aria-current="page">', 1)
		out = SITE / path.strip("/") / "index.html"
		out.parent.mkdir(exist_ok=True)
		out.write_text(text)
		urls.append(f"  <url><loc>{HOME}{path}</loc><lastmod>{modified}</lastmod></url>\n")

	not_found = render(
		(HERE / "pages" / "404.html").read_text().rstrip(),
		{"title": "Page not found: Lexiglance", "robots": "noindex", "meta": "", "head": ""},
	)
	(SITE / "404.html").write_text(not_found)
	(SITE / "sitemap.xml").write_text(
		f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{"".join(urls)}</urlset>\n'
	)


if __name__ == "__main__":
	main()
