# AllWeb

`AllWeb` is a static "Tech Atlas" study site that combines content from multiple learning projects into one searchable guide.

It brings together material from sibling sites such as `SdWeb`, `MsWeb`, `MqWeb`, and `SpringWeb`, then serves it through a single-page UI with navigation, search, theme toggle, and locally hosted Mermaid diagrams.

## Main Files

- `index.html` - app shell and UI behavior
- `styles.css` - site styling
- `content.js` - generated content bundle used by the site
- `build_content.py` - rebuilds `content.js` from the source learning sites
- `download_mermaid_images.py` - downloads Mermaid diagram images and can rewrite `content.js` to use local assets
- `mermaid-links.txt` - source list of Mermaid image URLs

## Run Locally

From the `AllWeb` folder:

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000`.

## Refresh Generated Content

Rebuild the combined content file:

```bash
python3 build_content.py
```

Download Mermaid images into `static/mermaid-images` and rewrite `content.js` to use local paths:

```bash
python3 download_mermaid_images.py --website-static
```

Run the downloader tests:

```bash
python3 -m unittest test_download_mermaid_images.py
```
