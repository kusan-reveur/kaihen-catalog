#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Checks catalog.json. Needs nothing but Python 3.9 or newer.

  check.py                   the format, without a connection
  check.py --github          also whether each project has a release that can be installed
  check.py --zip PLUGIN ZIP  also what KaiHEN Manager does with each file of a release's zip,
                             which you have downloaded
"""
import json
import os
import pathlib
import re
import sys
import urllib.request
import zipfile

CATALOG = pathlib.Path(__file__).with_name("catalog.json")
MAX_SIZE = 0xFFFF
MAX_KAIHEN, MAX_PLUGINS, MAX_ALSO = 16, 32, 8
REPOSITORY = re.compile(r"[A-Za-z0-9-]{1,39}/(?!\.+$)[A-Za-z0-9._-]{1,100}")
NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*")
LONGEST = {"plugin": 63, "app": 56, "nro": 56}
ENDS = {"plugin": (".zip", ".nso"), "app": ".nro"}
PLACE = re.compile(r"[A-Za-z0-9._ -]+")
# The most bytes that a text can have. The app takes longer ones, but its list cuts them off.
TEXTS = {"name": 39, "author": 39, "about": 40, "after": 48, "warning": 239}
ABOUT_KAIHEN = 70
MAX_TIPS = 48
MAX_TIPS_EACH = 5  # The screen has no room for more, and Sphaira's has a row more.
TIP_TEXTS = {"for": 39, "title": 39, "text": 95, "plugin": 63}
MAX_AVOID = 32
AVOID_TEXTS = {"for": 39, "version": 31, "why": 60}
# Tips and versions to avoid can also be about these, which are not in the list.
BUILT_IN = {"Sphaira": {"repository": "NaGaa95/sphaira", "file": "sphaira.zip"},
            "Ultrahand": {"repository": "ppkantorski/Ultrahand-Overlay", "file": "sdout-ounce.zip"}}
# KaiHEN Manager installs Ultrahand and Sphaira itself, and kaiHEN has a LayeredFS of its own.
TAKEN = {"plugin": {"nx-ovlloader", "layeredfs"}, "app": {"sphaira"},
         "nro": {"hbmenu.nro", "ounceshell.nro"}}
problems = []


def problem(where, text):
    problems.append(f"{where}: {text}")


def check_keys(where, entry, needed, optional):
    if not isinstance(entry, dict):
        problem(where, "is no object")
        return False
    for key in needed - entry.keys():
        problem(where, f'has no "{key}"')
    for key in entry.keys() - needed - optional:
        problem(where, f'has an unknown "{key}"')
    for key in entry.keys() - {"also"}:
        if not isinstance(entry[key], str) or not entry[key]:
            problem(where, f'"{key}" is no text')
            return False
    for key in TEXTS.keys() & entry.keys():
        text = entry[key]
        limit = ABOUT_KAIHEN if key == "about" and "name" not in needed else TEXTS[key]
        if len(text.encode()) > limit:
            problem(where, f'"{key}" is longer than {limit} bytes')
        if not text.isprintable() or text != text.strip():
            problem(where, f'"{key}" has line breaks, tabs, or spaces around it')
        if key != "warning" and text.endswith("."):
            problem(where, f'"{key}" ends with a period: the app adds it')
    if "repository" in entry and not REPOSITORY.fullmatch(entry["repository"]):
        problem(where, '"repository" is not OWNER/NAME')
    return not needed - entry.keys()


def check_place(where, place):
    parts = place.lower().rstrip("/").split("/") if isinstance(place, str) else []
    if len(parts) < 2 or parts[0] != "switch" or place.endswith("//") or \
            not all(PLACE.fullmatch(part) and part.strip(".") for part in parts):
        problem(where, f'"also": {place!r} is not in a folder or a file below switch/')
    elif parts[1].startswith("kaihen-manager") or parts[-1] == "ovlmenu.ovl" or \
            (len(parts) == 2 and parts[1] in (".overlays", ".packages")):
        problem(where, f'"also": {place!r} belongs to others')


def check_unique(where, values):
    seen = set()
    for value in values:
        if value.lower() in seen:
            problem(where, f"{value} is there twice")
        seen.add(value.lower())


def check_format(catalog):
    if CATALOG.stat().st_size > MAX_SIZE:
        problem("catalog.json", f"is larger than {MAX_SIZE} bytes")
    if catalog.get("format") != 1:
        problem("catalog.json", '"format" is not 1')
    for key in catalog.keys() - {"format", "kaihen", "apps", "plugins", "tips", "avoid"}:
        problem("catalog.json", f'has an unknown "{key}"')
    kaihen, apps, plugins = (catalog.get(key, []) for key in ("kaihen", "apps", "plugins"))
    if len(kaihen) > MAX_KAIHEN or len(apps) + len(plugins) > MAX_PLUGINS:
        problem("catalog.json",
                f"has more than {MAX_KAIHEN} kaiHENs, or {MAX_PLUGINS} apps and plugins")
    good_kaihen = [entry for i, entry in enumerate(kaihen)
                   if check_keys(f"kaihen {i + 1}", entry, {"repository"}, {"about"})]
    check_unique("kaihen", [entry["repository"] for entry in good_kaihen])
    good_apps, good_plugins = check_entries("app", apps), check_entries("plugin", plugins)
    names = BUILT_IN.keys() | {entry["name"] for entry in good_apps + good_plugins}
    check_tips(catalog.get("tips", []), names)
    return good_kaihen, good_apps, good_plugins, check_avoid(catalog.get("avoid", []), names)


def check_tips(tips, names):
    if len(tips) > MAX_TIPS:
        problem("tips", f"are more than {MAX_TIPS}")
    for i, tip in enumerate(tips):
        where = f"tip {i + 1}"
        if not isinstance(tip, dict) or not {"for", "title", "text"} <= tip.keys() <= TIP_TEXTS.keys():
            problem(where, 'needs "for", "title" and "text", and can have "plugin"')
            continue
        for key, text in tip.items():
            if not isinstance(text, str) or not text or len(text.encode()) > TIP_TEXTS[key] or \
                    not text.isprintable() or text != text.strip() or text.endswith("."):
                problem(where, f'"{key}" must be a line of at most {TIP_TEXTS[key]} bytes, '
                        "without a period at the end")
        if tip["for"] not in names:
            problem(where, f'"for" is not the name of an app or a plugin: {tip["for"]}')
            continue
        most = MAX_TIPS_EACH - (tip["for"] == "Sphaira")
        if sum(isinstance(other, dict) and other.get("for") == tip["for"]
               for other in tips[:i]) == most:
            problem(where, f'is one more than the {most} that {tip["for"]} can have')


def check_avoid(avoid, names):
    good = []
    if len(avoid) > MAX_AVOID:
        problem("avoid", f"has more than {MAX_AVOID}")
    for i, entry in enumerate(avoid):
        where = f"avoid {i + 1}"
        if not isinstance(entry, dict) or entry.keys() != AVOID_TEXTS.keys():
            problem(where, 'needs "for", "version" and "why", and nothing else')
            continue
        before = len(problems)
        for key, text in entry.items():
            if not isinstance(text, str) or not text or len(text.encode()) > AVOID_TEXTS[key] or \
                    not text.isprintable() or text != text.strip() or text.endswith("."):
                problem(where, f'"{key}" must be a line of at most {AVOID_TEXTS[key]} bytes, '
                        "without a period at the end")
        if entry["for"] not in names:
            problem(where, f'"for" is not the name of an app or a plugin: {entry["for"]}')
        if any((other["for"], bare(other["version"])) == (entry["for"], bare(entry["version"]))
               for other in good if isinstance(entry["version"], str)):
            problem(where, f'{entry["for"]} {entry["version"]} is there twice')
        if len(problems) == before:
            good.append(entry)
    return good


def bare(tag):
    """As the app compares them: v1.1.0 is 1.1.0."""
    return re.sub(r"^[vV](?=[0-9])", "", tag)


def check_entries(kind, entries):
    good = []
    for i, entry in enumerate(entries):
        # An app that is one file in /switch has "nro" instead.
        key = "nro" if kind == "app" and isinstance(entry, dict) and "nro" in entry else kind
        where = entry.get(key, f"{kind} {i + 1}") if isinstance(entry, dict) else f"{kind} {i + 1}"
        if not check_keys(where, entry, {key, "name", "author", "repository", "file", "about"},
                          {"after", "warning"} | ({"also"} if kind == "plugin" else set())):
            continue
        name = entry[key]
        if not NAME.fullmatch(name) or len(name) > LONGEST[key] or name.lower() in TAKEN[key] or \
                (kind == "app" and (name.lower().startswith("kaihen-manager") or
                                    name.endswith(".nro") != (key == "nro"))):
            problem(where, f'"{key}" cannot be the name of one')
        file = entry["file"]
        if file.count("*") > 1 or not file.endswith(ENDS[kind]) or "/" in file or \
                len(file.encode()) > 127:
            problem(where, '"file" must be a name with at most one *, which ends with ' +
                    " or ".join([ENDS[kind]] if kind == "app" else ENDS[kind]))
        also = entry.get("also", [])
        if not isinstance(also, list) or len(also) > MAX_ALSO:
            problem(where, f'"also" is no list of at most {MAX_ALSO} places')
            continue
        for place in also:
            check_place(where, place)
        good.append(entry)
    check_unique(kind + "s", [entry.get("nro") or entry[kind] for entry in good])
    return good


def fits(pattern, name):
    begin, star, end = pattern.partition("*")
    if not star:
        return name == pattern
    return len(name) >= len(begin) + len(end) and name.startswith(begin) and name.endswith(end)


def check_github(kaihen, plugins, avoid):
    def releases(repository):
        request = urllib.request.Request(
            f"https://api.github.com/repos/{repository}/releases?per_page=20",
            headers={"User-Agent": "kaihen-catalog-check"})
        # GitHub allows more questions per hour with a token, such as from "gh auth token".
        if os.environ.get("GITHUB_TOKEN"):
            request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(request, timeout=20) as answer:
            return json.load(answer)

    # The built-in ones only when the list says to avoid a version of them.
    plugins = plugins + [{"name": name, **entry} for name, entry in BUILT_IN.items()
                         if any(bad["for"] == name for bad in avoid)]
    for entry, pattern in [(e, "*.zip") for e in kaihen] + [(e, e["file"]) for e in plugins]:
        try:
            found = [(release, asset) for release in releases(entry["repository"])
                     for asset in release["assets"] if fits(pattern, asset["name"])]
        except OSError as error:
            problem(entry["repository"], f"GitHub says: {error}")
            continue
        if not found:
            problem(entry["repository"], f"has no release with {pattern}")
            continue
        found.sort(key=lambda item: (not item[0]["prerelease"], item[0]["published_at"]))
        for bad in [bad for bad in avoid if bad["for"] == entry.get("name")]:
            good = [item for item in found
                    if bare(item[0]["tag_name"]) != bare(bad["version"])]
            if len(good) == len(found):
                problem(bad["for"], f'has no release {bad["version"]} among the last 20: '
                        'take it out of "avoid"')
            found = good
        if not found:
            problem(entry["repository"], 'has only releases that are in "avoid"')
            continue
        release, asset = found[-1]
        if not (asset["digest"] or "").startswith("sha256:"):
            problem(entry["repository"], f'{asset["name"]} has no SHA-256')
        if entry in plugins and sum(item[0] is release for item in found) > 1:
            problem(entry["repository"], f"{release['tag_name']} has more than one {pattern}")
        print(f"{entry['repository']}: {release['tag_name']}, {asset['name']}, "
              f"{asset['size'] / 1e6:.1f} MB")


def check_zip(entry, path):
    name = entry["plugin"].lower()
    folder, has_program = f"kaihen/plugins/{name}/", False
    with zipfile.ZipFile(path) as file:
        entries = [item.filename for item in file.infolist() if not item.is_dir()]
    for place in entries:
        lower = place.lower()
        if lower in (f"{folder}{name}.nso", f"kaihen/plugins/{name}.nso"):
            has_program, what = True, "the plugin"
        elif lower.startswith(folder + "flags/"):
            what = "left out: the user chooses the automatic start"
        elif lower.startswith(folder):
            what = "installed"
        elif any(lower.startswith(also.lower()) if also.endswith("/") else lower == also.lower()
                 for also in entry.get("also", [])):
            what = "installed"
        elif "/" not in place or lower.startswith("__macosx/"):
            what = "left out"
        else:
            what = 'REFUSED: not in "also"'
            problem(entry["plugin"], f"the zip has {place}, which the entry does not allow")
        print(f"{place}: {what}")
    if not has_program:
        problem(entry["plugin"], f'the zip has no {folder}{name}.nso')


def main():
    arguments = sys.argv[1:]
    if arguments not in ([], ["--github"]) and not (len(arguments) == 3 and arguments[0] == "--zip"):
        sys.exit(__doc__)
    kaihen, apps, plugins, avoid = check_format(json.loads(CATALOG.read_text(encoding="utf-8")))
    if arguments == ["--github"]:
        check_github(kaihen, apps + plugins, avoid)
    elif arguments:
        entry = next((e for e in plugins if e["plugin"] == arguments[1]), None)
        if not entry:
            sys.exit(f"There is no {arguments[1]} in the catalog.")
        check_zip(entry, arguments[2])
    for text in problems:
        print("PROBLEM", text)
    print(f"{len(kaihen)} kaiHENs, {len(apps)} apps, {len(plugins)} plugins, "
          f"{len(avoid)} versions to avoid, {len(problems)} problems")
    sys.exit(bool(problems))


main()
