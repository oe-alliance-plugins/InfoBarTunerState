# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from Components.ActionMap import HelpableActionMap
from Components.config import config
from Components.Sources.StaticText import StaticText
from Screens.MessageBox import MessageBox
from Screens.Setup import Setup

from . import PluginLanguageDomain, _


class InfoBarTunerStateSetup(Setup):
	def __init__(self, session):
		# The language domain without a keyword: updatepot.sh searches the sources for its assignment.
		Setup.__init__(self, session, "InfoBarTunerState", "Extensions/InfoBarTunerState", PluginLanguageDomain)
		for color in ("yellow", "blue"):  # The first color button that the image does not use itself.
			if f"key_{color}" not in self:
				self[f"key_{color}"] = StaticText(_("Info"))
				self["aboutActions"] = HelpableActionMap(self, ["ColorActions"], {
					color: (self.openAbout, _("Show information about the plugin"))
				}, prio=0, description=_("InfoBarTunerState"))
				break

	def createSetup(self):
		Setup.createSetup(self, appendItems=self.fieldItems() if config.infobartunerstate.enabled.value else None)

	def fieldItems(self):
		fields = list(config.infobartunerstate.fields.dict().values())
		widths = list(config.infobartunerstate.fieldswidth.dict().values())
		items = [(_("Fields"),)]
		items.extend([(_("Field %d content") % index, x, _("Select what is shown in this column.")) for index, x in enumerate(fields)])
		items.append((_("Field widths"),))
		items.extend([(_("Field %d width") % index, x, _("Fixed width of this column in pixels. With 0 the column is as wide as its longest text. Not used for the icon, the picon and the progress bar.")) for index, x in enumerate(widths)])
		return items

	def keySave(self):
		values = [x.value for x in config.infobartunerstate.fields.dict().values()]
		errors = []
		for value, text in (
			("Name", _("Only one Name field allowed:")),
			("TypeIcon", _("Only one Icon field allowed:")),
			("Picon", _("Only one Picon field allowed:")),
			("TimerProgressGraphical", _("Only one Graphical Progress field allowed:"))
		):
			used = [str(index) for index, x in enumerate(values) if x == value]
			if len(used) > 1:
				errors.append(f"{text} {', '.join(used)}")
		if errors:
			self.session.open(MessageBox, "\n".join(errors), MessageBox.TYPE_ERROR, 5)
		else:
			Setup.keySave(self)

	def openAbout(self):
		from .about import InfoBarTunerStateAbout  # Only loaded when it is opened.
		self.session.open(InfoBarTunerStateAbout)
