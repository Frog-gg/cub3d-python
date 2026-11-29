"""Тесты на модель игрока."""

import math

import pytest

from cub3d.player import initial_dir_plane, move_forward, move_right, rotate_vectors


def test_initial_dir_north():
    dir_vec, plane_vec = initial_dir_plane("N")
    assert dir_vec == (0.0, -1.0)
    assert plane_vec[1] == pytest.approx(0.0)
    assert plane_vec[0] > 0


def test_initial_dir_south():
    dir_vec, plane_vec = initial_dir_plane("S")
    assert dir_vec == (0.0, 1.0)
    assert plane_vec[1] == pytest.approx(0.0)
    assert plane_vec[0] < 0


def test_initial_dir_east():
    dir_vec, plane_vec = initial_dir_plane("E")
    assert dir_vec == (1.0, 0.0)
    assert plane_vec[0] == pytest.approx(0.0)
    assert plane_vec[1] > 0


def test_initial_dir_west():
    dir_vec, plane_vec = initial_dir_plane("W")
    assert dir_vec == (-1.0, 0.0)
    assert plane_vec[0] == pytest.approx(0.0)
    assert plane_vec[1] < 0


def test_dir_plane_perpendicular():
    for direction in ("N", "S", "E", "W"):
        dir_vec, plane_vec = initial_dir_plane(direction)
        dot = dir_vec[0] * plane_vec[0] + dir_vec[1] * plane_vec[1]
        assert dot == pytest.approx(0.0, abs=1e-12)


def test_rotate_90_right():
    new_dir_x, new_dir_y, _, _ = rotate_vectors(0.0, -1.0, 0.65, 0.0, math.radians(90))
    assert new_dir_x == pytest.approx(1.0, abs=1e-10)
    assert new_dir_y == pytest.approx(0.0, abs=1e-10)


def test_rotate_360_identity():
    angle = math.radians(360)
    dx, dy, px, py = rotate_vectors(0.0, -1.0, 0.65, 0.0, angle)
    assert dx == pytest.approx(0.0, abs=1e-10)
    assert dy == pytest.approx(-1.0, abs=1e-10)
    assert px == pytest.approx(0.65, abs=1e-10)
    assert py == pytest.approx(0.0, abs=1e-10)


def test_move_forward():
    new_x, new_y = move_forward(5.0, 5.0, 0.0, -1.0, 1.0)
    assert new_x == pytest.approx(5.0)
    assert new_y == pytest.approx(4.0)


def test_move_sideways():
    new_x, new_y = move_right(5.0, 5.0, 0.0, -1.0, 1.0)
    assert new_x == pytest.approx(6.0)
    assert new_y == pytest.approx(5.0)


def test_unknown_direction_raises():
    with pytest.raises(ValueError):
        initial_dir_plane("X")
