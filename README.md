# kaiHEN catalog

The list of [kaiHEN](https://github.com/ouncebrew/kaihen) forks, plugins and homebrew apps for Switch 2 that [KaiHEN Manager](https://github.com/kusan-reveur/kaihen-manager) shows, from its version 3.0.0 on. Apps need 3.2.0, those with `nro` and `tips` 3.4.0, and `avoid` 3.6.0.

> [!IMPORTANT]
> **We did not make what is listed here, and have not checked it.** All of it can do anything on your console. Use it at your own risk.

**kaiHEN:** [ouncebrew](https://github.com/ouncebrew/kaihen) (official), [SeanHeuc](https://github.com/SeanHeuc/kaihen), [Ben216k](https://github.com/Ben216k/kaihen)

**Apps:** [SW2Transfer](https://github.com/Rodpad/SW2Transfer) by Rodpad, and [Civ-Autoloader](https://github.com/SeanHeuc/civ-autoloader) by SeanHeuc, only to update a Civ VII loader that you already have. Check first that the new loader supports your kaiHEN, then open the app to install it: hold R on a game, and open it in hbmenu. It has a [small risk of a brick](https://github.com/SeanHeuc/civ-autoloader/blob/main/BRICK_RISKS.md). [Sphaira](https://github.com/NaGaa95/sphaira) is built into the app.

**Plugins:** [Discord Activity](https://github.com/Pyro1992/switch2-discord-activity) by Pyro1992. [Ultrahand](https://github.com/ppkantorski/Ultrahand-Overlay) is built into the app.

## Suggest one

[Open an issue](https://github.com/kusan-reveur/kaihen-catalog/issues) with a link, or change `catalog.json` in a pull request. It needs public GitHub releases for Switch 2: a zip of kaiHEN, for a plugin a `NAME.nso` or a zip laid out like the SD card, or for an app a `NAME.nro` that has the version of the release in it.

Is it yours, and you do not want it here? Say so, and it goes.

## Format

`kaihen` entries have a `repository` (`OWNER/NAME`), and may have an `about` of up to 70 characters. `plugins` and `apps` entries have:

| Key | |
| --- | --- |
| `plugin` | Its folder's name in `/kaihen/plugins` |
| `app` | For an app instead: it is installed as `/switch/APP/APP.nro` |
| `nro` | For an app that is one file in `/switch`, in the place of `app`: `Name.nro` is installed as `/switch/Name.nro` |
| `name`, `author`, `repository` | Its name for people, who makes it, and `OWNER/NAME` |
| `file` | The release's `.zip` or `.nso`, or `.nro` for an app. One `*` stands for any text |
| `also` | Optional, not for apps: files and `folders/` in the zip outside the plugin's folder, only below `switch/`. The app refuses a zip with anything else |
| `about` | What it does, up to 40 characters, without a period |
| `after` | Optional: what to do after the installation, up to 48 characters, without a period. Not that one can open it |
| `warning` | Optional: what to know before, such as which servers it talks to |

`tips` are lines for the app's Info screen, at most 5 for each app or plugin and 4 for Sphaira, such as where an app has a setting: `for` (the `name` of what it is about, or Sphaira or Ultrahand), `title`, `text` of up to 95 characters, and optionally `plugin`, to also show whether that one is installed.

`avoid` has versions that do not work, only those whose problem was confirmed. The app offers the newest other one instead, and still lists them with the reason: `for` as in `tips`, `version` (the release's tag) and `why`, up to 60 characters, without a period. A new release is offered by itself, so an entry can stay.

Ignore keys and sections that you do not know, and the whole file if `format` is not 1.

Before a change, run:

```sh
python3 check.py                    # the format
python3 check.py --github           # the projects' releases
python3 check.py --zip PLUGIN ZIP   # what the app does with a downloaded zip
```

## License

[GPL-2.0-only](LICENSE)
