# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from os.path import isfile, join
from time import localtime, strftime

from enigma import ePoint, eSize, getDesktop

from Components.config import config
from Components.Label import Label
from Components.Pixmap import MultiPixmap, Pixmap
from Components.ProgressBar import ProgressBar
from Components.Renderer.Picon import getPiconName
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import PLUGINPATH, _
from .entry import FINISHED, LIVE, MESSAGE, PIP, RECORD, STREAM, TIMER, TunerEntry

# For skinners: the screen is "TunerState_v2" or, when a skin does not have it, "TunerState". One screen is one row.
# - The attributes "padding" (left edge) and "spacing" (between the columns) of the screen are read by the plugin.
# - The widgets "Type", "picon", "Progress" and "Field0" to "Field9" are placed by the plugin, only their size (Type, picon,
#   Progress) and font (Field0 to Field9, noWrap="1" is needed) come from the skin. "Background" and "picon" can be left out.
# - The pixmaps of "Type": record, stream, finished, info, live, unknown, clock (timer), pip, record_finished. A skin with
#   only the first four shows the information icon for the other kinds.


class TunerRow(Screen):
	INFINITY = "∞"
	RESOLUTIONS = ((1280, "HD"), (1920, "FHD"))
	FIELDS = 10
	ALIGN_RIGHT = 2
	RIGHT_ALIGNED = {"Duration", "FileSize", "FreeSpace", "Number", "TimeElapsed", "TimeLeft", "TimeLeftDuration", "TimerProgressText"}
	SPECIAL_WIDGETS = {"TypeIcon": "Type", "Picon": "picon", "TimerProgressGraphical": "Progress"}
	ICON_RECORD, ICON_STREAM, ICON_FINISHED, ICON_INFO, ICON_LIVE, ICON_UNKNOWN, ICON_TIMER, ICON_PIP, ICON_RECORD_FINISHED = range(9)
	ICONS = {LIVE: ICON_LIVE, PIP: ICON_PIP, TIMER: ICON_TIMER, RECORD: ICON_RECORD, STREAM: ICON_STREAM, FINISHED: ICON_FINISHED, MESSAGE: ICON_INFO}

	def __init__(self, session):
		Screen.__init__(self, session)
		width = getDesktop(0).size().width()
		resolution = next((name for limit, name in self.RESOLUTIONS if width <= limit), "WQHD")
		with open(join(PLUGINPATH, f"skin_{resolution}.xml"), encoding="utf-8") as skin:
			self.skin = skin.read().replace("{picpath}", PLUGINPATH)
		self.skinName = ["TunerState_v2", "TunerState"]
		self["Background"] = Pixmap()
		self["Type"] = MultiPixmap()
		self["picon"] = Pixmap()
		self["Progress"] = ProgressBar()
		for index in range(self.FIELDS):
			self[f"Field{index}"] = Label()
		self.padding = 0
		self.spacing = 0
		self.piconName = ""
		self.outdated = False
		self.fields = [x.value for x in config.infobartunerstate.fields.dict().values()]
		self.onLayoutFinish.append(self.layoutFinished)

	def applySkin(self):
		attributes = dict(self.skinAttributes or [])
		resolution = attributes.get("resolution")
		factor = getDesktop(0).size().width() / int(resolution.split(",")[0]) if resolution else 1
		self.padding = int(int(attributes.get("padding", 0)) * factor)
		self.spacing = int(int(attributes.get("spacing", 0)) * factor)
		self.skinAttributes = [x for x in self.skinAttributes or [] if x[0] not in ("padding", "spacing")]
		picon = self["picon"].skinAttributes
		if picon is not None and not {"scale", "scaleFlags"} & {x[0] for x in picon}:
			picon.append(("scale", "1"))  # The picon is larger than the row, not every skin says so.
		return Screen.applySkin(self)

	def reloadSkin(self):  # The skin was changed without a restart: the display creates new rows, also for another resolution.
		self.outdated = True
		self.hide()

	def layoutFinished(self):
		if config.infobartunerstate.background_transparency.value:
			self["Background"].hide()
		for index, field in enumerate(self.fields):
			if field in self.RIGHT_ALIGNED:
				self[f"Field{index}"].instance.setHAlign(self.ALIGN_RIGHT)

	def widgetSize(self, name):
		size = self[name].instance.size()
		return size.width(), size.height()

	def rowHeight(self):
		return self.instance.size().height()

	def setEntry(self, entry):
		"""Fills the row and returns the widget and the width of every column."""
		if entry.kind == MESSAGE:
			fields = ["TypeIcon", "Name"] + ["None"] * (self.FIELDS - 2)  # Always readable, also without a field for the name.
		else:
			fields = self.fields
		columns = []
		for name in self.SPECIAL_WIDGETS.values():
			self[name].hide()
		for index, field in enumerate(fields):
			widget = f"Field{index}"
			special = self.SPECIAL_WIDGETS.get(field)
			self[widget].setText("" if special else self.fieldText(entry, field))
			if special:
				widget = special
				width = 0 if special in [x[0] for x in columns] else self.setSpecial(entry, special)
			else:
				width = self.textWidth(widget)
			columns.append((widget, width))
		return columns

	def textWidth(self, name):
		width = 0
		if self[name].getText():
			instance = self[name].instance
			instance.resize(eSize(getDesktop(0).size().width(), self.rowHeight()))  # Otherwise the size is calculated for the old width.
			width = int(max(instance.calculateSize().width(), 0) * 1.1)  # The calculated size is a little too small.
		return width

	def setSpecial(self, entry, name):
		width = self.widgetSize(name)[0]
		if name == "Type":
			self.setIcon(entry)
			self[name].show()
		elif name == "picon":
			if self[name].skinAttributes is None:  # Not in the skin.
				width = 0
			elif self.setPicon(entry):
				self[name].show()
		else:
			progress = entry.progress()
			if progress is not None:
				self[name].setValue(progress)
				self[name].show()
			elif not config.infobartunerstate.placeholder_pogressbar.value:
				width = 0
		return width

	def setIcon(self, entry):
		icon = self.ICON_RECORD_FINISHED if entry.finishedKind == RECORD else self.ICONS[entry.kind]
		available = max(len(self["Type"].pixmaps), len(getattr(self["Type"], "pixmapfiles", ())))  # OpenViX loads the pixmaps later.
		if 0 < available <= icon:
			icon = self.ICON_FINISHED if entry.kind == FINISHED else self.ICON_INFO
		self["Type"].setPixmapNum(icon)

	def setPicon(self, entry):
		piconName = entry.ref and getPiconName(entry.ref) or ""
		if piconName and piconName != self.piconName:
			picon = LoadPixmap(piconName, cached=False) if isfile(piconName) else None
			if picon:
				self["picon"].instance.setPixmap(picon)
			else:
				piconName = ""
		self.piconName = piconName
		return bool(piconName)

	def minutesText(self, minutes):
		return "" if minutes is None else _("%d Min") % minutes

	def timeText(self, timestamp, timeFormat):
		return strftime(timeFormat, localtime(timestamp)) if timestamp else ""

	def endText(self, entry):
		return self.INFINITY if entry.endless else self.timeText(entry.end, config.infobartunerstate.time_format_end.value)

	def beginEndText(self, entry):
		return " - ".join([x for x in (self.timeText(entry.begin, config.infobartunerstate.time_format_begin.value), self.endText(entry)) if x])

	def timeLeftText(self, entry, minutes):
		return self.INFINITY if entry.endless or entry.kind == STREAM else self.minutesText(minutes)

	def typeText(self, entry):
		return {LIVE: _("Live TV"), PIP: _("PiP"), TIMER: _("Timer"), RECORD: _("Record"), STREAM: _("Stream"), FINISHED: _("Finished")}.get(entry.kind, "")

	def fieldText(self, entry, field):
		match field:
			case "TypeText":
				text = self.typeText(entry)
			case "Tuner":
				text = entry.tuner or ("-" if entry.kind == FINISHED else "")
			case "TunerType":
				text = entry.tunerType or ("-" if entry.kind == FINISHED else "")
			case "Number":
				text = "" if entry.number is None else str(entry.number)
			case "Channel":
				text = entry.channel
			case "Name":
				text = entry.name
			case "TimeLeft":
				text = self.timeLeftText(entry, entry.timeLeft())
			case "TimeElapsed":
				text = self.minutesText(entry.timeElapsed())
			case "TimeLeftDuration":
				minutes = entry.timeLeft()
				text = self.timeLeftText(entry, entry.duration() if minutes is None else minutes)
			case "Begin":
				text = self.timeText(entry.begin, config.infobartunerstate.time_format_begin.value)
			case "End":
				text = self.endText(entry)
			case "BeginEnd":
				text = self.beginEndText(entry)
			case "Duration":
				text = self.minutesText(entry.duration())
			case "TimerProgressText":
				progress = entry.progress()
				text = "" if progress is None else f"{progress} %"
			case "TimerDestination":
				text = entry.destination
			case "StreamClient" | "StreamClientPort":  # The stream server does not report a port.
				text = entry.client
			case "DestinationStreamClient":
				text = entry.destination or entry.client
			case "FileSize":
				text = "" if entry.fileSize is None else _("%d MB") % entry.fileSize
			case "FreeSpace":
				text = "" if entry.freeSpace is None else _("%d GB") % entry.freeSpace
			case _:
				text = ""
		return text

	def arrange(self, columns, x, y, padding, spacing, maxWidth):
		height = self.rowHeight()
		offset = padding
		for name, width in columns:
			if width:
				instance = self[name].instance
				if name.startswith("Field"):
					instance.resize(eSize(width, height))
					instance.move(ePoint(offset, 0))
				else:
					instance.move(ePoint(offset, (height - self.widgetSize(name)[1]) // 2))
				offset += width + spacing
		width = max(min(offset, maxWidth), 1)
		if self["Background"].skinAttributes is not None:  # The right end of the picture is at the right end of the row.
			self["Background"].instance.move(ePoint(min(width - self.widgetSize("Background")[0], 0), 0))
		self.instance.resize(eSize(width, height))
		self.instance.move(ePoint(x, y))


class TunerDisplay:
	"""The rows on the screen. A row is used again for other entries, so no window is created when only the content changes."""

	def __init__(self, session):
		self.session = session
		self.rows = []
		self.position = (0, 0)
		desktop = getDesktop(0).size()
		self.desktopWidth = desktop.width()
		self.desktopHeight = desktop.height()

	def isOutdated(self):
		return any(x.outdated for x in self.rows)

	def getRow(self, index):
		if index == len(self.rows):
			row = self.session.instantiateDialog(TunerRow)
			if not self.rows:
				position = row.instance.position()
				self.position = (position.x(), position.y())
			self.rows.append(row)
		return self.rows[index]

	def showMessage(self, text):
		self.show([TunerEntry(MESSAGE, name=text)])

	def show(self, entries):
		settings = config.infobartunerstate
		first = self.getRow(0)
		height = first.rowHeight()
		x = self.position[0] + settings.offset_horizontal.value
		y = self.position[1] + settings.offset_vertical.value
		entries = entries[:max((self.desktopHeight - y) // max(height, 1), 1)]  # Only rows that fit on the screen.
		padding = first.padding + settings.offset_padding.value
		spacing = first.spacing + settings.offset_spacing.value
		columns = [self.getRow(index).setEntry(entry) for index, entry in enumerate(entries)]
		widths = [max(x) for x in zip(*[[x[1] for x in y] for y in columns])]
		if entries[0].kind != MESSAGE:
			widths = self.limitWidths(widths, x + padding + settings.offset_rightside.value, spacing)
		for index, rowColumns in enumerate(columns):
			row = self.rows[index]
			row.arrange([(name, widths[column]) for column, (name, width) in enumerate(rowColumns)], x, y, padding, spacing, self.desktopWidth - x)
			row.show()
			y += height
		for row in self.rows[len(entries):]:
			row.hide()

	def limitWidths(self, widths, used, spacing):
		settings = config.infobartunerstate
		fields = [x.value for x in settings.fields.dict().values()]
		fixedWidths = [x.value for x in settings.fieldswidth.dict().values()]
		for index, (field, fixedWidth) in enumerate(zip(fields, fixedWidths)):
			if fixedWidth and field != "None" and field not in TunerRow.SPECIAL_WIDGETS:
				widths[index] = fixedWidth
		if "Name" in fields:
			index = fields.index("Name")
			if not fixedWidths[index]:  # The name gets the space that the other fields leave.
				excess = used + sum(x + spacing for x in widths if x) - self.desktopWidth
				if excess > 0 or not settings.variable_field_width.value:
					widths[index] = max(widths[index] - excess, 0)
		return widths

	def hide(self):
		for row in self.rows:
			row.hide()

	def close(self):
		for row in self.rows:
			self.session.deleteDialog(row)
		self.rows.clear()
