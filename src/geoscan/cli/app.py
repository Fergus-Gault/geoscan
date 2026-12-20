from geoscan.core.interfaces.imagery_provider import Provider
from geoscan.providers import MapillaryProvider
from geoscan.core.config import Settings
from geoscan.core.interfaces.http_client import HTTPClient
from geoscan.core.logging import setup_logging
from geoscan.collection.collect import Collector
from geoscan.core.rate_limiter import RateLimiter
from geoscan.database.sqlalchemy import SQLAlchemyProvider

from pathlib import Path
from typing import Annotated

import typer

from rich.console import Console

app = typer.Typer(
    name='geoscan',
    help='Collect and analyse geospatial street-level imagery',
    no_args_is_help=True
)

console = Console()


PROVIDER_BASE_URLS = {
    'mapillary': 'https://graph.mapillary.com',
}
PROVIDERS = {'mapillary': MapillaryProvider}


def _build_collector(settings: Settings, provider_name: str) -> Collector:
    http_client = HTTPClient(
        settings=settings,
        base_url=PROVIDER_BASE_URLS[provider_name],
    )
    provider = PROVIDERS[provider_name](
        settings=settings,
        http_client=http_client,
        rate_limiter=RateLimiter(settings=settings),
    )
    database = SQLAlchemyProvider(url=settings.database_url)
    return Collector(settings=settings, provider=provider, database=database)


def validate_provider(value: str) -> str:
    normalized = value.strip().casefold()
    for provider in PROVIDERS.keys():
        if provider.casefold() == normalized:
            return provider
    raise typer.BadParameter(f'Choose from {", ".join(PROVIDERS.keys())}.')


def complete_provider(incomplete: str) -> list[str]:
    prefix = incomplete.casefold()
    return [provider for provider in PROVIDERS.keys() if provider.casefold().startswith(prefix)]


@app.callback()
def main() -> None:
    '''Keep collect as a subcommand when it is the only command.'''


@app.command()
def collect(
    city: Annotated[str, typer.Argument(help='City to collect imagery from')],
    output: Annotated[Path, typer.Option(
        '--output', '-o', help='Output directory')] = Path('data/raw'),
    provider: Annotated[
        str,
        typer.Option(
            '--provider', '-p',
            callback=validate_provider,
            autocompletion=complete_provider,
            metavar=f'[{"|".join(PROVIDERS.keys())}]',
            help='Imagery provider',
        ),
    ] = 'mapillary',
    limit: Annotated[
        int, typer.Option('--limit', '-l', min=1,
                          help='Maximum number of images per point')
    ] = 10,

    env_file: Annotated[
        Path, typer.Option(
            '--env', '-e', help='Optional environmental variables file')
    ] = Path('.env')
):
    '''Collect street-level imagery from a city'''
    console.print(f'Collecting imagery from [bold]{city}[/bold]')
    console.print(f'Provider: {provider}')
    console.print(f'Limit: {limit}')
    console.print(f'Output: {output}')
    console.print(f'Env file: {env_file}')

    settings = Settings(_env_file=env_file)
    setup_logging(level=settings.log_level.strip().upper())
    collector = _build_collector(settings, provider)
    collector.collect(city)


if __name__ == '__main__':
    app()
