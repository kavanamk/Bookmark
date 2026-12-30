# Bookmark — Reading Agent Assistant

Bookmark is a simple iPhone and iPad reading app for PDFs. It keeps each book in its own folder and stores highlights beside the original PDF.

## Agent features

- **Ask Bookmark:** tap the floating pink bookmark to open the reading assistant.
- **Highlight:** select text and tap Highlight. The passage is marked in light pink and saved to the book’s `_highlights.md` file.
- **Define:** select one word and tap Define for a short definition. The word and definition are saved to the vocabulary file.
- **Context:** a highlighted passage is sent as context. With no selection, the assistant uses the current reading context.

## Organizing books

1. Open **Home**.
2. Create a folder, such as `Philosophy` or `Fiction`.
3. Add a PDF with **Insert Document**.
4. Open the folder to see the PDF and its matching highlights file side by side.

## Download and run on iPhone or iPad

1. On a Mac, clone or download this repository from GitHub.
2. Open `Bookmark.xcodeproj` in Xcode.
3. Connect your iPhone or iPad, unlock it, and tap **Trust** if asked.
4. Select the device from Xcode’s run-destination menu.
5. Press **⌘R**. Xcode builds and installs Bookmark on the device.
6. If iOS blocks the app, open **Settings → Privacy & Security → Developer Mode** and enable it, then run again.

The first build can take a while because Xcode indexes the project. Later builds are usually much faster.

## Backend

The app uses the configured Bookmark agent endpoint. API keys belong in the backend environment, never in the public repository. Keep `.env` files and secrets out of GitHub.
