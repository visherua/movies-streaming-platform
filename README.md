# Lampac Home

A personal, self-hosted Lampa stack based on Lampac Next Generation, TorrServer, Jackett and FlareSolverr. It runs on Docker Desktop for macOS or Windows and exposes Lampa to your trusted home network.

The project is based on a working installation. It includes sanitized indexer templates for RuTracker, RuTor, NoNaMe Club and 1337x; a local copy of the Studios catalog plugin; and Lampac's Sync and TimeCode modules. Tracker passwords, cookies, API keys and personal data are **not** included. The experimental Dolby Vision-to-HDR plugin is not included; playback uses the original stream where supported by the client.

> **Validation status:** The Compose configuration was validated by Docker Compose on macOS. The setup script and Torznab configuration script were tested with local mock data, not with a fresh live stack. The new stack, tracker authentication, TV playback, and Windows deployment still require an end-to-end test. Your existing working stack should be kept until the new one has been verified.

## Architecture

- **Lampa**: user interface on the TV or in a browser.
- **Lampac**: self-hosted backend, UI hosting and profile synchronization.
- **TorrServer**: retrieves torrent pieces and streams video over HTTP.
- **Jackett**: searches the configured trackers and exposes Torznab.
- **FlareSolverr**: used by Jackett when a tracker requires it; success is not guaranteed.
- **TMDB**: external source of movie and series metadata, images and catalog data.

Search depends on tracker availability. Playback depends on available peers. Cloudflare, tracker changes, external metadata services, software updates, network routing and VPN behavior can all affect the result.

## Project layout

| Path | Purpose |
| --- | --- |
| `compose.yaml` | Fixed container images, ports, volumes and health check |
| `init.conf` | Lampac configuration; Sync, Storage and TimeCode enabled |
| `lampainit-invc.js` | Client initialization based on the original installation |
| `setup.py` | Copies the sanitized indexer templates and local catalog plugin into `state/` without overwriting existing files |
| `connect_torznab.py` | Connects TorrServer to Jackett without displaying the API key |
| `templates/indexers/` | Sanitized templates for the four indexers |
| `plugins/studios.js` | Supplied Studios plugin, credited to Syvyj |
| `.env.example` | Example local bind address |
| `state/` | Generated runtime data, credentials and profile database; excluded from Git |

## Requirements

- Docker Desktop with Linux containers and Docker Compose. Windows requires a working WSL 2 installation and Docker Desktop WSL integration.
- Python 3 on the host for the setup scripts. On Windows, the examples use the Python launcher `py -3`.
- A powered-on host, a running Docker Desktop engine, and a trusted LAN shared with the TV.
- Internet access to pull images, download the Lampa client and metadata, reach trackers and connect to peers.
- A tracker account where required. Tracker behavior and download/upload accounting depend on the tracker and its rules; a zero-impact ratio cannot be guaranteed.

The supplied image tags and digests match the original installation. That stack ran on Apple Silicon; a fresh deployment of this package on either architecture is not yet verified. `restart: unless-stopped` starts containers after Docker starts unless they were explicitly stopped. Enable Docker Desktop's start-at-login setting if required.

## Security and GitHub

Do not expose the stack to the public internet or forward its ports on the router. Lampac is bound to the local IP set in `.env`; Jackett is bound to `127.0.0.1` only. Devices on your LAN may be able to access Lampac and the profile; `vito-home` is a profile identifier, **not a password**.

`.env`, `state/`, backups, torrents, Python cache files and backup files are excluded by `.gitignore`. Never commit passwords, cookies, API keys, `ServerConfig.json`, profile databases or backup archives. Gitignore does not remove secrets that have already been committed to Git history.

The included `studios.js` credits Syvyj. The upstream repository did not show an explicit redistribution license when reviewed. Confirm permission before publishing the plugin code in a public repository; alternatively, keep it out of the public repository and obtain it from its author separately. Source: https://github.com/Syvyj/studios_4lampa .

## 1. Prepare a separate project directory

Extract the archive into a new directory. Do not overwrite an existing installation. Open Terminal or PowerShell in the project directory.

If your existing stack uses ports `9118` or `9117` on the same host, stop it **from its own directory** before starting this stack:

```text
docker compose -f compose.yaml -f compose.override.yaml -f compose.rutracker.yaml stop
```

Stopping the existing stack interrupts playback but does not remove its data. If your existing deployment uses different Compose files, use its own stop command instead.

Find the host's LAN IPv4 address. On macOS Wi-Fi:

```bash
ipconfig getifaddr en0
```

On Windows PowerShell:

```powershell
ipconfig
```

Create `.env` in the project directory using the **actual LAN address**, not necessarily the examples below. macOS:

```bash
printf 'LAMPAC_BIND_IP=192.168.88.221\n' > .env
```

Windows PowerShell:

```powershell
'LAMPAC_BIND_IP=192.168.88.10' | Set-Content -Encoding ascii .env
```

An incorrect bind IP can prevent the container from starting. Reserve the IP through your router when practical. If it changes, update `.env`, recreate the Lampac container, and update client URLs. Allow inbound TCP `9118` from the trusted LAN in the host firewall if needed. Keep Jackett's `9117` bound to localhost.

## 2. Prepare and start the stack

Before the first start, seed the indexer templates and plugin. Existing files are never overwritten. macOS:

```bash
python3 setup.py
```

Windows PowerShell:

```powershell
py -3 setup.py
```

Start Docker Desktop and wait for its engine to become ready. Then, on either system:

```text
docker compose config --quiet
```

```text
docker compose up -d --wait --wait-timeout 180
```

```text
docker compose ps
```

Lampac should show `healthy`; Jackett and FlareSolverr should be running. Lampac's health check only checks its HTTP endpoint, not tracker availability or torrent playback.

Check TorrServer with your host IP:

```text
curl -fsS http://192.168.88.221:9118/ts/echo
```

On Windows PowerShell, use `curl.exe` instead of `curl`. A working TorrServer returns its version, such as `MatriX.152`. Open `http://YOUR_LAN_IP:9118/` on the host and TV. The first UI initialization can take time because it depends on external downloads.

## 3. Configure Jackett and trackers

On the host computer, open `http://127.0.0.1:9117/`. In the Jackett dashboard, set the FlareSolverr API URL to:

```text
http://flaresolverr:8191/
```

Save the configuration. This is the Docker service address; `localhost` inside Jackett refers to the Jackett container, not FlareSolverr.

The preparation script copies four sanitized indexer files to `state/jackett/Jackett/Indexers/`: `rutracker`, `rutor`, `noname-club` and `1337x`. The original hostnames were retained; the HTTPS scheme was reconstructed for these templates and must be verified. Check that each indexer appears in the Jackett dashboard. If Jackett rejects a template or an indexer is missing, add it through **Add indexer** and use the site's current address.

- **RuTor** and **1337x**: verify the site URL and use **Test**.
- **RuTracker**: edit the indexer, enter the required account details, and use **Test**. The tracker's protection may require FlareSolverr and may still prevent access.
- **NoNaMe Club**: edit the indexer and provide whatever authentication the installed Jackett version requests. The original configuration used a cookie; it is deliberately not included and may expire.

Use Jackett **Manual search** to verify each source. Do not share tracker passwords, cookies or Jackett's API key in screenshots, logs, messages or Git. Toloka and Kinozal are not preconfigured.

## 4. Connect TorrServer to Jackett

With Lampac and Jackett running, configure a new, empty Torznab list automatically. On macOS:

```bash
python3 connect_torznab.py
```

On Windows PowerShell:

```powershell
py -3 connect_torznab.py
```

The script reads the locally generated Jackett key from `state/jackett/Jackett/ServerConfig.json`, enables Torznab search and adds the following feed with category type `all`:

```text
http://jackett:9117/api/v2.0/indexers/all/results/torznab/api
```

The key is not printed. The script does not overwrite a non-empty Torznab list. If it reports that a feed already exists, check it manually rather than deleting it. If the API response format differs, it stops without intentionally changing settings. The applied configuration is checked by reading settings back.

For manual setup, open TorrServer settings, choose **Torznab**, enable search, and add the same Host URL, the API key from the Jackett dashboard, and `CatType: all`. The original RuTor results were classified as Other, so filtering to Movies/TV alone can exclude them. If the `/ts/` web UI reports the server unavailable, do not expose an extra port to the internet; investigate Lampac's proxy and use the version's documented API or the helper script.

In Lampa, enable torrent search and select the TorrServer/Torznab search path. Set the TorrServer URL to `http://YOUR_LAN_IP:9118/ts` where the client asks for it. Menu names can differ between Lampa versions. Search a known title and verify results from each tracker. An HTTP 200 alone does not prove search results are present.

## 5. Personal profile

Lampac's Sync and TimeCode modules are included. On each Lampa client, open **Settings → Extensions → Add plugin** and enter the same URL with your LAN IP:

```text
http://192.168.88.221:9118/sync/js/vito-home
```

Enable the plugin and restart the Lampa interface. The identifier must match on all devices; it is not an authentication secret. The original installation synchronized favorites and playback position between the TV and Mac. On a new installation, verify both: add a favorite on one device and check it on another; then watch part of the same release and test resume on the other device. Player, release and client behavior can affect timecodes.

Old client-side history is not guaranteed to merge automatically into an empty server profile. Do not clear the old TV's application data or delete the old installation before checking or backing it up. A fresh project does not contain your existing profile: restore your own `state/database` backup if you need it.

## 6. Streaming-platform catalogs

The supplied `plugins/studios.js` is credited to **Syvyj**. `setup.py` copies it into `state/lampa-client/plugins/` if that file does not already exist, and Lampac is configured to load it locally. Restart Lampa and check the catalog pages and Cyrillic text; clean-install TV behavior has not yet been verified.

The catalogs use TMDB metadata. They do not grant subscriptions or provide a direct streaming-platform connection. Catalog contents and filters depend on the metadata available from TMDB. For the original project and licensing information, see https://github.com/Syvyj/studios_4lampa .

## 7. TV and VPN

Open your Lampa client on the LG TV using `http://YOUR_LAN_IP:9118/`, add the profile plugin from section 5, and test search and playback. The host and Docker Desktop must remain running. Host sleep can make the service unavailable.

A host VPN may route Docker Desktop's outbound traffic through the VPN. Test the actual torrent and peer connections; a matching HTTP exit IP does not prove every protocol or all traffic uses the same route. VPN obfuscation does not guarantee more peers or a higher speed. Ensure LAN access remains available while the VPN is connected. Use only content you have the right to access and follow tracker rules.

## 8. Backups and migration

| Directory | Contents |
| --- | --- |
| `state/database` | Lampac databases, including profile-related data |
| `state/jackett` | Indexer configuration, API keys and tracker credentials |
| `state/torrserver` | TorrServer settings and data |
| `state/lampa-client` | Lampa client files and local plugins |
| `.env` | Host LAN bind IP |

These folders persist across container recreation, but a copy on the same disk is not protection against disk loss. For a consistent file-level backup, stop the stack first. The archive contains secrets; store a protected copy on another disk and never commit it to Git.

macOS, from the project directory:

```bash
docker compose stop && mkdir -p backups && tar -czf "backups/lampac-$(date +%Y%m%d-%H%M%S).tar.gz" state .env && docker compose up -d --wait --wait-timeout 180
```

If archiving fails, start the stack again with `docker compose up -d` and investigate the failure. Check that the archive exists and is readable before relying on it.

Windows PowerShell:

```powershell
docker compose stop; New-Item -ItemType Directory -Force backups | Out-Null; Compress-Archive -Path state,.env -DestinationPath ("backups/lampac-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.zip'); docker compose up -d --wait --wait-timeout 180
```

Check PowerShell errors and verify the archive before removing any original data. If any step fails, restart the stack with `docker compose up -d` and investigate.

To migrate: stop the source stack, create and verify a protected backup, extract this project on the destination, stop any destination stack, restore `state/`, set the destination LAN IP in `.env`, and start. Update client URLs and test search, favorites and resume. Keep the original files and backup until the destination is fully verified. Cross-architecture migration of this package has not been tested end to end.

## 9. Operations and troubleshooting

- `docker compose ps` — container status.
- `docker compose logs --tail 100 lampac` — recent Lampac logs.
- `docker compose stop` — stop without deleting persistent data.
- `docker compose up -d` — start containers.
- `docker compose down` — remove project containers and network; bind-mounted `state/` remains on disk.

Logs and settings may contain secrets; review them before sharing. A pinned digest will not upgrade merely by running `docker compose pull`: update versions deliberately, back up first and test the new version. If a tracker fails, check its Jackett **Test**, site accessibility, credentials and FlareSolverr configuration. If search works but playback stalls, investigate peers, speed, buffering, VPN and media compatibility separately.

## Sources

- Lampac Next Generation: https://github.com/lampac-nextgen/lampac
- TorrServer: https://github.com/YouROK/TorrServer
- Jackett: https://github.com/Jackett/Jackett
- FlareSolverr: https://github.com/FlareSolverr/FlareSolverr
- Studios by Syvyj: https://github.com/Syvyj/studios_4lampa
