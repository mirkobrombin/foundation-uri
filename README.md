# uri

Addresses of pages, files and names after RFC 3986, for Foundation programs that read, build and follow
links.

- `Parse` reads an address, whole or relative, into its `Scheme`, `Authority`, `Path`, `Query` and
  `Fragment`. `Name`, `Password`, `Host` and `Port` look into the authority, and `Text` writes all again.
- `Resolve` finds what a link on a page leads to.
- `Normal` writes an address in the one way that all its forms share, and `Equal` compares by it.
- `Encode` gives a text the escapes that a `Segment`, a `Path`, a `Parameter` or a `Fragment` needs.
  `Decode` and `DecodeBytes` take them away.
- `ParseQuery` and `NewQuery` hold the parameters of a query as forms write them, with `At`, `Each`,
  `Add`, `Set`, `Remove` and `Text`.

Signs beyond ASCII get their escapes when an address is read, but hosts must be ASCII already. Before a
program lets an address lead somewhere, it should compare `Host` and not the start of the text.

## Use

```
dependency uri ^0.1.0 registry foundation
```

```foundation
import uri

fn search(words String) String {
    var query = uri.NewQuery()
    query.Add("q", words)
    query.Add("page", "1")
    "https://example.com/search?" + query.Text()
}

fn follow(page String, link String) Result<String, String> {
    const base = uri.Parse(page) else reason {
        return .Err(reason)
    }
    const target = uri.Parse(link) else reason {
        return .Err(reason)
    }
    .Ok(base.Resolve(target).Text())
}
```

The tests hold the examples of the standard and 3200 random links, addresses and queries.
`gen/main.py` works them out with the steps of the standard and the Python library.

## License

MIT OR Apache-2.0.
