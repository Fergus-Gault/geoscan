# GeoScan

GeoScan is a Python project for collecting and analysing street-view imagery. Given a city, it looks up the city's bounds, searches Mapillary for images in that area, and saves image locations, capture times, and URLs to a local SQLite database. Imagery analysis is planned.

## Quick start

Copy `.example.env` to `.env`, uncomment `GEOSCAN_MAPILLARY_TOKEN`, and set it to your Mapillary access token. Create a `data` directory in the project root for the database, then run the collection command with `uv`.

```sh
uv run geoscan collect "London, UK"
```
