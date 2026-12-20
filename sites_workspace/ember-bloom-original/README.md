# Ember & Bloom: coffee website

Static site (HTML, CSS, vanilla JS). No libraries, no build step. All files sit in one folder, so manual upload to GitHub keeps the paths intact.

## Files
`index.html`, `styles.css`, `main.js`, `menu.js`, `README.md`, `menu-photos.jpg` (photos of all menu items in one image), plus four video scenes and posters: `cherry-espresso`, `mocha`, `iced-latte`, `matcha` (`.mp4` and `.jpg` each). Upload ALL files to the repository root.

## Deploy to GitHub Pages
Settings, Pages, Source "Deploy from a branch", branch `main`, folder `/ (root)`, Save. The link appears on that page after about a minute: `https://<user>.github.io/<repo>/`.

## Edit
- Menu, prices, photos: `menu.js`. A row is `[category, name, description, price, flagship, photo file, photo focus %]`; the last three are optional. Without a photo file in the row, the item takes its picture from `menu-photos.jpg` (`MENU_SPRITE` at the bottom of `menu.js`: item name to column and row). Items in neither show a category icon.
- Russian descriptions: `MENU_RU` at the bottom of `menu.js`, keyed by item name.
- Page texts: English is the HTML text, Russian is the `data-ru` attribute on the same element (`index.html`). Flagship drink texts: array `D` in `main.js`.
- Replace a clip: keep the file name, or change `src` and `poster` in `index.html`.
- Address, hours, contacts, story: placeholders in `index.html`.

## Notes
- Language: button in the header; the choice is saved in the browser, the first visit follows the browser language.
- Videos are AI-generated 720p muted loops. Posters show while loading, with "reduce motion", or in data-saver mode.
- Check the usage terms of the tool that generated the clips before commercial use.
- The basket is a demo: no payments, no orders sent.
- Not tested in a real browser by the author of this file.
