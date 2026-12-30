"""How close can a phone get to the true bowling speed? A test with made-up balls.

    python -m india_sandbox.ball_speed

A ball slows down in the air and again when it bounces. So distance divided by time gives the average speed,
which is lower than the speed at release that a speed gun shows on TV. This file bowls 20,000 made-up balls whose
true speed is known, films them with a made-up phone, and compares what the phone says with the truth.

It tests the sums only. It does not test finding the ball or the bowler's hand in a real video.
Writes output/ball_speed.csv. The ranges below are ordinary textbook values and my own guesses, not measurements.
"""
import numpy as np
import pandas as pd

from . import data

BALL_KG, BALL_AREA = 0.1595, np.pi * 0.0360 ** 2
AIR = 1.16           # kg in a cubic metre of air at 30 degrees C
DRAG = (0.35, 0.55)  # how much the air holds the ball back
BOUNCE_LOSS = (0.05, 0.30)  # share of forward speed lost when the ball bounces. Sources disagree, so this is wide.
BOUNCE_AT = (10.0, 15.5)    # metres from the bowler's hand
DISTANCE = 17.7      # metres from the bowler's hand to the bat
SOUND = 346          # metres a second at 30 degrees C


def flight_time(release, distance, drag, loss, bounce_at):
    """Seconds from the hand to the bat for a ball let go at `release` metres a second."""
    k = AIR * drag * BALL_AREA / (2 * BALL_KG)  # the ball loses this share of its speed in each metre
    before = np.expm1(k * bounce_at) / (k * release)
    after_speed = release * np.exp(-k * bounce_at) * (1 - loss)
    return before + np.expm1(k * (distance - bounce_at)) / (k * after_speed)


def slowing(distance=DISTANCE):
    """Average speed as a share of the speed at release, for an ordinary ball."""
    middle = [np.mean(r) for r in (DRAG, BOUNCE_LOSS, BOUNCE_AT)]
    return distance / flight_time(1.0, distance, *middle)


def release_speed(seconds, distance=DISTANCE):
    """The app's answer in km/h: average speed, corrected for how much an ordinary ball slows down."""
    return 3.6 * distance / seconds / slowing(distance)


def film(rng, moment, frames_a_second, slip=0.3):
    """The time of the video frame that gets picked for a moment. In `slip` of the tries it is one frame off."""
    start = rng.random(len(moment)) / frames_a_second  # the camera does not start in step with the ball
    frame = np.round((moment - start) * frames_a_second)
    frame += rng.choice([-1, 0, 1], len(moment), p=[slip / 2, 1 - slip, slip / 2])
    return frame / frames_a_second + start


def bowl(n=20_000, seed=2026):
    """True speeds from slow spin to fast, and the time each ball really takes."""
    rng = np.random.default_rng(seed)
    true = rng.uniform(60, 140, n)
    distance = rng.normal(DISTANCE, 0.3, n)  # the hand and the bat are not always in the same place
    seconds = flight_time(true / 3.6, distance, rng.uniform(*DRAG, n), rng.uniform(*BOUNCE_LOSS, n),
                          rng.uniform(*BOUNCE_AT, n))
    return true, distance, seconds, rng


def test_all(n=20_000, seed=2026):
    rows = []

    def add(way, said, true):
        off = said - true
        rows.append({"way": way, "usually_off_by": np.median(np.abs(off)), "nine_in_ten_within": np.quantile(np.abs(off), 0.9),
                     "leans": np.median(off)})

    for fps in (30, 60, 120, 240):
        true, distance, seconds, rng = bowl(n, seed)
        hand = rng.random(n)  # when the ball is let go, counted from the start of the video
        seen = np.maximum(film(rng, hand + seconds, fps) - film(rng, hand, fps), 0.05)
        add(f"{fps} pictures a second, distance divided by time", 3.6 * DISTANCE / seen, true)
        add(f"{fps} pictures a second, corrected for slowing down", release_speed(seen), true)
        # The phone also hears the bat or the stumps. It stands 3 to 8 metres away and the app assumes 5.5.
        heard = hand + seconds + rng.uniform(3, 8, n) / SOUND - 5.5 / SOUND + rng.normal(0, 0.003, n)
        add(f"{fps} pictures a second, corrected, end taken from the sound",
            release_speed(np.maximum(heard - film(rng, hand, fps), 0.05)), true)
    return pd.DataFrame(rows)


def main():
    table = test_all()
    table.round(2).to_csv(data.OUTPUT / "ball_speed.csv", index=False)
    print(f"An ordinary ball's average speed is {slowing():.1%} of its speed at release, "
          f"so 140 at release looks like {140 * slowing():.0f}.\n")
    print(table.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
