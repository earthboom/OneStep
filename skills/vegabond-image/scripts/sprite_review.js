// Exposure time, not frame count, determines the displayed drawing.
function spriteFrameAt(frames, time, loop) {
  const total = frames.reduce((sum, f) => sum + f.ms, 0);
  let t = Math.max(0, time);
  if (loop) t %= total;
  else if (t >= total) return frames.length - 1;
  for (let i = 0; i < frames.length; i++) {
    if (t < frames[i].ms) return i;
    t -= frames[i].ms;
  }
  return frames.length - 1;
}
