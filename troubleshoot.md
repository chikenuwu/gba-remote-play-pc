# Troubleshooting Guide: APT 404 Errors & Repository Security Issues (RetroPie / Raspbian Buster)

This guide documents how we fixed the issue where:

- `apt-get update` returned **404 Not Found**
- Errors like:
  - `does not have a Release file`
  - `Updating from such a repository can't be done securely`
  - `Certificate verification failed`
- Buster repositories no longer worked

This typically happens because **Raspbian Buster is End-of-Life (EOL)** and the default repositories are no longer hosted at the original URLs :(

---

# Solution Overview

We fix this by:

1. Pointing APT to the **legacy Raspbian archive**
2. Switching from HTTPS → HTTP (to avoid expired cert issues)
3. Allowing archived repositories in APT config
4. Cleaning and rebuilding APT cache

---

# Step-by-Step Fix

## Step 1 — Edit `/etc/apt/sources.list`

```bash
sudo nano /etc/apt/sources.list
```
Replace EVERYTHING inside with:
```bash
deb http://legacy.raspbian.org/raspbian/ buster main contrib non-free rpi
```
Save and exit.

IMPORTANT:
- Use http:// NOT https://

---

## Step 2 — Allow archived repositories

Create a special config file(idk abt this i just looked it up online lowk):
```bash
sudo nano /etc/apt/apt.conf.d/99legacy
```
Paste:
```bash
Acquire::Check-Valid-Until "false";
Acquire::AllowInsecureRepositories "true";
Acquire::AllowDowngradeToInsecureRepositories "true";
```
Save and exit.

> for context on what we just did, when we run smth like `sudo apt update`, APT internally loads configuration like this:
```
1. /etc/apt/apt.conf
2. /etc/apt/apt.conf.d/*
3. user overrides
```
> inside .d(directory), it reads files in alphabetical order. thats why we did 99legacy so that it runs last
---

## Step 3  —Clean APT completely

sudo apt-get clean  
sudo rm -rf /var/lib/apt/lists/*

---

## Step 4 — Run update again
```bash
sudo apt-get update
```
You may still see warnings, but it should NOT stop with fatal errors.

---

## Step 5 — Install packages again
```bash
sudo apt-get install python3-evdev  
sudo apt-get install netcat  
sudo apt-get install evtest
```