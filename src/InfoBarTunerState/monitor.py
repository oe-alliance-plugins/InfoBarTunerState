# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from collections import Counter
from datetime import datetime, timedelta
from os import readlink, statvfs
from os.path import dirname, getsize, islink, join, normpath
from socket import gethostbyaddr
from time import localtime, mktime, time
from twisted.internet.threads import deferToThread

from enigma import eEPGCache, eServiceCenter, eServiceReference, eStreamServer, eTimer, iPlayableService

from Components.config import config
from Components.NimManager import nimmanager
from Components.UsageConfig import preferredTimerPath
from Screens.InfoBar import InfoBar
from Screens.InfoBarGenerics import InfoBarShowHide
from ServiceReference import ServiceReference

from . import _
from .entry import FINISHED, LIVE, PIP, RECORD, STREAM, TIMER, TunerEntry


class InfoBarHook:
	"""Reports show and hide of every screen with an infobar, so also of the movie player."""

	SHOW = "_InfoBarShowHide__onShow"
	HIDE = "_InfoBarShowHide__onHide"

	def __init__(self):
		self.monitor = None
		self.replaced = {}

	def replace(self, name, callback):
		original = getattr(InfoBarShowHide, name, None)
		if original and name not in self.replaced:
			def wrapper(infoBar):
				original(infoBar)
				callback()

			self.replaced[name] = (original, wrapper)
			setattr(InfoBarShowHide, name, wrapper)

	def enable(self, monitor):
		self.monitor = monitor
		self.replace(self.SHOW, self.onShow)
		self.replace(self.HIDE, self.onHide)

	def disable(self):
		self.monitor = None  # Screens that are already open keep the replaced functions.
		for name, (original, wrapper) in list(self.replaced.items()):
			if getattr(InfoBarShowHide, name) is wrapper:  # Not when another plugin replaced it after us.
				setattr(InfoBarShowHide, name, original)
				del self.replaced[name]

	def onShow(self):
		if self.monitor:
			self.monitor.onInfoBarShow()

	def onHide(self):
		if self.monitor:
			self.monitor.onInfoBarHide()


infoBarHook = InfoBarHook()


class TunerMonitor:
	"""Watches recordings, streams, live TV and picture in picture. The windows are only created when there is something to show."""

	SHOW_DELAY = 10
	SOURCE_DELAY = 500
	UPDATE_INTERVAL = 60 * 1000
	STREAM_INTERVAL = 10 * 1000
	DEFAULT_TIMEOUT = 5
	LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost", ""}
	NETWORK_FILESYSTEMS = {"autofs", "cifs", "davfs", "fuse.curlftpfs", "fuse.davfs2", "fuse.rclone", "fuse.sshfs", "nfs", "nfs4", "smb3", "smbfs"}
	CONTROL_CHARACTERS = dict.fromkeys([*range(32), *range(127, 160)])

	def __init__(self, session):
		self.session = session
		self.epgCache = eEPGCache.getInstance()
		self.streamServer = eStreamServer.getInstance()
		self.streamSignal = getattr(self.streamServer, "streamStatusChanged", None)  # Only in openATV, other images are polled.
		self.streamSignalConnected = False
		self.display = None
		self.entries = []  # Recordings and streams, running or finished.
		self.clientNames = {}
		self.numbers = None  # Channel numbers, read once each time the display is opened.
		self.infoBar = None
		self.infoBarShown = False
		self.visible = False
		self.manual = False
		self.usedFields = set()
		self.showTimer = self.createTimer(self.refresh)
		self.hideTimer = self.createTimer(self.hideNow)
		self.updateTimer = self.createTimer(self.refresh)
		self.bindTimer = self.createTimer(self.bindInfoBar)
		self.streamTimer = self.createTimer(self.checkStreams)
		self.streamPollTimer = self.createTimer(self.checkStreams)

	def createTimer(self, function):
		timer = eTimer()
		timer.callback.append(function)
		return timer

	# Settings and events.

	def applySettings(self):
		self.usedFields = {x.value for x in config.infobartunerstate.fields.dict().values()}
		self.numbers = None
		for entry in self.entries:  # A field that is new in the settings needs its content.
			self.updateService(entry)
		self.addRunning()
		onStateChange = self.session.nav.RecordTimer.on_state_change
		if self.onRecordingEvent not in onStateChange:
			onStateChange.insert(0, self.onRecordingEvent)  # In front, a repeating timer is changed by later functions.
		self.bindPlayer(config.infobartunerstate.show_live.value)
		self.bindStreams(config.infobartunerstate.show_streams.value)
		self.unbindInfoBar()
		if config.infobartunerstate.show_infobar.value:
			self.bindInfoBar()
		if config.infobartunerstate.show_overwrite.value:
			infoBarHook.enable(self)
		else:
			infoBarHook.disable()
		self.hideNow()
		self.closeDisplay()  # The new settings need new windows.

	def closeDisplay(self):
		if self.display:
			self.display.close()
			self.display = None

	def close(self):
		onStateChange = self.session.nav.RecordTimer.on_state_change
		if self.onRecordingEvent in onStateChange:
			onStateChange.remove(self.onRecordingEvent)
		self.bindPlayer(False)
		self.bindStreams(False)
		self.unbindInfoBar()
		infoBarHook.disable()
		for timer in (self.showTimer, self.hideTimer, self.updateTimer, self.bindTimer, self.streamTimer, self.streamPollTimer):
			timer.stop()
			timer.callback.clear()  # Otherwise the timer and the monitor keep each other in memory.
		self.closeDisplay()
		self.entries.clear()

	def bindInfoBar(self):
		infoBar = InfoBar.instance
		if infoBar and getattr(infoBar, "onShow", None) is not None:  # A closed screen has lost its lists.
			self.bindTimer.stop()
			self.infoBar = infoBar
			infoBar.onShow.append(self.onInfoBarShow)
			infoBar.onHide.append(self.onInfoBarHide)
			infoBar.onClose.append(self.onInfoBarClose)
		else:  # The plugins are started before the infobar exists.
			self.bindTimer.start(1000, True)

	def unbindInfoBar(self):
		self.bindTimer.stop()
		self.infoBarShown = False
		if self.infoBar:
			self.infoBar.onShow.remove(self.onInfoBarShow)
			self.infoBar.onHide.remove(self.onInfoBarHide)
			self.infoBar.onClose.remove(self.onInfoBarClose)
			self.infoBar = None

	def bindPlayer(self, enabled):
		events = self.session.nav.event
		if enabled and self.onPlayerEvent not in events:
			events.append(self.onPlayerEvent)
		elif not enabled and self.onPlayerEvent in events:
			events.remove(self.onPlayerEvent)

	def bindStreams(self, enabled):
		if enabled:
			if self.streamSignal is None:
				self.streamPollTimer.start(self.STREAM_INTERVAL, False)
			elif not self.streamSignalConnected:
				self.streamSignal.get().append(self.onStreamEvent)
				self.streamSignalConnected = True
			self.updateStreams()
		else:
			self.streamPollTimer.stop()
			self.streamTimer.stop()
			if self.streamSignalConnected:
				self.streamSignal.get().remove(self.onStreamEvent)
				self.streamSignalConnected = False
			self.entries = [x for x in self.entries if STREAM not in (x.kind, x.finishedKind)]

	def onInfoBarShow(self):
		self.infoBarShown = True
		self.show(autoHide=not isinstance(self.session.current_dialog, InfoBarShowHide))  # Never stay on another screen.

	def onInfoBarHide(self):
		self.infoBarShown = False
		self.showTimer.stop()
		self.updateTimer.stop()
		self.hideTimer.start(self.SHOW_DELAY, True)

	def onInfoBarClose(self):  # OpenViX changes the skin without a restart: it closes the infobar and creates a new one.
		self.infoBar = None
		self.infoBarShown = False
		self.hideNow()
		self.closeDisplay()
		self.bindTimer.start(1000, True)

	def onPlayerEvent(self, event):
		if self.visible and event in (iPlayableService.evStart, iPlayableService.evTunedIn, iPlayableService.evUpdatedEventInfo, iPlayableService.evUpdatedInfo):
			self.showTimer.start(self.SOURCE_DELAY, True)

	def onStreamEvent(self, status, ref, host):
		self.streamTimer.start(self.SOURCE_DELAY, True)  # The list of the clients is not yet up to date.

	def onRecordingEvent(self, timer):
		if not timer.justplay:
			entry = self.findRecording(timer)
			if timer.state == timer.StateRunning:
				if entry is None:
					self.addRecording(timer)
					self.showEvent("start")
			elif entry:  # Other changes of the state, like a failed attempt to start, are not shown.
				self.finishRecording(entry)
				self.showEvent("end")

	def checkStreams(self):
		started, ended = self.updateStreams()
		if started:
			self.showEvent("start")
		if ended:
			self.showEvent("end")

	# Show and hide.

	def showEvent(self, event):
		self.removeFinished()
		if config.infobartunerstate.show_events.value and event in config.infobartunerstate.event_types.value:
			self.show(autoHide=not self.infoBarShown)
		elif self.visible:
			self.showTimer.start(self.SHOW_DELAY, True)

	def showManually(self):
		self.manual = True
		self.show(autoHide=True)

	def show(self, autoHide):
		if not self.visible:
			self.numbers = None  # The bouquets can be changed since the last time.
		self.visible = True
		self.hideTimer.stop()
		self.showTimer.start(self.SHOW_DELAY, True)
		self.updateTimer.start(self.UPDATE_INTERVAL, False)
		if autoHide:
			timeout = config.infobartunerstate.infobar_timeout.value or int(config.usage.infobar_timeout.value) or self.DEFAULT_TIMEOUT
			self.hideTimer.start(timeout * 1000, True)

	def hideNow(self):
		self.showTimer.stop()
		self.hideTimer.stop()
		self.updateTimer.stop()
		self.visible = False
		self.manual = False
		if self.display:
			self.display.hide()

	def refresh(self):
		entries = self.collect()
		if self.display and self.display.isOutdated():  # openATV changed the skin without a restart.
			self.closeDisplay()
		if entries or self.manual:
			if self.display is None:
				from .display import TunerDisplay  # The windows are only needed when there is something to show.
				self.display = TunerDisplay(self.session)
			if entries:
				self.display.show(entries)
			else:
				self.display.showMessage(_("Nothing running"))
		elif self.display:
			self.display.hide()

	# Entries.

	def collect(self):
		for entry in self.entries:
			if entry.kind == RECORD:
				if entry.timer.state == entry.timer.StateRunning:
					self.updateRecording(entry)
				else:
					self.finishRecording(entry)
		if config.infobartunerstate.show_streams.value:
			self.updateStreams()
		self.removeFinished()
		entries = self.entries + self.pendingEntries()
		if config.infobartunerstate.show_live.value:
			entries.extend(self.liveEntries())
		if config.infobartunerstate.show_pip.value:
			entries.extend(self.pipEntries())
		return sorted(entries, key=TunerEntry.sortKey, reverse=config.infobartunerstate.list_goesup.value)

	def removeFinished(self):
		timeout = config.infobartunerstate.timeout_finished_records.value
		finished = sorted([x for x in self.entries if x.kind == FINISHED], key=lambda x: x.finishedAt, reverse=True)
		keep = finished[:config.infobartunerstate.number_finished_records.value]
		if timeout:
			keep = [x for x in keep if x.finishedAt + timeout > time()]
		self.entries = [x for x in self.entries if x.kind != FINISHED or x in keep]

	def findRecording(self, timer):
		return next((x for x in self.entries if x.timer is timer), None)

	def addRunning(self):
		for timer in self.session.nav.RecordTimer.timer_list:
			if timer.state == timer.StateRunning and not timer.justplay and not self.findRecording(timer):
				self.addRecording(timer)

	def addRecording(self, timer):
		entry = self.timerEntry(RECORD, timer, timer.begin, timer.end)
		entry.timer = timer
		self.entries.append(entry)
		self.updateRecording(entry)

	def timerEntry(self, kind, timer, begin, end):
		entry = TunerEntry(kind, str(timer.service_ref), self.cleanText(timer.name), begin, end)
		self.updateService(entry)
		entry.destination = dirname(getattr(timer, "Filename", None) or "") or timer.dirname or ""
		if not entry.destination and self.usedFields & {"TimerDestination", "DestinationStreamClient"}:
			entry.destination = preferredTimerPath() or ""
		return entry

	def updateRecording(self, entry):
		timer = entry.timer
		entry.name = self.cleanText(timer.name)
		entry.begin = timer.begin
		entry.end, entry.endless = self.recordingEnd(timer)
		if not entry.tuner:
			entry.tuner, entry.tunerType = self.getTuner(timer.record_service)
		if timer.record_service and getattr(timer, "Filename", None):
			entry.filename = f"{timer.Filename}{timer.record_service.getFilenameExtension()}"
		self.updateSizes(entry)

	def finishRecording(self, entry):
		self.updateSizes(entry)  # The hard disk is still awake now, later it is not asked again.
		entry.finish()

	def recordingEnd(self, timer):
		end = timer.end
		endless = bool(timer.autoincrease)
		if endless and getattr(timer, "vpsplugin_enabled", False):  # VPS moves the end on in small steps.
			ref = timer.service_ref.ref
			event = timer.eit and self.epgCache.lookupEventId(ref, timer.eit) or self.epgCache.lookupEventTime(ref, timer.begin + 300)
			if event:
				margin = getattr(timer, "marginAfter", config.recording.margin_after.value * 60)
				end = max(end, event.getBeginTime() + event.getDuration() + margin)
				endless = False
		return end, endless

	def pendingEntries(self):
		entries = []
		count = config.infobartunerstate.number_pending_records.value
		if count:
			now = time()
			hours = config.infobartunerstate.pending_hours.value
			pending = []
			for timer in self.session.nav.RecordTimer.timer_list:
				running = timer.state == timer.StateRunning
				if timer.justplay or not timer.begin or timer.getNextActivation() < now or (running and not timer.repeated):
					continue
				begin, end = self.nextRepeat(timer) if running else (timer.begin, timer.end)
				if not hours or begin <= now + hours * 3600:
					pending.append((begin, end, timer))
			pending.sort(key=lambda x: x[0])
			entries = [self.timerEntry(TIMER, timer, begin, end) for begin, end, timer in pending[:count]]
		return entries

	def nextRepeat(self, timer):  # The timer itself is only moved on when its recording ends.
		def shift(timestamp, days):  # Keeps the time of day when the summer time begins or ends.
			following = datetime.fromtimestamp(timestamp) + timedelta(days=days)
			return int(mktime((*following.timetuple()[:8], -1)))

		earliest = max(time(), timer.repeatedbegindate or 0)
		days = 1
		while days < 8 and not (timer.repeated & (1 << localtime(shift(timer.begin, days)).tm_wday) and shift(timer.begin, days) > earliest):
			days += 1
		return shift(timer.begin, days), shift(timer.end, days)

	def updateStreams(self):
		clients = [(self.cleanHost(x[0]), x[1]) for x in self.streamServer.getConnectedClients() or []]
		connected = Counter([x for x in clients if x[0] not in self.LOCAL_HOSTS])
		ended = False
		for entry in [x for x in self.entries if x.kind == STREAM]:
			key = (entry.ip, entry.ref)
			if connected[key] > 0:
				connected[key] -= 1
				self.updateEvent(entry)
			else:
				entry.finish()
				ended = True
		started = False
		for ip, ref in connected.elements():
			entry = TunerEntry(STREAM, ref, begin=int(time()))
			entry.ip = ip
			self.updateService(entry)
			self.updateEvent(entry)
			self.entries.append(entry)
			self.findClientName(ip)
			started = True
		for entry in self.entries:
			entry.client = self.clientNames.get(entry.ip) or entry.ip
		return started, ended

	def cleanHost(self, host):
		return host.removeprefix("::ffff:")

	def findClientName(self, ip):
		def found(result):
			self.clientNames[ip] = result[0].split(".")[0]
			if self.visible:
				self.showTimer.start(self.SHOW_DELAY, True)

		if ip not in self.clientNames:
			self.clientNames[ip] = ""
			deferToThread(gethostbyaddr, ip).addCallbacks(found, lambda failure: None)  # A slow name server must not block the receiver.

	def liveEntries(self):
		nav = self.session.nav
		return self.playingEntry(LIVE, nav.getCurrentlyPlayingServiceReference(), nav.getCurrentService())

	def pipEntries(self):
		pip = getattr(self.session, "pip", None) if getattr(self.session, "pipshown", False) else None
		return self.playingEntry(PIP, pip.getCurrentService(), getattr(pip, "pipservice", None)) if pip else []

	def playingEntry(self, kind, ref, service):
		entries = []
		if ref and ref.valid() and not ref.getPath().startswith("/"):  # Not for the playback of a file.
			entry = TunerEntry(kind, ref.toString())
			self.updateService(entry)
			event = self.epgCache.lookupEventTime(ref, -1, 0)
			if event:
				entry.name = self.cleanText(event.getEventName())
				entry.begin = event.getBeginTime()
				entry.end = entry.begin + event.getDuration()
			entry.tuner, entry.tunerType = self.getTuner(service)
			entries.append(entry)
		return entries

	# Details of an entry.

	def cleanText(self, text):  # Service names contain control characters for the short name.
		return (text or "").replace("\n", " ").translate(self.CONTROL_CHARACTERS)

	def updateService(self, entry):
		serviceReference = ServiceReference(entry.ref)
		entry.channel = self.cleanText(serviceReference.getServiceName())
		if "Number" in self.usedFields:
			entry.number = self.getNumber(entry.ref)

	def updateEvent(self, entry):
		event = self.epgCache.lookupEventTime(eServiceReference(entry.ref), -1, 0)
		entry.name = self.cleanText(event.getEventName()) if event else ""

	def getTuner(self, service):
		tuner = ""
		tunerType = ""
		frontendInfo = service and service.frontendInfo()
		data = frontendInfo and frontendInfo.getAll(False)
		if data:
			slot = data.get("tuner_number")
			if slot is not None and slot > -1:
				tunerType = data.get("tuner_type") or ""
				if hasattr(nimmanager, "getNimSlotInputName") and slot < len(nimmanager.nim_slots):
					tuner = nimmanager.getNimSlotInputName(slot)
				else:
					tuner = chr(slot + ord("A"))
		return tuner, tunerType

	def numberKey(self, reference):  # Without the flags and the name, they differ between a timer and the bouquet.
		fields = reference.split(":", 11)[:11]
		return ":".join(fields[:1] + fields[2:])

	def readNumbers(self):
		numbers = {}
		serviceList = getattr(InfoBar.instance, "servicelist", None)
		if serviceList:
			current = serviceList.getRoot()
			serviceHandler = eServiceCenter.getInstance()
			number = 0
			for bouquet in [x[1] for x in serviceList.getBouquetList() or []]:
				services = serviceHandler.list(bouquet)
				if config.usage.alternative_number_mode.value:
					number = 0  # Every bouquet starts with 1.
				while services:
					service = services.getNext()
					if not service.valid():
						break
					if not service.flags & (eServiceReference.isMarker | eServiceReference.isDirectory) or service.flags & eServiceReference.isNumberedMarker:
						number += 1
						key = self.numberKey(service.toString())
						if bouquet == current:  # The number in the current bouquet comes first.
							numbers[key] = number
						else:
							numbers.setdefault(key, number)
		return numbers

	def getNumber(self, reference):
		if self.numbers is None:
			self.numbers = self.readNumbers()
		return self.numbers.get(self.numberKey(reference))

	def isNetworkPath(self, path):
		"""Follows the links one by one, because even looking at a file on a lost network drive can block for minutes."""
		mounts = self.readMounts()
		path = normpath(path)
		for attempt in range(10):  # Links can point to each other.
			position = path.find("/", 1)
			while position > 0 and not (self.isNetworkMount(mounts, path[:position]) or islink(path[:position])):
				position = path.find("/", position + 1)
			if position < 0 or self.isNetworkMount(mounts, path[:position]):
				break
			path = normpath(join(dirname(path[:position]), readlink(path[:position]), path[position + 1:]))
		return self.isNetworkMount(mounts, path)

	def readMounts(self):
		mounts = {}
		try:
			with open("/proc/mounts", encoding="utf-8", errors="surrogateescape") as lines:
				for line in lines:
					fields = line.split()
					mounts[fields[1].replace("\\040", " ").rstrip("/")] = fields[2]  # The last mount of a directory counts.
		except OSError:
			pass  # Then it is treated like a local disk.
		return mounts

	def isNetworkMount(self, mounts, path):
		while path and path not in mounts:
			path = path.rpartition("/")[0]
		return mounts.get(path) in self.NETWORK_FILESYSTEMS

	def updateSizes(self, entry):  # Only for running recordings: never wake a hard disk or wait for a network drive.
		if entry.filename and self.usedFields & {"FileSize", "FreeSpace"} and not self.isNetworkPath(entry.filename):
			try:
				entry.fileSize = getsize(entry.filename) / 1024 ** 2
				status = statvfs(entry.filename)
				entry.freeSpace = status.f_bavail * status.f_frsize / 1024 ** 3
			except OSError:
				pass  # The file is not created yet or already moved.
