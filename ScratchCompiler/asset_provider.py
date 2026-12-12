import os

from .target import Costume

SCRIPT_PATH = os.path.dirname(os.path.realpath(__file__))
ASSETS_DIRECTORY = os.path.join(SCRIPT_PATH, "assets")

DEFAULT_BACKGROUND_PATH = os.path.join(ASSETS_DIRECTORY, "empty_background.svg")
DEFAULT_SPRITE_PATH = os.path.join(ASSETS_DIRECTORY, "ducky.png")

DEFAULT_SPRITE = Costume(
    file_path=DEFAULT_SPRITE_PATH,
    data_format="png",
    name="DuckyIdle",
    px_pivot=(16, 16),
    bitmap_resolution=1
)

DEFAULT_BACKGROUND = Costume(
    file_path=DEFAULT_BACKGROUND_PATH,
    data_format="svg",
    name="EMPTY_BACKGROUND",
    px_pivot=(0, 0),
    bitmap_resolution=1
)

BUILTIN_SPRITE_COSTUMES: dict[str, Costume] = {}
BUILTIN_BACKGROUND_COSTUMES: dict[str, Costume] = {}


def get_sprite_costume(name: str | None = None) -> Costume:
    """
    Finds the sprite costume from library of assets
    :param name: sprite costume to return
    :return: sprite costume, returns default sprite costume if no input or not found
    """
    return BUILTIN_SPRITE_COSTUMES.get(str(name), DEFAULT_SPRITE)


def get_background_costume(name: str | None = None) -> Costume:
    """
    Finds the background costume from library of assets
    :param name: background costume to return
    :return: background costume, returns default background costume if no input or not found
    """
    return BUILTIN_BACKGROUND_COSTUMES.get(str(name), DEFAULT_BACKGROUND)
