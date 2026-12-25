# Privacy and public sharing

This export has fresh Git history and a generic commit identity. It excludes the source checkout's Git history, owner configuration, account credentials, SSH keys, private deployment helpers, backups, command logs and diagnostic screenshots. Artwork metadata uses an explicit public-field allowlist. Artwork JPEGs have EXIF, IPTC, XMP and comments removed.

The public before-and-after image uses actual TV captures. The stock Home profile and notification rail is cropped out. Neither image includes the owner's network address or access token.

Upstream authorship, museum/artist credits and third-party license notices remain. The GitHub account hosting a public repository is publicly associated with it. This package does not claim anonymous hosting.

Use a unique dashboard token, key-based SSH and a trusted network. Never expose root SSH, telnet or the dashboard to the internet. The upstream service can allow powerful control to trusted network clients. Disabling telnet and protecting the dashboard are installation steps, not protections supplied by this archive alone.

After you configure your copy, do not send the entire working directory to others. `server/config*.json`, backups, logs, credential files, node_modules and local archives are ignored. Inspect staged files and run a secret scanner before publishing later changes.

This fork no longer returns the dashboard token through caps or artwork responses. Enter your own token on remote clients. On-TV pages use local access. A jailed or otherwise untrusted TV app should never be assumed to have root merely because it runs on the TV. Root-level local services and other upstream loopback control assumptions still need a trusted TV software environment. Ordinary read-only caps and artwork calls continue to support local network hostnames. SSH-key changes use the stricter host guard and require the presented secret.
