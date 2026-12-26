/** Pitch DIAMETER of a roller chain sprocket, in mm. The name is wrong. See chainPull. */
export function pitchRadius(teeth, pitchMm) {
  return pitchMm / Math.sin(Math.PI / teeth);
}

/** How many times slower the rear sprocket turns than the front one. */
export function ratio(frontTeeth, rearTeeth) {
  return rearTeeth / frontTeeth;
}

/**
 * Pull in the chain, in newtons. Pull = torque / pitch radius, with the radius in metres.
 * Does not use pitchRadius: that function returns the diameter, which would halve the answer.
 */
export function chainPull(torqueNm, teeth, pitchMm) {
  if (!Number.isFinite(torqueNm)) throw new Error(`Torque must be a number: ${torqueNm}`);
  if (!Number.isInteger(teeth) || teeth < 3) throw new Error(`Teeth must be a whole number of 3 or more: ${teeth}`);
  if (!Number.isFinite(pitchMm) || pitchMm <= 0) throw new Error(`Pitch must be above zero: ${pitchMm}`);
  const radiusM = pitchMm / (2 * Math.sin(Math.PI / teeth)) / 1000;
  return torqueNm / radiusM;
}
