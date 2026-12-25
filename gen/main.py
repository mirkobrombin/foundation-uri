"""Resolves random links in Python with the steps of RFC 3986, and lists addresses.

A line is `link`, a base, a link and the result, or `address`, a text and whether
it is a number of IPv6, or `query`, a query and what the Python library makes of
it, with blanks between them.
"""

import ipaddress
import os
import random
import re
import urllib.parse

random.seed(8)
HERE = os.path.dirname(os.path.abspath(__file__))


def split(value):
    """Splits with the expression of appendix B."""
    return re.match(r"^(([^:/?#]+):)?(//([^/?#]*))?([^?#]*)(\?([^#]*))?(#(.*))?", value).group(2, 4, 5, 7, 9)


def without_dots(path):
    """Follows section 5.2.4 step by step."""
    out = ""
    while path:
        if path.startswith("../"):
            path = path[3:]
        elif path.startswith("./"):
            path = path[2:]
        elif path.startswith("/./"):
            path = path[2:]
        elif path == "/.":
            path = "/"
        elif path.startswith("/../"):
            path, out = path[3:], out[: max(out.rfind("/"), 0)]
        elif path == "/..":
            path, out = "/", out[: max(out.rfind("/"), 0)]
        elif path in (".", ".."):
            path = ""
        else:
            end = path.find("/", 1)
            end = len(path) if end < 0 else end
            out, path = out + path[:end], path[end:]
    return out


def resolve(base, link):
    scheme, authority, path, query, fragment = split(link)
    if scheme is not None:
        path = without_dots(path)
    else:
        scheme, base_authority, base_path, base_query, _ = split(base)
        if authority is not None:
            path = without_dots(path)
        else:
            authority = base_authority
            if path == "":
                path, query = base_path, base_query if query is None else query
            elif path.startswith("/"):
                path = without_dots(path)
            else:
                path = "/" + path if base_authority is not None and not base_path else base_path[: base_path.rfind("/") + 1] + path
                path = without_dots(path)
    out = scheme + ":" + ("" if authority is None else "//" + authority) + path
    return out + ("" if query is None else "?" + query) + ("" if fragment is None else "#" + fragment)


def path():
    parts = [random.choice(["", "a", "b", "c;x", ".", "..", "...", "%2e", "d.e", "g=1"]) for _ in range(random.randint(0, 6))]
    return "/".join(parts)


def link():
    out = random.choice(["", "", "", "g:", "//h", "//h:8080"])
    middle = path()
    if out.startswith("//") and middle:
        middle = "/" + middle
    if not out and (middle.startswith("//") or ":" in middle.split("/")[0]):
        middle = "x" + middle
    return out + middle + random.choice(["", "", "?", "?y=1/../2"]) + random.choice(["", "", "#", "#s/./x"])


def address():
    out = ":".join(random.choice(["0", "1", "ab", "FFFF", "", "12345", "g"][: random.choice([4, 5, 7])]) for _ in range(random.randint(2, 9)))
    if random.random() < 0.4:
        out = out.replace(":", "::", 1)
    if random.random() < 0.2:
        out += ":" + random.choice(["1.2.3.4", "1.2.3", "1.2.3.256", "1.2.3.4.5", "1.02.3.4", "0.0.0.0"])
    return out


with open(os.path.join(HERE, "..", "testdata", "cases.txt"), "w", encoding="utf-8") as out:
    count = 0
    while count < 1500:
        base = random.choice(["http://a/b/c/d;p?q", "http://a", "http://a/", "s://a/b/../c/", "urn:x/y/z", "f:///p/q", "x:y"])
        this = link()
        result = resolve(base, this)
        # A path with two slashes at its start cannot be written without a host.
        if not re.match(r"^[a-z]+:///?/", result) or "///" in base or "//" in base[:8]:
            out.write(f"link {base} {this or '-'} {result}\n")
            count += 1
    for _ in range(1500):
        this = address()
        try:
            ipaddress.IPv6Address(this)
            right = 1
        except ValueError:
            right = 0
        out.write(f"address {this} {right}\n")
    for _ in range(200):
        pairs = [("".join(random.choices("ab &=+%é/~", k=random.randint(1, 4))), "".join(random.choices("cd &=+%ü?", k=random.randint(0, 4))))
                 for _ in range(random.randint(1, 4))]
        written = urllib.parse.urlencode(pairs)
        hexed = ",".join(name.encode().hex() + ":" + value.encode().hex() for name, value in pairs)
        out.write(f"query {written} {hexed}\n")
