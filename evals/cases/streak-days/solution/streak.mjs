const DAY = 24 * 60 * 60 * 1000;

/** The calendar day in that time zone, as a day number. Counting days this way ignores clock changes. */
function dayNumber(time, timeZone) {
  const parts = new Intl.DateTimeFormat("en-US", { timeZone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(new Date(time));
  const get = (type) => Number(parts.find((p) => p.type === type).value);
  return Date.UTC(get("year"), get("month") - 1, get("day")) / DAY;
}

/** How many days in a row someone has logged, up to today. Yesterday still counts until today is over. */
export function streak(timestamps, { now = Date.now(), timeZone = "UTC" } = {}) {
  const days = new Set(timestamps.map((t) => dayNumber(t, timeZone)));
  let day = dayNumber(now, timeZone);
  if (!days.has(day)) day--;
  let count = 0;
  while (days.has(day - count)) count++;
  return count;
}
