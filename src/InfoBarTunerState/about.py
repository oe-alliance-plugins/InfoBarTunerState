# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from os.path import join

from Components.ActionMap import ActionMap
from Components.config import config
from Components.Label import Label
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.Directories import SCOPE_PLUGINS, fileExists, resolveFilename

from . import PLUGINPATH, _, __version__


class InfoBarTunerStateAbout(Screen):
	"""Usage, icons, status and contributors. For skinners: "title", "usage", "legend0" to "legend6", "status", "credits"."""

	ICONS = ("record", "stream", "record_finished", "finished", "clock", "live", "pip")
	LEGEND_COLUMNS = 4
	AUTHOR = "betonme"
	CONTRIBUTORS = "jbleyel, Masta2002, Mr.Servo, revil-O, WXbet"
	LICENSE = "GPLv2 or later"
	SOURCE = "github.com/oe-alliance-plugins/InfoBarTunerState"

	def __init__(self, session):
		Screen.__init__(self, session)
		self.skin = self.buildSkin()
		self.skinName = "InfoBarTunerStateAbout"
		self.setTitle(_("About InfoBarTunerState"))
		self["title"] = Label(f"InfoBarTunerState {__version__}\n{_('Shows recordings, streams and timers next to the infobar')}")
		self["usage"] = Label(self.usageText())
		legend = (_("Recording"), _("Stream"), _("Recording finished"), _("Stream finished"), _("Timer"), _("Live TV"), _("PiP"))
		for index, text in enumerate(legend):
			self[f"legend{index}"] = Label(text)
		self["status"] = Label(self.statusText())
		self["credits"] = Label(self.creditsText())
		self["key_red"] = StaticText(_("Close"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions"], {
			"ok": self.close,
			"cancel": self.close,
			"red": self.close
		})

	def buildSkin(self):  # Old names of the attributes: OpenViX does not know the new ones.
		legend = []
		for index, icon in enumerate(self.ICONS):
			x = 20 + index % self.LEGEND_COLUMNS * 215
			y = 240 + index // self.LEGEND_COLUMNS * 36
			legend.append(f'<ePixmap pixmap="{join(PLUGINPATH, "icons_wqhd", icon)}.png" position="{x},{y}" size="28,28" alphatest="blend" scale="1" />')
			legend.append(f'<widget name="legend{index}" position="{x + 36},{y}" size="175,28" font="Regular;18" valign="center" noWrap="1" />')
		return f"""
	<screen name="InfoBarTunerStateAbout" position="center,center" size="900,560" resolution="1280,720">
		<ePixmap pixmap="{join(PLUGINPATH, "plugin.png")}" position="20,20" size="100,40" alphatest="blend" scale="1" />
		<widget name="title" position="140,10" size="740,60" font="Regular;22" valign="center" />
		<widget name="usage" position="20,84" size="860,144" font="Regular;20" />
		{"".join(legend)}
		<widget name="status" position="20,324" size="860,84" font="Regular;20" />
		<widget name="credits" position="20,418" size="860,84" font="Regular;20" />
		<widget source="key_red" render="Label" position="10,510" size="180,40" font="Regular;20" valign="center" halign="center" backgroundColor="#009f1313" foregroundColor="#00ffffff" />
	</screen>"""

	def usageText(self):
		settings = config.infobartunerstate
		lines = []
		if not settings.enabled.value:
			lines.append(_("The plugin is disabled."))
		else:
			if settings.show_infobar.value:
				lines.append(_("The list appears together with the infobar."))
			if settings.show_events.value:
				lines.append(_("It also appears for a moment when a recording or a stream starts or ends."))
			if settings.extensions_menu_show.value:
				lines.append(_("Show it by hand: extensions menu, 'Show InfoBarTunerState'."))
			else:
				lines.append(_("To show it by hand, add it to the extensions menu in the settings."))
		return "\n".join(lines)

	def statusText(self):
		settings = config.infobartunerstate
		sources = [_("Recordings")]
		if settings.number_pending_records.value:
			sources.append(_("Timers"))
		for setting, name in ((settings.show_streams, _("Streams")), (settings.show_live, _("Live TV")), (settings.show_pip, _("PiP"))):
			if setting.value:
				sources.append(name)
		vps = resolveFilename(SCOPE_PLUGINS, "SystemPlugins/vps/plugin")
		installed = any(fileExists(f"{vps}{x}") for x in (".py", ".pyc"))
		return "\n".join((
			_("Shown: %s") % (", ".join(sources) if settings.enabled.value else _("None")),
			_("VPS plugin: %s") % (_("installed") if installed else _("not installed"))
		))

	def creditsText(self):
		return "\n".join((
			_("Author: %s, contributors: %s") % (self.AUTHOR, self.CONTRIBUTORS),
			_("License: %s") % self.LICENSE,
			_("Source code: %s") % self.SOURCE
		))
