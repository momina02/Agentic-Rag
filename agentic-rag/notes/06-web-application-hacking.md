---
title: Web Application Hacking and Enumeration
source: Twigonometry/Cybersecurity-Notes (GitHub)
keywords: web hacking, gobuster, directory brute force, dir busting, vhost, virtual host, subdomain, seclists, burp suite, robots.txt, X-Powered-By, wappalyzer, searchsploit, fingerprinting, file upload bypass, magic bytes, OSINT, web enumeration, deserialisation
---

# Web Application Hacking and Enumeration

> Attacking web applications: directory and virtual-host brute forcing with Gobuster, a manual web-enumeration methodology (Burp, source review, robots.txt, fingerprinting the tech stack, searchsploit, OSINT), and file-upload bypasses using magic bytes.


## Gobuster - Directory and VHost Brute Forcing

A tool for brute forcing webpages (aka directory busting), DNS names, and virtual hosts - written in [Go](https://golang.org/).

The repository can be found at [https://github.com/OJ/gobuster](https://github.com/OJ/gobuster)

### Installation

#### Kali Linux

`gobuster` does not come preinstalled on Kali Linux, but it does have a package. Install with:

```bash
$ sudo apt-get install gobuster
```

#### Other Operating Systems

If your package manager doesn't have `gobuster`, or you want to install from source on Kali instead of using `apt`, you can follow the [installation instructions](https://github.com/OJ/gobuster#easy-installation) in the repo.

### Dir Busting

**Basic Syntax**

```bash
$ gobuster dir -u [URL] -w /path/to/wordlist
```

**Which Wordlist to Use?**

I like to use the [SecLists](https://github.com/danielmiessler/SecLists) Discovery lists. The most common one I use is located at `/path/to/seclists/Discovery/Web-Content/raft-small-words.txt`. SecLists comes preinstalled on Kali Linux, and is found at `/usr/share/seclists`.

You may also wish to use a larger list, such as `raft-large-words.txt`, or a list for a specific platform, such as `tomcat.txt` against a known Tomcat server.

If you do not wish to install SecLists some distributions come with alternative wordlists, for example `/usr/share/wordlists/dirb/common.txt`. However, many of the `dirb` wordlists miss important items, such as checking for a `.git` file.

**Add Extensions**

If you know your target site is using a specific file extension, such as `php` or `jsp`, you can specify this with the `-x` flag

```bash
$ gobuster dir -u example.com -w /path/to/wordlist -x php,asp
```

### VHOST Busting

You can also use Gobuster to brute force Virtual Hosts (aka subdomains). Use `vhost` mode to do this.

**Basic Syntax**

```bash
gobuster vhost -u example.com -w /path/to/wordlist
```

This will append subdomains to the beginning of the hostname, e.g. `staging.example.com`. A good wordlist can be found at `/usr/share/seclists/Discovery/DNS/subdomains-top1million-110000.txt`.

Practical example:
IppSec does this on [Academy](https://youtu.be/yQl5RA6APyQ?t=306)

## Manual Web Enumeration Methodology

When enumerating a site, always check both the HTTP and HTTPS versions, and both the raw IP and any domain names.

### Proxy Traffic Through Burp Suite

- Launch Burp Suite.
- Point the browser proxy at `localhost:8080`.
- Watch the traffic as it flows through, and add rules to ignore irrelevant domains.

### View the Site Source

Press `Ctrl + U` in Firefox (or right-click > View Source). Look for:

- HTML comments (`<!-- -->`)
- references to files (scripts, images, directories) and their extensions
- hidden elements (`display: none`)
- form elements

### Check robots.txt

Navigate to `/robots.txt` for any disallowed paths the owner did not want indexed.

### Fingerprint What Powers the Site

Try visiting `index.html`, `index.php`, `index.asp`, `index.aspx`, and `index.jsp`, stopping as soon as one loads, to infer the platform. Read the `X-Powered-By` header:

```bash
$ curl -v [TARGET]
```

The Wappalyzer browser extension enumerates the tech stack automatically. Feed every discovered technology and version number into searchsploit:

```bash
$ searchsploit -u            # update first
$ searchsploit term1 [term2] ... [termN]
```

Use `-e` for an exact match and `--exclude="term"` to filter noise.

### Identify Interactivity

- Where can you supply user input?
- Can you register an account, and can hidden fields be tampered with during registration?
- Can you upload files, and are the restrictions server-side or client-side?
- Are there beta, maintenance, or development areas with weaker security? Look for those directories and subdomains.

### Review Site History and OSINT

Check Google cache, archive.is, archive.org, and the Wayback Machine for sensitive content that was removed. Search for the company or owner (including their GitHub, which may contain site source), enumerate usernames, and run `exiftool` on images.

## File Upload Bypass with Magic Bytes

### Magic Bytes

**View magic bytes**
```bash
head -c 20 /path/to/file | xxd
```

**Adding Magic Bytes to File**

Append magic bytes of safe file (e.g. png) to blank unsafe file:
```bash
head -c 8 /path/to/safe/file > unsafe\_file
```

Or concatenate file and stored magic bytes:
```bash
cat /path/to/magic/bytes /path/to/file > new_file
```

Magic bytes are the signature at the start of a file that tools use to detect its true type. If an upload filter checks content rather than just the extension, prepending the magic bytes of an allowed type (such as PNG) to a malicious file can defeat the check.

## Notable Web Vulnerability Classes (Reference)

- **SSO / SAML XML injection** - flaws in single-sign-on services can be abused to bypass authentication controls.
- **Browser engine (V8) vulnerabilities** - bugs in Google's V8 JavaScript engine (e.g. RCE and sandbox escapes, heap overflows, type confusion) are frequently exploited by advanced attackers and often surface as actively-exploited Chrome zero-days.
- **Google Project Zero** publishes detailed root-cause analyses of in-the-wild zero-days, which are a strong learning resource for browser and web vulnerability research.
