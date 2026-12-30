"""Are the bowling-speed sums right?"""
import numpy as np
import pytest

from india_sandbox import ball_speed as b


def test_without_air_or_bounce_it_is_distance_divided_by_time():
    assert b.flight_time(25.0, 17.7, 1e-9, 0.0, 12.0) == pytest.approx(17.7 / 25.0, rel=1e-6)


@pytest.mark.parametrize("kmh", [50, 90, 125, 150])
def test_an_ordinary_ball_gets_its_true_speed_back(kmh):
    middle = [np.mean(r) for r in (b.DRAG, b.BOUNCE_LOSS, b.BOUNCE_AT)]
    assert b.release_speed(b.flight_time(kmh / 3.6, b.DISTANCE, *middle)) == pytest.approx(kmh)


def test_more_air_or_a_heavier_bounce_makes_the_ball_later():
    usual = b.flight_time(30, 17.7, 0.45, 0.1, 13)
    assert b.flight_time(30, 17.7, 0.55, 0.1, 13) > usual and b.flight_time(30, 17.7, 0.45, 0.3, 13) > usual


def test_a_picked_picture_is_never_far_from_the_moment():
    rng = np.random.default_rng(1)
    moment = rng.random(5000)
    assert np.abs(b.film(rng, moment, 60, slip=0) - moment).max() <= 0.5 / 60 + 1e-9
    assert np.abs(b.film(rng, moment, 60, slip=1) - moment).max() <= 1.5 / 60 + 1e-9


def test_correcting_helps_and_faster_cameras_help():
    t = b.test_all(n=4000).set_index("way")["nine_in_ten_within"]
    assert t["60 pictures a second, corrected for slowing down"] < t["60 pictures a second, distance divided by time"] / 1.5
    assert t["240 pictures a second, corrected for slowing down"] < t["30 pictures a second, corrected for slowing down"]
