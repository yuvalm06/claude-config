/** Pitch radius of a roller chain sprocket, in mm. */
export function pitchRadius(teeth, pitchMm) {
  return pitchMm / Math.sin(Math.PI / teeth);
}

/** How many times slower the rear sprocket turns than the front one. */
export function ratio(frontTeeth, rearTeeth) {
  return rearTeeth / frontTeeth;
}
