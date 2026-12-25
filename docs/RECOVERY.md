# Recovery

## Art Home looks wrong or stops responding

1. Open the Glasshouse dashboard from another device.
2. Under Home, choose the built-in minimal launcher or disable Glasshouse Home to restore LG Home.
3. Turn Start on Glasshouse Home and Hide LG Home at start off if enabled. Set the screensaver back to Stock.
4. Test your apps and console again before changing anything else.

The LG Home utility button in Art Home temporarily opens stock Home. Disabling the custom Home is the lasting fallback.

## The dashboard will not start

Use your existing root SSH connection. Check `/var/lib/tvweb/tvweb.log` and run `/var/lib/tvweb/tvwebctl status`. If necessary, stop the service with `/var/lib/tvweb/tvwebctl stop`. Save a copy of current state before restoring files.

If you need to stop its boot hook, move the existing `/var/lib/webosbrew/init.d/50-tvweb` outside `init.d`, keeping it for recovery. Verify the destination does not already exist. Do this only for the Glasshouse hook you installed. Restart the TV when viewing can be interrupted so temporary Home mounts are released. If optional service cleanup was enabled, restore those service switches through the dashboard before disabling the hook. Its separate `20-tvweb-services` hook is included in backups. Leave `/var/lib/tvweb` in place.

## Restore saved application state

`neighbor/tv.py backup` produces `state.tar.gz`, `inventory.txt` and a SHA-256 receipt. Inspect the archive with `tar -tzf` on your computer. Restore only the owned files that existed in that baseline, using your root SSH connection. Do not unpack a neighbor's backup onto your TV. Stop Glasshouse before copying saved service files and start it after restoring. Extra files from a newer installation are not deleted by an overlay restore. For that reason, disable Home and return the screensaver to Stock first when the dashboard still works.

The Glasshouse dashboard's portable Settings restore replays supported controls and reports skipped settings. It is separate from the file archive. It does not restore streaming passwords, arbitrary firmware, game/picture settings for every input or root access.

## Recovery limits

These backups cover application state and known startup hooks. They do not include the TV firmware, bootloader, root filesystem or all streaming account stores. Stock Home fallback worked on the source TV. Recovery from physical damage, failed rooting or firmware corruption requires the model's own supported recovery process. Do not factory reset as a routine rollback because it removes account/app state.
