# Rack

**Three photos. One price. Five marketplaces.**

Rack helps clothing resellers prepare listings and track where a single item is for sale. It runs locally on Windows and keeps the inventory in SQLite.

## Try it with a sample item

1. Install 64-bit Python 3.12 with the Windows launcher. Download and extract the repository, then double-click `Start.cmd`. The first run downloads image libraries.
2. Open [the dashboard](http://127.0.0.1:8765/). Add front, back and tag photos and a price. You can also use a folder like `inbox/$45 blue polo/` with `front.jpg`, `back.jpg` and `tag.jpg`.
3. Review the description, condition, size and actual shipping weight. Export the listing ZIP to get ordered photos and text for each marketplace.
4. Check for existing listings before posting. Record the live URL after publication. When it sells, mark it sold and review the remaining copies for removal.

## Marketplace support

| Marketplace | Current workflow |
| --- | --- |
| Facebook Marketplace, Depop, Poshmark and Vinted | Prepare listings locally, publish manually and confirm removals |
| eBay | Manual workflow or optional API publishing, order checks and limited withdrawals |

The optional browser helper fills some empty fields and leaves submission to you. **CHECK** means the listing status is uncertain. Verify it in your seller account before trying again.

The eBay integration can create real listings and incur fees. No account is needed to try the local workflow. Read the [Windows setup and seller guide](README.txt) before connecting an account or enabling phone access.

## Development

Use Python 3.12 in a virtual environment. Run `python -m pip install -r requirements.txt`, then `python -m unittest -v`. Tests use temporary inventory and simulated marketplace responses.

| File | Responsibility |
| --- | --- |
| app.py and index.html | Local web server and dashboard |
| core.py | Photos, imports and listing packages |
| tracker.py | Inventory and listing states |
| ebay.py | Optional seller API integration |
| helper/ | Optional browser extension |

[Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
