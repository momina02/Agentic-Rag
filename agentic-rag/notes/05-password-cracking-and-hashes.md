---
title: Password Cracking and Hash Identification
source: Twigonometry/Cybersecurity-Notes (GitHub)
keywords: password cracking, hash cracking, hashcat, john the ripper, jtr, hashid, identify hash, hash mode, rockyou, wordlist, hashcat rules, best64, toggles, dictionary attack, md5, hash file, separator unmatched, custom wordlist
---

# Password Cracking and Hash Identification

> Identifying hash types, cracking hashes with Hashcat and John the Ripper, building the hash file correctly, and generating targeted custom wordlists with Hashcat rules.


## Identifying Hashes

Run this command to find a list of potential hashing algorithms

```bash
$ hashid [HASH]
```

### Pair with Hashcat

Run these through Hashcat to see what modes they are for cracking:

```bash
$ hashcat --example-hashes | grep [ALGORITHM-NAME] -B 2
```

If you have a large number of candidates, search them all with this one-liner:

```bash
$ hashid [HASH] | awk '{print $2}' | while read line; do hashcat --example-hashes | grep $line -B 1; done
```

This is a quick and dirty bash script that takes the second column of the `hashid` output (the guessed algorithm) and passes it to hashcat. It could be improved, as it also passes the hash itself to the `grep` command.

## Hashcat

Excellent tutorial available [here](https://resources.infosecinstitute.com/topic/hashcat-tutorial-beginners/)

It is advised to crack on your host machine, not on a VM. Installing Windows Subsytem for Linux can be good for this if you have a windows host machine. Cloud computing can also be useful, although expensive.

### Basic Syntax

```bash
hashcat -m 0 -a 0 -o cracked hashes /usr/share/wordlists/rockyou.txt
```

Where `-o` designates output file, `-a 0` designates dictionary mode, and `-m 0` is mode 0 (MD5)

Hashcat will give you output similar to the below, with either `Status: Cracked` (success) or `Status: Exhausted` (failure):

```bash
HASH:CRACKED_PASS
                                                 
Session..........: hashcat
Status...........: Cracked
Hash.Name........: HASH_TYPE
Hash.Target......: HASH
Time.Started.....: Sat Apr  3 14:55:24 2021 (8 secs)
Time.Estimated...: Sat Apr  3 14:55:32 2021 (0 secs)
Guess.Base.......: File (/usr/share/wordlists/rockyou.txt)
Guess.Queue......: 1/1 (100.00%)
Speed.#1.........:       46 H/s (10.53ms) @ Accel:32 Loops:1024 Thr:1 Vec:4
Recovered........: 1/1 (100.00%) Digests
Progress.........: 256/14344385 (0.00%)
Rejected.........: 0/256 (0.00%)
Restore.Point....: 224/14344385 (0.00%)
Restore.Sub.#1...: Salt:0 Amplifier:0-1 Iteration:31744-32768
Candidates.#1....: tiffany -> freedom
```

If you get a `Separator unmatched` error, this probably means hashcat is expecting some sort of separator character (usually a colon `:`) to be somewhere in your hash. This means you have picked an invalid mode, and need to choose a different one.

### Choosing Mode

Run this command to see hashcat's list of example hashes.

```bash
$ hashcat --example-hashes
```

This list is also available [here](https://hashcat.net/wiki/doku.php?id=example_hashes)

You can search the list with `grep` to find hashes that are similar to yours:

```bash
$ hashcat --example-hashes | grep '[PORTION OF HASH]' -B 3
```

The `-B 3` flag shows the previous 3 lines before the match. This gives us the details of the `MODE` number and the algorithm name.

**Add Notes on using regexes here.**

See the Identifying Hashes cheat sheet for more techniques.

## John the Ripper

### Basic Syntax

```bash
john --format=FORMAT --wordlist=/usr/share/wordlists/rockyou.txt hashes
```

## Creating a Hash File

### Adding a Hash

```bash
echo -n HASH >> hashes
```

The `-n` flag removes the trailing newline

### Remove Trailing Newlines

**Remove One:**

```bash
truncate -s $(($(stat -c '%s' hashes)-1)) hashes
```

**Remove All:**

```bash
sed -i 's/$//' hashes
```

## Generating a Custom Wordlist

You can generate a custom wordlist for password cracking when you have an idea of what a password might be, and think there may be some variation on a word or phrase.

### Using Hashcat

Use a rules file (found in `/usr/share/hashcat/rules`)

You can chain these rules together to create a larger wordlist. I like starting with 3-4 password ideas specific to the user I am trying to crack, then using `best64.rule` followed by `toggles1.rule` on the result.

See more about Hashcat

#### Toggles

```bash
hashcat --force --stdout passwords -r /usr/share/hashcat/rules/toggles1.rule > passwordlist
```

#### Best64 Rules
```bash
hashcat --force --stdout passwords -r /usr/share/hashcat/rules/best64.rule > passwordlist
```

### Trimming Wordlist

#### Unique Passes

```bash
cat passwordlist | sort -u > passwordlist-unique
```

#### By Length

```bash
cat passwordlist | awk 'length($0) > 7' > passwordlist-eight
```

#### Check Number

Pipe output to `wc -l` to check how many are in the list
