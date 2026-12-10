class Player:
    def __init__(self):
        self.playing = True
        self.fade_end = None
        self.pending_start = None

    def stop(self, now):
        self.pending_start = None
        if not self.playing:
            return
        self.playing = False
        self.fade_end = now + 10

    def request_start(self, now):
        self.pending_start = max(now, self.fade_end or now)
        return self.pending_start

    def tick(self, now):
        if self.pending_start is not None and now >= self.pending_start:
            self.playing = True
            self.fade_end = None
            self.pending_start = None
