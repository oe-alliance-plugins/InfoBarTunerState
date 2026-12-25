# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from Components.config import ConfigEnableDisable, ConfigSelection, ConfigSelectionNumber, ConfigSubsection, ConfigYesNo, config
from Components.PluginComponent import plugins
from Plugins.Plugin import PluginDescriptor

from . import _

# Only the settings and the menu entries are loaded with this file. The modules of the plugin are imported when they are
# needed: the monitor when the plugin is enabled, the windows, the settings and the information screen when they are opened.

FIELD_CHOICES = [
	("TypeIcon", _("Type (Icon)")),
	("TypeText", _("Type (Text)")),
	("Picon", _("Picon")),
	("Tuner", _("Tuner")),
	("TunerType", _("Tuner Type")),
	("Number", _("Channel Number")),
	("Channel", _("Channel Name")),
	("Name", _("Name")),
	("TimeLeftDuration", _("Time Left / Duration")),
	("TimeLeft", _("Time Left")),
	("TimeElapsed", _("Time Elapsed")),
	("Begin", _("Begin")),
	("End", _("End")),
	("BeginEnd", _("Begin / End")),
	("Duration", _("Duration")),
	("TimerProgressGraphical", _("Timer Progress (Graphical)")),
	("TimerProgressText", _("Timer Progress (Text)")),
	("TimerDestination", _("Destination")),
	("StreamClient", _("Stream Client")),
	("StreamClientPort", _("Stream Client with Port")),
	("DestinationStreamClient", _("Destination / Client")),
	("FileSize", _("File Size")),
	("FreeSpace", _("Free Space")),
	("None", _("None"))
]
DATE_CHOICES = [
	("%H:%M", _("HH:MM")),
	("%d.%m %H:%M", _("DD.MM HH:MM")),
	("%d.%m. %H:%M", _("DD.MM. HH:MM")),
	("%m/%d %H:%M", _("MM/DD HH:MM")),
	("%d.%m.%Y %H:%M", _("DD.MM.YYYY HH:MM")),
	("%Y/%m/%d %H:%M", _("YYYY/MM/DD HH:MM")),
	("%H:%M %d.%m", _("HH:MM DD.MM")),
	("%H:%M %m/%d", _("HH:MM MM/DD")),
	("%H:%M %d.%m.%Y", _("HH:MM DD.MM.YYYY")),
	("%H:%M %Y/%m/%d", _("HH:MM YYYY/MM/DD")),
	("%a %d.%m. %H:%M", _("WD DD.MM. HH:MM")),
	("%a, %d.%m. %H:%M", _("WD, DD.MM. HH:MM")),
	("-    %H:%M", _("-    HH:MM"))
]
EVENT_CHOICES = [
	("startend", _("Start and end")),
	("start", _("Start only")),
	("end", _("End only"))
]
FIELD_DEFAULTS = {
	"a": "TypeIcon",
	"b": "Tuner",
	"c": "Number",
	"d": "Channel",
	"e": "Name",
	"f": "TimerProgressGraphical",
	"g": "TimeLeftDuration",
	"h": "StreamClient",
	"i": "None",
	"j": "None"
}

config.infobartunerstate = ConfigSubsection()
config.infobartunerstate.enabled = ConfigEnableDisable(default=True)
config.infobartunerstate.extensions_menu_show = ConfigYesNo(default=True)
config.infobartunerstate.extensions_menu_setup = ConfigYesNo(default=False)
config.infobartunerstate.show_infobar = ConfigYesNo(default=True)
config.infobartunerstate.show_events = ConfigYesNo(default=True)
config.infobartunerstate.event_types = ConfigSelection(default="startend", choices=EVENT_CHOICES)
config.infobartunerstate.show_streams = ConfigYesNo(default=True)
config.infobartunerstate.show_live = ConfigYesNo(default=False)
config.infobartunerstate.show_pip = ConfigYesNo(default=False)
config.infobartunerstate.show_overwrite = ConfigYesNo(default=False)
config.infobartunerstate.time_format_begin = ConfigSelection(default="%H:%M", choices=DATE_CHOICES)
config.infobartunerstate.time_format_end = ConfigSelection(default="%H:%M", choices=DATE_CHOICES)
config.infobartunerstate.number_pending_records = ConfigSelectionNumber(0, 10, 1, default=1)
config.infobartunerstate.pending_hours = ConfigSelectionNumber(0, 168, 1, default=0)
config.infobartunerstate.number_finished_records = ConfigSelectionNumber(0, 10, 1, default=5)
config.infobartunerstate.timeout_finished_records = ConfigSelectionNumber(0, 600, 10, default=60)
config.infobartunerstate.fields = ConfigSubsection()
config.infobartunerstate.fieldswidth = ConfigSubsection()
for key, default in FIELD_DEFAULTS.items():
	setattr(config.infobartunerstate.fields, key, ConfigSelection(default=default, choices=FIELD_CHOICES))
	setattr(config.infobartunerstate.fieldswidth, key, ConfigSelectionNumber(0, 1000, 1, default=0))
config.infobartunerstate.offset_horizontal = ConfigSelectionNumber(-1000, 1000, 1, default=0)
config.infobartunerstate.offset_vertical = ConfigSelectionNumber(-1000, 1000, 1, default=0)
config.infobartunerstate.offset_padding = ConfigSelectionNumber(-1000, 1000, 1, default=0)
config.infobartunerstate.offset_spacing = ConfigSelectionNumber(-1000, 1000, 1, default=0)
config.infobartunerstate.offset_rightside = ConfigSelectionNumber(-1000, 1000, 1, default=0)
config.infobartunerstate.placeholder_pogressbar = ConfigYesNo(default=True)
config.infobartunerstate.variable_field_width = ConfigYesNo(default=True)
config.infobartunerstate.list_goesup = ConfigYesNo(default=False)
config.infobartunerstate.infobar_timeout = ConfigSelectionNumber(0, 100, 1, default=0)
config.infobartunerstate.background_transparency = ConfigYesNo(default=False)


class TunerStateControl:
	"""Starts and stops the monitor and keeps the extensions menu in step with the settings."""

	def __init__(self):
		self.session = None
		self.monitor = None

	def start(self, session):
		self.session = session
		self.applySettings()

	def applySettings(self, *args):  # Also the callback of the settings: Setup returns True when all menus are closed.
		if config.infobartunerstate.enabled.value:
			if self.monitor is None:
				from .monitor import TunerMonitor  # Not loaded while the plugin is disabled.
				self.monitor = TunerMonitor(self.session)
			self.monitor.applySettings()
		elif self.monitor:
			self.monitor.close()
			self.monitor = None
		self.updateExtensions()

	def extensions(self):
		enabled = config.infobartunerstate.enabled.value
		return (
			(enabled and config.infobartunerstate.extensions_menu_show.value, _("Show InfoBarTunerState"), show),
			(enabled and config.infobartunerstate.extensions_menu_setup.value, _("InfoBarTunerState Setup"), setupExtension)
		)

	def extensionDescriptor(self, name, function):
		return PluginDescriptor(name=name, description=name, where=PluginDescriptor.WHERE_EXTENSIONSMENU, needsRestart=False, fnc=function)

	def updateExtensions(self):
		for wanted, name, function in self.extensions():
			present = [x for x in plugins.getPlugins(PluginDescriptor.WHERE_EXTENSIONSMENU) if x.name == name]
			if wanted and not present:
				plugins.addPlugin(self.extensionDescriptor(name, function))
			elif not wanted:
				for plugin in present:
					plugins.removePlugin(plugin)

	def show(self, session):
		if self.monitor:
			self.monitor.showManually()
		else:
			from Screens.MessageBox import MessageBox  # Only needed for this message.
			session.open(MessageBox, _("InfoBarTunerState is disabled"), MessageBox.TYPE_INFO, 3)

	def openSetup(self, session):
		from .settings import InfoBarTunerStateSetup  # Only loaded when the settings are opened.
		self.session = self.session or session
		session.openWithCallback(self.applySettings, InfoBarTunerStateSetup)


control = TunerStateControl()


def start(reason, session=None, **kwargs):
	# No clean-up at the end of the session, it would break the movie player integration.
	if reason == 0 and session:
		control.start(session)


def show(session, **kwargs):
	control.show(session)


def setup(session, **kwargs):
	control.openSetup(session)


def setupExtension(session, **kwargs):  # Enigma2 compares plugins by their function, so every entry needs its own one.
	control.openSetup(session)


def Plugins(**kwargs):
	descriptors = [
		PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, needsRestart=False, fnc=start),
		PluginDescriptor(name=_("InfoBarTunerState"), description=_("InfoBarTunerState configuration"), where=PluginDescriptor.WHERE_PLUGINMENU, needsRestart=False, icon="plugin.png", fnc=setup)
	]
	descriptors.extend([control.extensionDescriptor(name, function) for wanted, name, function in control.extensions() if wanted])
	return descriptors
