const DAY = 24 * 60 * 60 * 1000;

const dayKey = (time) => new Date(time).toISOString().slice(0, 10);

/** How many days in a row someone has logged, ending today. */
export function streak(timestamps, { now = Date.now() } = {}) {
  const days = new Set(timestamps.map(dayKey));
  let count = 0;
  for (let time = new Date(now).getTime(); days.has(dayKey(time)); time -= DAY) count++;
  return count;
}
