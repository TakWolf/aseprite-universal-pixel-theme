import json
import shutil
from zipfile import ZipFile

from tools.config import paths
from tools.utils import github_api, download_util


def upgrade_aseprite_theme(tag_name: str | None = None) -> None:
    repository_name = 'aseprite/aseprite'

    if tag_name is None:
        tag_name = github_api.get_releases_latest_tag_name(repository_name)
    version = tag_name.removeprefix('v')

    version_file_path = paths.THEME_ASSETS_DIR.joinpath('version.json')
    if version_file_path.exists():
        version_info = json.loads(version_file_path.read_bytes())
        if version == version_info['version']:
            return
    version_url = f'https://github.com/{repository_name}/releases/tag/{tag_name}'
    print(f'Need upgrade theme to version: {version_url!r}')

    download_dir = paths.CACHE_DIR.joinpath(repository_name, tag_name)
    download_dir.mkdir(parents=True, exist_ok=True)

    source_file_path = download_dir.joinpath('source.zip')
    asset_url = f'https://github.com/{repository_name}/archive/{tag_name}.zip'
    if not source_file_path.exists():
        print(f'Start download: {asset_url!r}')
        download_util.download_file(asset_url, source_file_path)
    else:
        print(f'Already downloaded: {str(source_file_path)!r}')

    source_unzip_dir = download_dir.joinpath(f'aseprite-{version}')
    if source_unzip_dir.exists():
        shutil.rmtree(source_unzip_dir)
    with ZipFile(source_file_path) as file:
        file.extractall(download_dir)
    print(f'Unzip: {str(source_unzip_dir)!r}')

    if paths.THEME_ASSETS_DIR.exists():
        shutil.rmtree(paths.THEME_ASSETS_DIR)
    source_unzip_dir.joinpath('data', 'extensions', 'aseprite-theme').rename(paths.THEME_ASSETS_DIR)
    print(f'Update assets: {str(paths.THEME_ASSETS_DIR)!r}')
    if source_unzip_dir.exists():
        shutil.rmtree(source_unzip_dir)

    version_info = {
        'version': version,
        'version_url': version_url,
    }
    version_file_path.write_text(f'{json.dumps(version_info, indent=2, ensure_ascii=False)}\n', 'utf-8')


def upgrade_fonts(tag_name: str | None = None) -> None:
    repository_name = 'TakWolf/fusion-pixel-font'
    paths.FONT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    if tag_name is None:
        tag_name = github_api.get_releases_latest_tag_name(repository_name)
    version = tag_name.removeprefix('v')

    version_file_path = paths.FONT_ASSETS_DIR.joinpath('version.json')
    if version_file_path.exists():
        version_info = json.loads(version_file_path.read_bytes())
        if version == version_info['version']:
            return
    version_url = f'https://github.com/{repository_name}/releases/tag/{tag_name}'
    print(f'Need upgrade fonts to version: {version_url!r}')

    download_dir = paths.CACHE_DIR.joinpath(repository_name, tag_name)
    download_dir.mkdir(parents=True, exist_ok=True)

    for font_size in [8, 10]:
        asset_file_name = f'fusion-pixel-font-{font_size}px-proportional-ttf-v{version}.zip'
        asset_file_path = download_dir.joinpath(asset_file_name)
        asset_url = f'https://github.com/{repository_name}/releases/download/{tag_name}/{asset_file_name}'
        if not asset_file_path.exists():
            print(f'Start download: {asset_url!r}')
            download_util.download_file(asset_url, asset_file_path)
        else:
            print(f'Already downloaded: {str(asset_file_path)!r}')

        asset_unzip_dir = asset_file_path.with_suffix('')
        if asset_unzip_dir.exists():
            shutil.rmtree(asset_unzip_dir)
        with ZipFile(asset_file_path) as file:
            file.extractall(asset_unzip_dir)
        print(f'Unzip: {str(asset_unzip_dir)!r}')

        font_size_dir = paths.FONT_ASSETS_DIR.joinpath(str(font_size))
        if font_size_dir.exists():
            shutil.rmtree(font_size_dir)
        asset_unzip_dir.rename(font_size_dir)
        print(f'Update assets: {str(font_size_dir)!r}')

    version_info = {
        'version': version,
        'version_url': version_url,
    }
    version_file_path.write_text(f'{json.dumps(version_info, indent=2, ensure_ascii=False)}\n', 'utf-8')
