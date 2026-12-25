# Server Dashboard for Webmin

**In short:** one page in Webmin that checks your server for you, and shows at the top **only what needs your attention**: a stopped service, a full disk, an old backup, a certificate that ends soon, real errors, mail that did not arrive, updates. Each problem has two buttons: **1. Look** and **2. Fix it**. It can also mail you when something becomes urgent, and when it is fixed.

> **Made with the help of an AI assistant (Claude), then tested by us on our own servers.** Please look it over before you use it on an important server.

Full guide with pictures, every setting explained: https://uspartner.ca/guides:dashboard:start

## Screenshots

![The Server Dashboard page in Webmin (example data)](screenshots/dashboard-page.png)

![What a warning looks like](screenshots/dashboard-alert.png)

## What it does

- Shows the health of the server: disks, memory, services, backups, certificates, mail, updates, domain names that expire.
- One button with a number for every big service: bad bots, errors, mail, firewall, updates.
- **Never changes anything** on your server: it only reads files and asks programs questions (`systemctl`, `df`, `apt-get -s`). The buttons open the normal Webmin pages, and **you** decide.
- Columns you can make wider with the mouse.

## What you need

- A Linux server (we use Debian 13) with **Webmin**, as **root**.
- Helpful extras: `apt install whois vnstat smartmontools`

## Install, step by step

1. Download `server-panel.wbm.gz` from **Releases** (on the right of this page).
2. In Webmin: **Webmin Configuration**, **Webmin Modules**, tab **Install**, **From uploaded file**, pick the file, **Install Module**.
3. Or in the terminal, with the file in `/root`:
   ```
   /usr/share/webmin/install-module.pl --acl root /root/server-panel.wbm.gz /etc/webmin
   ```
   Keep the words in this order: the options first, then the file, then `/etc/webmin`.
4. Open **System**, **Server Dashboard**. The gear icon (**Module Config**) has all the settings, like the mail for urgent alerts.

## Remove it

In Webmin: **Webmin Modules**, tab **Delete**, pick **Server Dashboard**. Its task and its memory file go away with it.

## Files

- `server-panel/`: the Webmin page (the same files as in `server-panel.wbm.gz`).

## Questions

Ask on https://uspartner.ca or write to support@uspartner.ca.

Made with care by [USPartner.ca](https://uspartner.ca), free guides and tools for people who run their own websites and servers.
