"""Тесты на рейкастинг."""

import pytest

from cub3d.parser import parse_scene
from cub3d.raycast import cast_ray


@pytest.fixture
def simple_scene():
    """Загрузить простую сцену для тестов."""
    return parse_scene("maps/simple.cub")


def test_ray_north(simple_scene):
    """Луч на север из центра комнаты должен найти стену."""
    hit = cast_ray(
        pos_x=4.5,
        pos_y=3.5,
        dir_x=0.0,
        dir_y=-1.0,
        plane_x=0.65,
        plane_y=0.0,
        camera_x=0.0,
        scene=simple_scene,
    )
    assert hit.distance == pytest.approx(2.5, abs=0.01)
    assert hit.side == 1
    assert hit.texture_name == "NO"


def test_ray_south(simple_scene):
    """Луч на юг."""
    hit = cast_ray(
        pos_x=4.5,
        pos_y=3.5,
        dir_x=0.0,
        dir_y=1.0,
        plane_x=-0.65,
        plane_y=0.0,
        camera_x=0.0,
        scene=simple_scene,
    )
    assert hit.distance == pytest.approx(3.5, abs=0.01)
    assert hit.side == 1
    assert hit.texture_name == "SO"


def test_ray_east(simple_scene):
    """Луч на восток упирается во внутреннюю стену на x=7."""
    hit = cast_ray(
        pos_x=4.5,
        pos_y=3.5,
        dir_x=1.0,
        dir_y=0.0,
        plane_x=0.0,
        plane_y=0.65,
        camera_x=0.0,
        scene=simple_scene,
    )
    assert hit.distance == pytest.approx(2.5, abs=0.01)
    assert hit.side == 0
    assert hit.texture_name == "EA"


def test_ray_west(simple_scene):
    """Луч на запад упирается в стену на x=1."""
    hit = cast_ray(
        pos_x=4.5,
        pos_y=3.5,
        dir_x=-1.0,
        dir_y=0.0,
        plane_x=0.0,
        plane_y=-0.65,
        camera_x=0.0,
        scene=simple_scene,
    )
    assert hit.distance == pytest.approx(3.5, abs=0.01)
    assert hit.side == 0
    assert hit.texture_name == "WE"

    """Тесты на парсер .cub файлов."""


import pytest

from cub3d.errors import SceneFormatError


def test_parse_simple_cub():
    """Разбор maps/simple.cub: размер карты, стартовая клетка, цвета, текстуры."""
    scene = parse_scene("maps/simple.cub")
    assert scene.width == 10
    assert scene.height == 8
    assert scene.spawn_x == 4.5
    assert scene.spawn_y == 3.5
    assert scene.spawn_dir == "N"
    assert scene.floor_color == (60, 60, 70)
    assert scene.ceiling_color == (150, 190, 230)
    assert "NO" in scene.textures
    assert "SO" in scene.textures
    assert "WE" in scene.textures
    assert "EA" in scene.textures


def test_parse_bad_open_edge():
    """Карта не замкнута: проходимая клетка граничит с краем."""
    with pytest.raises(SceneFormatError, match="не замкнута"):
        parse_scene("maps/bad/open_edge.cub")


@pytest.mark.parametrize(
    "color_str,expected",
    [
        ("0,0,0", (0, 0, 0)),
        ("255,255,255", (255, 255, 255)),
        ("60,60,70", (60, 60, 70)),
    ],
)
def test_parse_color_valid(color_str, expected):
    """Корректные цвета."""
    from cub3d.parser import _parse_color

    assert _parse_color(color_str, 1) == expected


@pytest.mark.parametrize(
    "color_str",
    [
        "256,0,0",
        "-1,0,0",
        "0,0",
        "0,0,0,0",
        "abc,0,0",
    ],
)
def test_parse_color_invalid(color_str):
    """Некорректные цвета."""
    from cub3d.parser import _parse_color

    with pytest.raises(SceneFormatError):
        _parse_color(color_str, 1)
