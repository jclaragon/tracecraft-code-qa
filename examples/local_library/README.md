# Commonplace

A small offline library you can try before deciding whether you need an installer. It runs from one file. The five sample notes are invented.

![Library showing links between photography, gardening and other notes](preview.png)

## Try it in two minutes

1. Open [Library.html](Library.html) on GitHub and choose **Download raw file**. Open the downloaded file in Chrome. You can disconnect first. No Python, account, local server or package manager is needed.
2. Select **Clay notes** under Related notes. The words underneath each link show why the notes are connected. Use the search box to find a word anywhere in the text.
3. Drop a few plain UTF-8 TXT or Markdown files into the page. Your first accepted batch replaces the samples. Adding more files keeps what you already imported. Rejected files are listed separately.
4. Choose **Edit topic** to refile a note. To suggest a category from the note itself, put a line like `#topic: Maps` on its own. A new topic gets its own export folder. Without a tag, a short English keyword list suggests a topic. Files with no match stay under **Unfiled**.
5. Click **Download ZIP** and extract the archive. Look in **03 Index → Read me.txt** for an alphabetical directory. You can inspect the [sample index](Sample-index.txt) on GitHub without opening the app.

## What survives an export

* **01 Originals** keeps each original byte stream. If two notebooks contain a file named `notes.txt`, both get their own numbered folder. The exact input names are recorded in the index. Exported paths use simplified portable names.
* **02 Reading** sorts UTF-8 copies by topic. The copies normalize line endings and trim surrounding blank space and trailing spaces. Keep the originals if Markdown line breaks or spacing matter. Labels that simplify to the same portable spelling can share a directory. File numbers still keep the notes distinct.
* **03 Index** contains the readable directory and a JSON manifest. Following a link is based on shared words, so you can check each suggestion yourself. The app compares up to 1,200 distinct terms per note. The manifest records up to 15 shared terms per matched pair.

## Limits

One browser tab can hold 40 files, up to 1 MiB each and 8 MiB in total. The reading pane shows the first 9,000 characters. Search and export use the full note, even with a filter active. Reloading clears the session. Keep the source files and save the ZIP before closing. The app has no automatic folder watcher or restore feature.

No network requests are required. The download contains private content if your inputs are private. There is no redaction, PDF extraction, OCR, semantic model or equipment integration here.

Tested in desktop Chrome offline at 1280 and 390 pixels wide. In both layouts a separate Python check opened the exported ZIPs and verified the originals against three synthetic inputs, including two identically named files. Prepared with OpenAI Codex as an independent example for the [local file project](https://github.com/disler/super-simple-software-factory/issues/20).
