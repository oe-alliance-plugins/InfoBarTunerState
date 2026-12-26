# InfoBar Tuner State for Enigma2, (c) 2011 betonme and contributors
# License: GPLv2 or later, see the file LICENSE

from math import ceil
from time import time

# The order of the kinds is also the order of the rows.
LIVE, PIP, TIMER, RECORD, STREAM, FINISHED, MESSAGE = range(7)


class TunerEntry:
	"""One row of the display, only data and no window."""

	def __init__(self, kind, ref="", name="", begin=0, end=0):
		self.kind = kind
		self.finishedKind = None  # The kind before the entry was finished.
		self.timer = None  # Only while the recording is running.
		self.ref = ref
		self.name = name
		self.number = None
		self.channel = ""
		self.tuner = ""
		self.tunerType = ""
		self.begin = begin
		self.end = end  # 0 = unknown, for example a stream.
		self.endless = False
		self.filename = ""
		self.destination = ""
		self.fileSize = None  # MB
		self.freeSpace = None  # GB
		self.ip = ""
		self.client = ""
		self.finishedAt = 0

	def finish(self):
		self.finishedKind = self.kind
		self.kind = FINISHED
		self.timer = None
		self.tuner = ""
		self.tunerType = ""
		self.endless = False
		self.end = self.finishedAt = int(time())

	def sortKey(self):
		return self.kind, self.endless, self.begin or 0

	def minutes(self, seconds):
		return ceil(max(seconds, 0) / 60)

	def isActive(self):
		return self.kind != FINISHED and 0 < self.begin <= time()

	def hasEnd(self):
		return not self.endless and self.end > self.begin > 0

	def duration(self):
		return self.minutes(self.end - self.begin) if self.hasEnd() else None

	def timeLeft(self):
		return self.minutes(self.end - time()) if self.hasEnd() and self.isActive() else None

	def timeElapsed(self):
		return self.minutes(time() - self.begin) if self.isActive() else None

	def progress(self):
		return min(int((time() - self.begin) * 100 / (self.end - self.begin)), 100) if self.hasEnd() and self.isActive() else None
