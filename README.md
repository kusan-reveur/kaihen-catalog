# kaiHEN catalog

A list of [kaiHEN](https://github.com/ouncebrew/kaihen) forks and plugins for Switch 2. [KaiHEN Manager](https://github.com/kusan-reveur/kaihen-manager) reads it from version 2.9.0 on, so a new entry appears in the app without an update of the app.

> [!IMPORTANT]
> **We did not make what is listed here, and are not affiliated with its authors or with kaiHEN.** The list has only names, links and short texts. The files come from the releases of each project. An entry here does not mean that we have checked a project's code: a kaiHEN or a plugin can do anything on your console, and using one is at your own risk.

## What is in it

| kaiHEN | |
| --- | --- |
| [ouncebrew/kaihen](https://github.com/ouncebrew/kaihen) | The official one |
| [SeanHeuc/kaihen](https://github.com/SeanHeuc/kaihen) | A fork |
| [Ben216k/kaihen](https://github.com/Ben216k/kaihen) | A fork |

| Plugin | |
| --- | --- |
| [Discord Activity](https://github.com/Pyro1992/switch2-discord-activity) by Pyro1992 | Shows your game as your Discord status |

[Ultrahand](https://github.com/ppkantorski/Ultrahand-Overlay) is not in the list because KaiHEN Manager has its own installer for it. Homebrew apps may get a section later.

## Suggest an entry

[Open an issue](https://github.com/kusan-reveur/kaihen-catalog/issues) with a link to the project, or send a pull request that changes `catalog.json`. The project needs:

- releases on GitHub that anyone can download, with files for Switch 2
- for a plugin: a `NAME.nso`, or a zip that is laid out like the SD card, with `kaihen/plugins/NAME/NAME.nso` in it
- for a kaiHEN: a zip with kaiHEN's files, as in the official releases

If you are the author and do not want your project here, say so in an issue, and it goes.

## The format

`catalog.json` has `"format": 1` and two lists. A program must ignore keys and sections that it does not know. It should ignore the whole file when `format` is another number.

`kaihen`:

| Key | |
| --- | --- |
| `repository` | `OWNER/NAME` on GitHub |
| `about` | Optional. What is special about it, in at most 70 characters |

`plugins`:

| Key | |
| --- | --- |
| `plugin` | Its name for kaiHEN: that of its folder in `/kaihen/plugins` |
| `name` | Its name for people |
| `author` | Who makes it |
| `repository` | `OWNER/NAME` on GitHub |
| `file` | The release's file, a `.zip` or `.nso`. One `*` stands for any text, such as a version |
| `also` | Optional. What the zip has outside the plugin's own folder: files, or folders with a `/` at the end, all below `switch/` |
| `about` | What it does, in at most 40 characters |
| `after` | Optional. What to do once it is installed, in at most 48 characters |
| `warning` | Optional. What people should know before they install it, such as which servers it talks to |

All texts are in English. `about` and `after` have no period at the end.

KaiHEN Manager takes the newest release that has the file, and a prerelease only when there is no other. It installs the plugin's folder and what `also` names. **When the zip has files anywhere else, it installs nothing**, so a new release cannot put files in other places unnoticed. Texts at the top of the zip, such as a README, are left out.

## Check a change

`check.py` needs only Python:

```sh
python3 check.py                    # the format
python3 check.py --github           # each project has a release with the file
python3 check.py --zip PLUGIN ZIP   # what happens with each file of a zip that you downloaded
```

Run all three before you add a plugin, and read what its page says about servers, accounts and settings for the `warning`.

A change counts as soon as it is on `main`: the app gets the file from there when it opens. GitHub can go on sending the old one for about five minutes.

## License

[GPL-2.0-only](LICENSE)
