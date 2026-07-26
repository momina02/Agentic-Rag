---
title: Nmap and Network Scanning
source: Twigonometry/Cybersecurity-Notes (GitHub)
keywords: nmap, port scanning, network scanning, service enumeration, service version detection, UDP scan, timing templates, IDS evasion, host discovery, arp, dig, DNS enumeration, zone transfer, vulnerability scan, OS detection, reconnaissance
---

# Nmap and Network Scanning

> How to discover live hosts, open ports, running services, operating systems, and known vulnerabilities with nmap, plus DNS enumeration. Covers scan syntax, port selection, UDP scanning, timing templates, and IDS evasion.


## Nmap Cheat Sheet

A tool for discovering what services are running on each port for a given host

The repository can be found at [https://github.com/nmap/nmap](https://github.com/nmap/nmap)

### Installation

The official nmap page has [extensive installation instructions](https://nmap.org/book/install.html) if you cannot find what you need below. I have covered the most common use cases.

#### Kali Linux

`nmap` comes preinstalled on Kali Linux

#### Other Linux Distributions

`nmap` has an `apt` package, and can be installed with:

```bash
$ sudo apt install nmap
```

To check your distribution has this package, run `apt search nmap`

#### From Source

You can install `nmap` from source, by following the repository's [install instructions](https://github.com/nmap/nmap#installing)

### Basic Syntax

**Scan a Target**

For a target with IP address `a.b.c.d`, run the following command:

```bash
$ nmap a.b.c.d
```

By default, `nmap` scans the top 1000 most common ports

**General Purpose nmap Command**

I run this command when I first enumerate most targets. It shows ports as it finds them with the `-v` flag, tries to enumerate service versions and runs some default scripts, and then outputs the results to the `nmap/` directory, which you must make first (`mkdir nmap`):

```bash
$ nmap -v -sC -sV -oA nmap/ a.b.c.d
```

**Troubleshooting**

If your probes are dropped, try running `nmap` with the `-Pn` flag:

```bash
$ nmap -Pn a.b.c.d
```

See what `nmap` is doing by putting it in verbose mode with the `-v` flag. This will let you see ports as it discovers them, and troubleshoot issues.

```bash
$ nmap -v a.b.c.d
```

### Extra Information

`nmap` is capable of running several scripts for enumerating extra information about a service. Specify the `-sC` flag to run default scripts:

```bash
$ nmap -sC a.b.c.d
```

`nmap` can also enumerate the versions of software running on a port. Use the `-sV` flag to do this:

```bash
$ nmap -sV a.b.c.d
```

`nmap` can also enumerate an operating system, using the `-O` flag:

```bash
$ nmap -O a.b.c.d
```

### Specifying Ports

**Scan a Single Port**

To scan port X, run this command:

```bash
$ nmap -p X a.b.c.d
```

**Scan a Range of Ports**

To scan ports X to Y (numerically), run this command:

```bash
$ nmap -p X-Y a.b.c.d
```

**Scan All Ports**

To scan all 65535 ports, run this command:

```bash
$ nmap -p- a.b.c.d
```

It is good practice to run this command in the background after your initial `nmap` scan of the top 1000 ports. You can do this with a sleep, waiting 5 minutes, like so:

```bash
$ sleep 300; nmap -v -p- -oA nmap/target-all-ports a.b.c.d
```

This will save the output to the same directory as in the **General Purpose nmap Command** above, with a different suffix.

It is unnecessary to run scripts on this scan - it is just useful for finding open ports you may have missed, and you can re-enumerate them with scripts afterwards by specifying those ports.

### Scan UDP

Some services run only over UDP, and may be missed by a standard TCP scan. Scan UDP with the `-sU` flag:

```bash
$ nmap -sU a.b.c.d
```

Practical Example: [Ippsec's Intense Video](https://youtu.be/nBg6zUalb7c?t=143)

### Adjusting Speed

Use the `--min-rate` flag to increase the speed of your scan. This adjusts the minimum number of packets sent per second. It is useful if you want to rapidly re-scan, perhaps with a full port scan or a UDP scan.

```bash
$ nmap --min-rate 10000 a.b.c.d
```

Only do this if you are not concerned about crashing the target, or concerned about Operational Security - a high minimum rate will stand out like a sore thumb in server logs and Intrusion Detection Systems (IDS).

Conversely, you can also set the `--max-rate` flag to put an upper limit on the number of requests per second. This is useful if you wish to evade detection.

```bash
$ nmap --max-rate 30 a.b.c.d
```

#### Timing Templates

`nmap` provides a number of preset timing templates, that are chosen with the `-T` flag. These set a number of rate-related variables, including the ones above.

```bash
$ nmap -T paranoid|sneaky|polite|normal|aggressive|insane a.b.c.d
```

You can also use the numeric equivalents,  `-T0` through `-T5`. The [nmap documentation](https://nmap.org/book/man-performance.html) recommends `-T4` on a high broadband speed, and `-T1` or lower for IDS evasion.

You can also combine a template with a specific performance flag, such as a `--scan-delay` between probes to avoid some rate limiting defences:

```bash
$ nmap -T4 --scan-delay 1s a.b.c.d
```

This will keep all the other settings of `aggresive` mode, such as the lowered `max-retries`.

Full details on timing template values are available at [https://nmap.org/book/performance-timing-templates.html](https://nmap.org/book/performance-timing-templates.html)

## Host Discovery on a Subnet

Discover live hosts before scanning individual machines.

**Nmap ping sweep** (given a known host `a.b.c.d`):

```bash
$ nmap -sP -PI a.b.c.0/24
```

**Query the local ARP (Address Resolution Protocol) table:**

```bash
$ arp -a -n
```

**View neighbours with the `ip` command (modern alternative to arp):**

```bash
$ ip neigh
```

**Resolve an IP for a domain name:**

```bash
$ host example.com
```

## OS, UDP, and Vulnerability Scans

**Guess the operating system** (needs root):

```bash
$ sudo nmap -O -oA nmap/target-os [IP/HOST]
```

If SMB is running, the `smb-os-discovery` script is often more reliable:

```bash
$ nmap --script smb-os-discovery [IP/HOST]
```

**Scan common UDP ports** (needs root; some services are UDP-only and missed by TCP scans):

```bash
$ sudo nmap -sU -oA nmap/target-udp [IP/HOST]
```

**Vulnerability scan** (identifies common issues such as EternalBlue and Heartbleed):

```bash
$ nmap --script vuln -oA nmap/target-vuln [IP/HOST]
```

**High-speed full-port scan** for fast re-enumeration:

```bash
$ nmap -p- --min-rate=10000 -oA nmap/target-allports [IP/HOST]
```

**Verbose all-ports scan** (AutoRecon-style):

```bash
$ nmap -vv --reason -Pn -A --osscan-guess --version-all -p- -oA nmap/verbose-allports [IP/HOST]
```

When a full port scan reveals new high ports, re-scan just those with scripts and version detection:

```bash
$ nmap -sC -sV -p 22022,40893,52221 -oA nmap/target-newports [IP/HOST]
```

Always feed any version numbers returned into `searchsploit` to look for known exploits.

## DNS Enumeration

**Basic DNS lookup with dig:**

```bash
$ dig [IP/HOST]
```

**Zone transfer** (can expose additional domains and subdomains):

```bash
$ dig axfr [IP/HOST]
```

If the target itself runs DNS, supply it as the DNS server for the transfer:

```bash
$ dig axfr [IP/HOST] @[IP/HOST]
```
