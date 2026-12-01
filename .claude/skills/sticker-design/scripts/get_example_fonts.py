"""Download the open-licence (SIL OFL) fonts used by examples/brand.example.json into examples/fonts/.

    python scripts/get_example_fonts.py
"""
import os, sys, urllib.request

FILES = {
    "SpaceGrotesk-700.woff": "@fontsource/space-grotesk@5.3.0/files/space-grotesk-latin-700-normal.woff",
    "SpaceGrotesk-500.woff": "@fontsource/space-grotesk@5.3.0/files/space-grotesk-latin-500-normal.woff",
    "Inter-500.woff": "@fontsource/inter@5.2.8/files/inter-latin-500-normal.woff",
    "Inter-700.woff": "@fontsource/inter@5.2.8/files/inter-latin-700-normal.woff",
}
MIRRORS = ["https://cdn.jsdelivr.net/npm/", "https://unpkg.com/"]

def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "fonts")
    os.makedirs(out, exist_ok=True)
    for name, path in FILES.items():
        dst = os.path.join(out, name)
        if os.path.exists(dst) and os.path.getsize(dst) > 1000:
            print("have", name); continue
        for m in MIRRORS:
            try:
                with urllib.request.urlopen(m + path, timeout=30) as r, open(dst, "wb") as f: f.write(r.read())
                print("got ", name); break
            except Exception as e:
                print(f"  {m} failed: {e}")
        else:
            sys.exit(f"could not download {name}; put any TTF/OTF/WOFF there and update the config")

if __name__ == "__main__":
    main()
