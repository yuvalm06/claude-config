/** Pitch radius of a roller chain sprocket, in mm. */
export function pitchRadius(teeth, pitchMm) {
  return pitchMm / Math.sin(Math.PI / teeth);
}

/** How many times slower the rear sprocket turns than the front one. */
export function ratio(frontTeeth, rearTeeth) {
  return rearTeeth / frontTeeth;
}

/** Pull in the chain, in newtons. */
export function chainPull(torqueNm, teeth, pitchMm) {
  if (!(torqueNm >= 0) || !(teeth > 0) || !(pitchMm > 0)) throw new Error("Bad input");
  return torqueNm / (pitchRadius(teeth, pitchMm) / 1000);
}
