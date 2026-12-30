RACK  |  Windows quick start

1. Install 64-bit Python 3.12 from https://www.python.org/downloads/windows/
   Include the Python launcher. Extract this whole ZIP to a private folder
   you can write to, e.g. Documents\Rack. Keep the files together.
2. Double-click Start.cmd. First launch uses the internet to install Pillow
   and pillow-heif in a private virtual environment. Leave the window running.
   Open http://127.0.0.1:8765/ if your browser does not open.
3. Add three photos and a USD price, or create inbox\$45 blue polo and
   put front.jpg, back.jpg and tag.jpg in it. For another $45 item use
   $45 gray pants. Other filenames sort alphabetically. Check photo order.
   JPG, PNG, WebP and HEIC supported with dependencies installed.
4. Review title, description, price, size, condition and actual shipping
   weight. Save locally. Listing ZIP gives you ordered JPEGs and five text
   sheets. Extract it before selecting photos in a seller form.
5. Check the account's live, pending, draft and sold items first. Start
   listing reserves that site. Open seller form, fill fields, attach photos
   and publish there. Use Link live URL to record a verified direct .com URL.
   If the link to a form changes, navigate from your seller account.
   CHECK means uncertain. Never resubmit without verifying. Verified absent
   unlocks a new attempt. Do not use it for pending or draft submissions.
6. Mark sold only for a confirmed sale. This permanently blocks new listings.
   The dashboard lists other copies to remove or check. View each live
   listing, remove it there and confirm inactive in Rack. For sites never
   used, verify absence then confirm inactive. Check sales in each account
   before posting. No automatic order monitoring outside configured eBay.

EXISTING FACEBOOK BATCH
Place crosslist-import.csv and crosslist-photos.zip beside Start.cmd.
Click Import CSV. Use UTF-8 CSV with Title, Price, Images, Description and
optional Brand, Size, Category, Condition, Weight. Images in a quoted field
separated by comma, semicolon or | must be unique filenames in the ZIP.
Review any numeric category or size IDs manually. All sites start on CHECK
including Facebook. Link existing listings first. No files from your accounts
are bundled. A previous tracker database alone has no photos. Keep it separate
and reconcile old URLs and sales before posting anything in this new app.

BROWSER HELPER (optional, desktop)
In Chrome open chrome://extensions or in Edge open edge://extensions.
Enable Developer mode, Load unpacked, select the helper folder. Pin Rack.
Open an unsold item on 127.0.0.1, click the extension and Capture open item.
On the correct blank marketplace form, click the extension and Fill empty
fields. It tries title, description and price using visible English labels.
Review the price and all fields. It cannot fill every custom control or upload
files. It never submits. Use Clear after posting or when an item sells.
The copy is a snapshot and does not update when inventory changes.

LOCAL AI AND STUDIO (optional)
Install Ollama from https://ollama.com/download/windows and run
  ollama pull gemma3:4b
This is a multi-GB model download. With Ollama running, click AI draft.
For automatic drafts launch from Command Prompt in this folder with
  set RACK_AI=YES
  Start.cmd
RACK_MODEL can specify another installed vision model. Only blank fields
are populated. Confirm every generated fact. Save before closing an item.
Run OptionalPhotos.cmd after first setup for white backgrounds. It installs
rembg and downloads a model on first use. Reopen item after processing.
Compare cutouts with originals, especially edges and wear. Restore originals
if needed. The tag remains unchanged. Source files stay in your inbox.
Dashboard uploads are stored as resized JPEGs, so keep your camera originals.

PHONE (optional)
Stop the PC-only instance with Ctrl+C, run Phone.cmd and open the printed
link including the random fragment on your iPhone on the same private Wi-Fi.
Allow private networks only if Windows Firewall asks. If the wrong adapter
is selected, use PC-only mode. This is local HTTP without encryption. Anyone
with the link on that network can edit inventory and mark sales. Use only
on a trusted home network, never forward ports. Restart to expire the link.
Direct eBay publish is desktop only. Automatic withdrawal can still be
triggered by a sale recorded on a phone if you enabled it.

BACKGROUND START (optional)
After first successful setup, in PowerShell in this folder run
  .\Startup.ps1
if your execution policy permits it. It registers Rack Resale Desk in Task
Scheduler at sign-in, PC-only. Use Task Scheduler to stop it before running
another instance. Remove the schedule with .\Startup.ps1 -Remove.
The PC must be awake. Check the dashboard for errors. Ctrl+C stops a
foreground run. Back up inventory.sqlite3 and data together while stopped.
A matching processed front image is treated as the same item. Different
photos can evade duplicate detection. Prices are fixed at import. Replacing
inbox photos does not update existing inventory. Never reset the database
to clear a pending action.

EBAY US (optional, experimental, production)
Default is manual. No credentials included. For an existing eBay developer
and seller account, configure user environment variables before launching.
Use your own production user OAuth token with sell.inventory and
sell.fulfillment.readonly access and suitable image upload permissions.
EBAY_TOKEN = short-lived access token, OR configure all three of
EBAY_REFRESH, EBAY_CLIENT and EBAY_SECRET for token refresh.
EBAY_LOCATION = merchant location key
EBAY_PAYMENT, EBAY_RETURN, EBAY_FULFILLMENT = business policy IDs
Keep secrets private. Never paste credentials into listing fields.
See https://developer.ebay.com/develop/api/sell/inventory_api
and https://developer.ebay.com/api-docs/static/oauth-tokens.html

Use one account per installation. Enter the correct condition enum, US
leaf category ID and aspect JSON. Use fixed shipping policies suitable for
this item. Hosted public HTTPS image URLs override automatic media upload.
Verify seller inventory manually, then Publish via API creates a REAL
quantity-one fixed-price GTC listing. Fees may apply. An existing SKU or
unclear response stops publishing. Check Seller Hub and API offers before
continuing. An existing unpublished offer may require manual resolution.
This version does not revise or republish an existing API offer.

While connected it polls recent orders every ten minutes. Only paid,
uncanceled orders with matching SKU and exact canonical listing URL are
recorded. Verify manually after interruptions and check for canceled orders,
returns and missed matches. No automatic relisting. EBAY_AUTO_END=YES
opts into real withdrawal of exact app-created eBay offers after a confirmed
sale elsewhere. Verify all removals. Other sites always require manual action.
API requests can delay dashboard responses. Do not repeat a publish click.

TESTS
From this folder after setup:
  .venv\Scripts\python.exe test_tracker.py
  .venv\Scripts\python.exe test_app.py
Tests use temporary inventory and simulated marketplace responses.
