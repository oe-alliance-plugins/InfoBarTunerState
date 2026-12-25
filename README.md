

# <p align="center">InfoBarTunerState Plugin for Enigma2 (E²)</p>

<p align="center">
  <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState"><img alt="Repository size" src="https://img.shields.io/github/repo-size/oe-alliance-plugins/InfoBarTunerState.svg"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/InfoBarTunerState"><img alt="Views" src="https://api.visitorbadge.io/api/visitors?path=https://github.com/oe-alliance-plugins/InfoBarTunerState&label=Views&countColor=blue&style=flat"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/InfoBarTunerState"><img alt="Visitors today" src="https://api.visitorbadge.io/api/daily?path=https://github.com/oe-alliance-plugins/InfoBarTunerState&label=Visitors%20Today&countColor=blue&style=flat"></a>
</p>

---

### 📦 Overview

Shows recordings, streams and timers with their tuner in a list next to the infobar.

**Key features**
- **Rows:** running and finished recordings, streams and the next timers, optionally live TV and picture in picture
- **Columns:** ten fields, for example icon, picon, tuner, service, name, progress, time left, client, free space
- **When:** together with the infobar, when a recording or a stream starts or ends, or from the extensions menu
- **Settings:** content, times, field widths and position can be changed in the setup

**For skinners**

The screen is `TunerState_v2`, or `TunerState` when the skin does not have it. One screen is one row.
- `padding` and `spacing` of the screen are the left edge and the space between the columns
- `Type` takes the pixmaps record, stream, finished, info, live, unknown, clock (timer), pip, record_finished; with only the first four, the information icon is used for the other kinds
- `picon`, `Progress` and `Type` need a size, `Field0` to `Field9` a font and `noWrap="1"`; the plugin places them
- `Background` and `picon` can be left out

Package: `enigma2-plugin-extensions-infobartunerstate`

---

<div align="center">
<table>
  <tr>
    <td><b>🏗️ Build</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/buildbot.yml"><img alt="Build" src="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/buildbot.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/compile.yml"><img alt="Compile" src="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/compile.yml/badge.svg"></a>
      <br>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/pylint.yml"><img alt="Lint" src="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/pylint.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/ruff.yml"><img alt="Ruff" src="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/ruff.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/autotag.yml"><img alt="Autotag" src="https://github.com/oe-alliance-plugins/InfoBarTunerState/actions/workflows/autotag.yml/badge.svg"></a>
    </td>
  </tr>
  <tr>
    <td><b>🔍 Code quality</b></td>
    <td>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Quality Gate" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=alert_status"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Reliability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=reliability_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Security" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=security_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Maintainability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=sqale_rating"></a>
      <br>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Bugs" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=bugs"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Vulnerabilities" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=vulnerabilities"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Code smells" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=code_smells"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Duplicated lines" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=duplicated_lines_density"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="Lines of code" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_InfoBarTunerState&metric=ncloc"></a>
    </td>
  </tr>
  <tr>
    <td><b>📦 Releases</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/tags"><img alt="Latest version" src="https://img.shields.io/github/v/tag/oe-alliance-plugins/InfoBarTunerState?label=Latest%20version&color=darkviolet"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/releases/latest"><img alt="Release date" src="https://img.shields.io/github/release-date/oe-alliance-plugins/InfoBarTunerState?label=From&color=darkviolet"></a>
    </td>
  </tr>
  <tr>
    <td><b>📈 Activity</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/oe-alliance-plugins/InfoBarTunerState"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/commits"><img alt="Commits per year" src="https://img.shields.io/github/commit-activity/y/oe-alliance-plugins/InfoBarTunerState.svg?label=commits%2Fyear"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/commits"><img alt="Commits per month" src="https://img.shields.io/github/commit-activity/m/oe-alliance-plugins/InfoBarTunerState.svg?label=commits%2Fmonth"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/graphs/contributors"><img alt="Contributors" src="https://img.shields.io/github/contributors/oe-alliance-plugins/InfoBarTunerState?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🤝 Community</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/oe-alliance-plugins/InfoBarTunerState?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/forks"><img alt="Forks" src="https://img.shields.io/github/forks/oe-alliance-plugins/InfoBarTunerState?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/issues"><img alt="Issues" src="https://img.shields.io/github/issues/oe-alliance-plugins/InfoBarTunerState?color=blue&style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/InfoBarTunerState/pulls"><img alt="Pull requests welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🧾 Project</b></td>
    <td>
      <a href="LICENSE.txt"><img alt="License GPLv2 or later" src="https://img.shields.io/badge/License-GPLv2%2B-blue.svg"></a>
      <img alt="Platform Enigma2" src="https://img.shields.io/badge/Platform-Enigma2-orange.svg">
      <a href="https://python.org"><img alt="Python 3" src="https://img.shields.io/badge/Python-3.x-darkviolet.svg?style=flat"></a>
    </td>
  </tr>
</table>
<a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_InfoBarTunerState"><img alt="SonarQube Cloud" src="https://sonarcloud.io/images/project_badges/sonarcloud-light.svg"></a>
</div>

---

### 📜 License Information [![License: GPL v2 or later](https://img.shields.io/badge/License-GPLv2%2B-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)

This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation; either version 2 of the License, or (at your option) any later version.

This plugin is released under GPLv2 or (at your option) any later version. See [LICENSE](LICENSE.txt) for full details.

---

### 🙏 Credits

**🧑‍💻 Author**
- Original idea and created by **betonme**

**Special thanks**
- All contributors and testers
- Open source community
- Enigma2 developers

---

### 🤝 Contributing & Contact

InfoBarTunerState is created by users for users and we welcome every contribution. There are no highly paid developers. There are only users who have seen a problem and done their best to fix it. This means InfoBarTunerState will always need the contributions of users like you. How can you get involved?

For questions or feedback, feel free and please open an issue or contribute with a Pull Request!

Pull requests are very welcome for:
- **Coding:** Developers can help by fixing a bug, adding new features, Integration improvements, Feature enhancements
- **Localization:** Translate into your native language.
- **Helping users:** Our support process relies on enthusiastic contributors like you to help others.

Your contribution is very welcome! Follow these steps:

1. 🍴 Fork this repository
2. 🔄 Create a branch for your feature
3. 💻 Make your changes
4. ✅ Commit using conventional messages
5. 📤 Push to your branch
6. 🔍 Open a Pull Request

Enjoy and help us improve it today. :)

### 🚨 Disclaimer

The project author is not responsible for how this software is used by others. It is not intended to be used for accessing or distributing copyrighted materials without authorization.
Users are solely responsible for determining the legality of their actions.

This repository has no control over the streams, links, or the legality of the content provided by the different hosts (including all mirror sites). It is the end user's responsibility to ensure the legal use of these streams, and we strongly recommend verifying that the content complies with all applicable laws, including copyright laws and regulations of your country's jurisdiction before use.

---

### 🤝 Contributing Details

For detailed contributing guidelines including testing procedures and AI policy, please see [CONTRIBUTING.md](https://github.com/oe-alliance-plugins/.github/blob/main/docs/CONTRIBUTING.md).

---

⭐️ If you find this plugin useful, please give it a star on GitHub!
Thanks! ❤️ 💞 💖 ❤️‍🔥 💗
