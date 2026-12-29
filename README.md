# Sydney Rail Map

A self-hosted map of the Sydney rail network, plus the NSW TrainLink country lines beyond the intercity terminals. Suburban, intercity, metro, and light rail lines use the Transport for NSW colours. The country lines are one indigo. Live trains appear when you add your own API key.

The coloured lines work with no key. The key is only used by your copy of this server to ask Transport for NSW for positions. It is not stored in this repository.

Route shapes and colours are © Transport for NSW, CC BY 4.0. Map tiles are © OpenStreetMap contributors, via OpenFreeMap. This project is not endorsed by Transport for NSW.

## Use your own key

1. Create a free application at https://opendata.transport.nsw.gov.au/
2. Copy the API key.
3. Put it in the config folder on the server, in a file named `.env`. The map page has no key field.

On the host that file is `/docker/rail-config/.env`:

```text
TFNSW_API_KEY=your-token-here
```

Create the folder first if it is not there. The key is not written into the image and it is not in this repository.

Pulling a new image replaces the program only. It does not replace `/docker/rail-config`. Leave the key out of the Portainer stack environment. Portainer clears stack environment variables when the stack is updated, and that was wiping the key. An empty stack variable does not erase the file.

If the stack environment still has a key the first time this version starts, the server copies it into `/docker/rail-config/.env` and keeps that copy. Later updates can clear the stack variable and the file stays.

## Run with Docker

```bash
docker compose up -d
```

Open http://127.0.0.1:8787

`compose.yaml` is:

```yaml
services:
  rail-map:
    image: ghcr.io/kavie87/rail-map:latest
    container_name: Rail-Map
    ports:
      - "8787:8787"
    environment:
      CONFIG_PATH: /app/config/config.json
    volumes:
      - /docker/rail-config:/app/config
    restart: unless-stopped
```

The first start downloads the timetables and builds a local index. That takes about a minute.

The map page cannot show, add, or remove the key. Visitors only see the trains.

In Portainer, add a stack with the web editor and paste that compose file. Put the key in `/docker/rail-config/.env`, not in the stack environment. If the image is private to the registry, use **Build** from this repository instead of pulling it.

## Run without Docker

```bash
python -m pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:8787

## Map geometry and train positions

Coloured service routes describe the network's scheduled routes; they are not individual track centre lines. Grey railway infrastructure comes from the existing OpenFreeMap/OpenStreetMap railway layers, including mapped sidings and yards where available. Train markers and the reported position in the details use the feed coordinates without moving the train to its nearest passenger route. Tile coverage, generalisation and GPS accuracy can limit individual-track identification.

Rossmore / Leppington also uses a separate, locally bundled railway infrastructure layer, visible from zoom 8 to 17 regardless of whether the basemap includes siding geometry. It is not a T2/T5 extension and does not alter any train position. At close zoom the native basemap takes over. The additional layer currently covers the Rossmore approach and yard, not every Sydney stabling location. Other mapped rail features are also styled earlier in the three basemaps when the underlying tiles supply them.

The Rossmore layer is a GeoJSON extract from the [NSW Transport Theme – Railway (GDA2020) service](https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Transport_Theme_multiCRS/FeatureServer/7). © State of New South Wales (DCS Spatial Services), extracted 29 December 2026. It preserves the returned 56 features, IDs, fields and coordinates. Source query and attribution are recorded in [the infrastructure source notes](public/infrastructure/SOURCES.md).

## Help wanted

I built this for myself and I would like people to collaborate on it. The line colours, the way shared tracks are drawn, and the split between heritage trains and other workings are all still rough. If you know the Sydney network, or you just want to make the map better, please open an issue or a pull request. Tell me what looks wrong and, if you can, what it should do instead.

## Contributors

Thank you to everyone who helps improve Sydney Rail Map.

- [LeeS773-prog](https://github.com/LeeS773-prog) — heritage and freight train classification, stale train handling, map line labels and spacing, and frontend regression tests (PRs [#4](https://github.com/kavie87/Sydney-Train-Live-Map/pull/4), [#5](https://github.com/kavie87/Sydney-Train-Live-Map/pull/5), [#6](https://github.com/kavie87/Sydney-Train-Live-Map/pull/6), and [#7](https://github.com/kavie87/Sydney-Train-Live-Map/pull/7)).
