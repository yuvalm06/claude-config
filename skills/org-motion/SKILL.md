---
name: org-motion
description: Checklist for how things move so it feels physical and calm. Use it when asked to design or fix the motion of one interaction.
---

# Motion checklist

Motion is felt before it is understood. Reason about what the hand and eye expect, not about what is logical in the code.

Every movement has to answer one of these. If it answers none, cut it:
- Where did this come from?
- What just changed?
- What can I do now?

## How it should feel

- **It has weight.** Small things are quick, big things take longer. Nothing starts or stops dead.
- **It belongs to the finger.** Anything dragged follows exactly, then keeps the speed it had when let go. Use springs there, not fixed timings.
- **It can be interrupted.** Grab it halfway and it responds from where it is.
- **Leaving is faster than arriving.** Nobody waits for something they dismissed.
- **One thing leads.** The rest follow slightly later, or stay still.

Starting points, then tune by eye:
- 120 to 200 ms for feedback on a tap. Never longer.
- 200 to 350 ms for panels.
- Up to 450 ms for a full screen.

These numbers win over the ones in /animate and /polish when they differ. Springs should settle, not wobble.

## How to check it

- Capture frames through the movement and look at them in order. Is there a frame that looks wrong frozen?
- Then play it at quarter speed.
- Then use it 20 times in a row. If it gets annoying, it is too long.
- On the web, move only position, scale, and opacity. Anything else can stutter.

Respect the reduced-motion setting: fade instead of move, never nothing.

## Write it down

For each movement: which question it answers, its values, and what happens when it is interrupted.
