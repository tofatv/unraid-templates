# tofa on Unraid

[tofa](https://tofa.tv) is a media server for your movies and shows. One
container runs everything: the server, its own database, automatic backups, and
its own video engine for hardware transcoding. Point it at your media, claim the
server with your tofa account, and watch on any tofa app (the list is on
[tofa.tv](https://tofa.tv)).

tofa is in beta. You need a tofa account to claim a server; you can sign up at
[tofa.tv](https://tofa.tv).

## Install

Install **tofa** from the Apps tab. Two settings are worth understanding before
you click Apply, and both are filled in for you by default:

- **Config (`/data`) defaults to `/mnt/user/appdata/tofa`.** This uses
  Unraid's `appdata` share regardless of your pool name. Check that the array
  is running and the share is available before starting tofa. Keep the share
  on a fast pool. For better database performance, enable exclusive access
  for the share if it qualifies, or use the actual pool path shown on the
  Main tab. A path under a nonexistent pool can put your data in RAM.
  Existing installations keep their saved Config path.
- **Media (`/media`) defaults to `/mnt/user/media`.** Point this at wherever
  your library lives. Set the mode to Read Only if tofa should never delete
  files from disk.

`PUID` and `PGID` default to `99` and `100`, Unraid's `nobody` user and `users`
group, which own appdata and shares out of the box. tofa fixes ownership of its
own data folder on every start. It never changes ownership of your media.

The container uses host networking. That is what lets devices on your network
connect to tofa directly, and lets tofa ask your router for a port for remote
access. tofa listens on port 33333, which avoids the default ports of other
media servers, so it can run alongside them.

## Claim your server

Open a browser on any device on your network:

```
http://YOUR-UNRAID-IP:33333
```

Sign in with your tofa account and claim the server. The first start takes a
minute or two while tofa sets up its database. Your server picks up its secure
certificate on its own moments after the claim, so there is no need to restart
the container.

Then add a library in the web interface and point it at your media inside the
container: `/media`, or a subfolder like `/media/Movies`. tofa scans, matches,
and fills in artwork on its own.

## Hardware transcoding

- **Intel or AMD, including iGPUs**: in the container settings, turn on Advanced
  View, click **Add another Path, Port, Variable, Label or Device**, choose
  **Device**, and enter `/dev/dri` as the value. Then use Settings, then
  Transcoding, then Test hardware in the tofa web interface.
- **NVIDIA**: install the *Nvidia Driver* plugin from Community Applications,
  set Extra Parameters to `--init --shm-size=512m --ulimit nofile=65536:65536 --stop-timeout=30 --runtime=nvidia`, and add two variables:
  `NVIDIA_VISIBLE_DEVICES` = `all` and `NVIDIA_DRIVER_CAPABILITIES` =
  `compute,video,utility`.

## Updates

tofa shows an update banner in the web interface when a new build is out. To
apply it, use **force update** on the container in the Docker tab (turn on
Advanced View to see it). Your data and settings live in your appdata path and
survive updates.

## If something is off

- **Apply fails with `docker: bad format for path`.** An early version of this
  template shipped an empty Device entry for `/dev/dri`, and Unraid passes an
  empty device straight to docker, which refuses it. Edit the container, turn on
  Advanced View, and remove the empty Device row (or fill it in with `/dev/dri`
  if you have an Intel or AMD GPU), then Apply. The row is gone from the
  template here, but Community Applications serves its own cached copy and can
  keep offering the old one for a day or two, so check for the row before you
  click Apply. Unraid also saves your own copy of the template once you have
  applied it, so an install that already failed keeps the row until you remove
  it by hand.
- **tofa says your data is not being saved.** Older templates defaulted
  to `/mnt/cache/appdata/tofa`. On a host without a pool named `cache`,
  that path can be in RAM and disappear on reboot. Check the saved Config
  path even if Community Applications shows the new default.
  If your data is in RAM, stop the container before rebooting and leave it
  in place. Confirm that `/mnt/user/appdata` is on persistent storage. Copy
  the contents of the existing Config folder into a new, empty folder on
  that share, preserving ownership and permissions. Verify the copy before
  pointing Config at the new folder and starting tofa. Check your library
  and settings before rebooting. Never merge two database folders.
- **The container stops right after starting.** Check its log from the Docker
  tab. If you see a permissions message, confirm `PUID` and `PGID` are set to
  99 and 100 and that your appdata path is `/mnt/user/appdata/tofa` or a real
  pool path.
- **My media isn't showing up.** Check that the `/media` mapping points at the
  right share and that the `nobody` user can read those files. Files moved onto
  the array by other tools occasionally end up with odd ownership; Unraid's
  *New Permissions* tool on the Tools tab resets a share to `nobody:users`.
- **Playback stutters on big files.** Set up hardware transcoding above. Keep
  the `appdata` share on a fast pool and enable exclusive access, or map Config
  directly to that pool.
- **Port 33333 is already in use.** Something else on the host claimed it. Stop
  that service, or switch the container off host networking and map a different
  port. Off host networking tofa cannot detect your server's address by itself,
  so also set your Unraid server's LAN IP in the `ADVERTISED_LAN_IP` variable,
  or under Settings, then Remote Access in the app. That keeps devices at home
  connecting directly.

## Getting help

Once you have a tofa account, the support portal is at
<https://app.tofa.tv/support>, and it is also linked from Settings inside
the app. Diagnostics from your server attach to a ticket in one click, which is
usually the fastest route to an answer.

## About this repository

`templates/tofa.xml` is the Community Applications template for the tofa media
server. Issues with the template itself can be raised here.

## Keeping the listing current

The template's Changes, Date and the platform list in its Overview are
generated: run `python3 scripts/sync-template.py --tofa ../tofa --connect
../tofa-connect` with every server release (both repos are read at
origin/main), and `--check` to see whether the listing is behind.
