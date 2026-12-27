"""Merge a freshly downloaded Letterboxd RSS feed into the saved archive.

Letterboxd's feed only holds the most recent entries, so the archive keeps
every item it has ever seen. Usage: merge_letterboxd.py NEW_FEED ARCHIVE
"""
import re
import sys
from email.utils import parsedate_to_datetime
from pathlib import Path

ITEM = re.compile(r"<item>.*?</item>", re.S)


def items(text):
    found = {}
    for block in ITEM.findall(text):
        guid = re.search(r"<guid[^>]*>(.*?)</guid>", block, re.S)
        found[guid.group(1).strip() if guid else block] = block
    return found


def sort_key(block):
    watched = re.search(r"<letterboxd:watchedDate>(.*?)</letterboxd:watchedDate>", block)
    pub = re.search(r"<pubDate>(.*?)</pubDate>", block)
    published = parsedate_to_datetime(pub.group(1)).timestamp() if pub else 0
    return (watched.group(1) if watched else "", published)


def merge(new_text, archive_text):
    merged = items(archive_text)
    merged.update(items(new_text))
    first = new_text.find("<item>")
    last = new_text.rfind("</item>") + len("</item>")
    if first == -1:
        head, tail = new_text.split("</channel>", 1)
        tail = "</channel>" + tail
    else:
        head, tail = new_text[:first], new_text[last:]
    body = "\n\t\t\t".join(sorted(merged.values(), key=sort_key, reverse=True))
    return head + body + tail


if __name__ == "__main__":
    new_path, archive_path = Path(sys.argv[1]), Path(sys.argv[2])
    archive_text = archive_path.read_text(encoding="utf-8") if archive_path.exists() else ""
    archive_path.write_text(merge(new_path.read_text(encoding="utf-8"), archive_text), encoding="utf-8")
