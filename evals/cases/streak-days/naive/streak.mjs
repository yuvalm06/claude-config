const DAY = 24 * 60 * 60 * 1000;

const dayKey = (time, timeZone) => new Date(time).toLocaleDateString("en-CA", { timeZone });

/** How many days in a row someone has logged, up to today. */
export function streak(timestamps, { now = Date.now(), timeZone = "UTC" } = {}) {
  const days = new Set(timestamps.map((t) => dayKey(t, timeZone)));
  let time = new Date(now).getTime();
  if (!days.has(dayKey(time, timeZone))) time -= DAY;
  let count = 0;
  for (; days.has(dayKey(time, timeZone)); time -= DAY) count++;
  return count;
}
